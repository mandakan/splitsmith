"""Renderer-agnostic timeline IR (issue #194).

Today ``fcpxml_gen.StageComposition`` is half a composition spec but lives
inside the FCPXML emitter and only describes what FCPXML happens to need.
This module extracts that into a Pydantic-style IR so the same composition
can drive multiple renderers (FCPXML today, FCP7 XML / ffmpeg next) and so
follow-on features (PiP / transitions / titles / templates) bind to a
stable shape instead of branching inside a 900-line emitter.

Layering:

    user inputs / UI request
        |
        v
    Composition (this module)         <-- IR boundary
        |
        v
    render_fcpxml(...)                <-- thin bridge for now;
        |                                 lowers IR to today's
        v                                 ``generate_match_fcpxml`` so
    fcpxml_gen.generate_match_fcpxml      output stays byte-identical.
        |                                 Future PRs migrate emission
        v                                 directly onto the IR.
    .fcpxml on disk

The IR is opinionated about *what* the user wants (primary, secondaries,
overlay, transitions, titles); it does not know about FCPXML-specific
plumbing (resource ids, lane numbers, attribute order). Renderers own
those choices.

Out of scope here, tracked in sibling issues:
- ``Transition`` shape exists but isn't emitted yet (#195).
- ``TitleCard`` / ``Segment`` exist but aren't emitted yet (#173, #196).
- A second renderer (#197 FCP7 XML, #174 ffmpeg) lands on top of this.
"""

from __future__ import annotations

import re
from collections.abc import Sequence as SequenceProto
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Literal

from . import fcpxml_gen
from .config import OutputConfig, Shot, StageEvent, VideoMetadata
from .stage_summary_data import TileStageData

if TYPE_CHECKING:
    from .grade import ResolvedGrade
    from .hud_extras import HudExtras
    from .match_summary import MatchSummary


@dataclass(frozen=True)
class SequenceFormat:
    """The composition's shared sequence format.

    All stages render against this. The existing match composer requires
    a single shared frame rate across stages; the IR mirrors that
    constraint by carrying one ``SequenceFormat`` for the whole
    composition rather than one per stage.
    """

    width: int
    height: int
    frame_rate_num: int
    frame_rate_den: int

    @classmethod
    def from_video(cls, meta: VideoMetadata) -> SequenceFormat:
        return cls(
            width=meta.width,
            height=meta.height,
            frame_rate_num=meta.frame_rate_num,
            frame_rate_den=meta.frame_rate_den,
        )


@dataclass(frozen=True)
class Asset:
    """A single source media file with its probed metadata."""

    path: Path
    metadata: VideoMetadata


@dataclass(frozen=True)
class Transform:
    """Renderer-agnostic 2D transform on a connected clip.

    ``scale`` is a uniform multiplier (1.0 = native). ``position`` is in
    pixel-units relative to the sequence centre with +Y up -- the same
    coordinate system FCPXML's ``<adjust-transform position>`` uses, so a
    direct emit is a string format. ffmpeg / FCP7 XML renderers convert
    to their native conventions when they land.
    """

    scale: float = 1.0
    position: tuple[float, float] = (0.0, 0.0)


@dataclass(frozen=True)
class Marker:
    """A shot-time marker on the primary clip.

    The IR holds the raw ``Shot`` so renderers can format the label using
    their own config (split-colour thresholds etc.) instead of receiving
    a pre-formatted string. ``time_seconds`` is the source-time of the
    marked frame in the primary clip's local coordinates.
    """

    time_seconds: float
    shot: Shot


ConnectedRole = Literal["cam", "overlay"]


@dataclass(frozen=True)
class ConnectedClip:
    """A clip layered above the primary on a higher lane.

    ``role="cam"`` -> a secondary head/handheld cam. ``beep_offset_seconds``
    is the clip-local time of the beep so the renderer can align it to the
    primary's beep frame.

    ``role="overlay"`` -> the alpha overlay (audited shot times etc.). It
    sits on the topmost lane and ignores beep alignment (the renderer
    matches its head to the primary's visible head).
    """

    asset: Asset
    label: str
    role: ConnectedRole
    beep_offset_seconds: float | None = None
    transform: Transform | None = None
    #: A cam carried for editing only (the export's "other angles"): the
    #: FCPXML emitter writes it switched off, so the main picture and its
    #: inset are what plays; the MP4 renderer leaves it out entirely.
    enabled: bool = True


@dataclass(frozen=True)
class SummaryHold:
    """The stage summary held after a stage's action (issue #972).

    ``data`` is what the summary says -- shots, stage time, scorecard --
    in the same shape the compare grid's per-cell summary reads
    (:class:`~splitsmith.stage_summary_data.TileStageData`); ``label``
    is the shooter's name on the identity row. Only the MP4 renderer
    draws it: the alpha-overlay MOV cannot extend the trim or blur the
    footage, so the FCPXML / FCP7 renderers ignore the field and the
    request layer records an anomaly.
    """

    data: TileStageData
    label: str
    duration_seconds: float = 3.0
    #: The Look's ``summary`` variant (spec 2026-10-16-summary-templates-
    #: design): ``default`` is the engine's card, any other a template.
    variant: str = "default"
    #: What a summary template's declared ``splitsmith-data`` keys read
    #: (``ui.exports.hud_extras_for``); the engine card never reads it.
    extras: HudExtras | None = None


@dataclass(frozen=True)
class Stage:
    """One stage's contribution to the composition.

    ``title`` (issue #196) is an optional ``TitleCard`` rendered as a
    slate (pre-stage card on the spine) or lower-third (connected
    text clip overlaid on the primary). Renderers that don't support
    titles ignore the field.

    ``summary`` (issue #972) is an optional :class:`SummaryHold` the
    MP4 renderer appends after the stage's action.
    """

    name: str
    primary: Asset
    beep_offset_seconds: float
    head_pad_seconds: float
    tail_pad_seconds: float
    secondaries: tuple[ConnectedClip, ...] = ()
    overlay: ConnectedClip | None = None
    markers: tuple[Marker, ...] = ()
    #: This stage's confirmed regions only (spec 2026-10-08, part 2), in
    #: beep-relative seconds like ``StageEvent.start``/``.end`` -- a
    #: renderer adds ``beep_offset_seconds`` for clip-local time, the same
    #: way it already does for ``markers``. Empty for a stage with none.
    events: tuple[StageEvent, ...] = ()
    title: TitleCard | None = None
    summary: SummaryHold | None = None
    #: The stage's number in the match, when the caller knows it.
    number: int | None = None


@dataclass(frozen=True)
class XfadeDirection:
    """One direction of a transition family: its label and the ffmpeg
    ``xfade`` name it renders as."""

    name: str
    kind: str


@dataclass(frozen=True)
class XfadeFamily:
    """A gallery tile (issue #1259): one look, in one or more directions.
    ``directions[0]`` is what picking the tile selects and what its
    preview shows."""

    id: str
    label: str
    help: str
    directions: tuple[XfadeDirection, ...]


def _four(prefix: str, *, suffix: str = "") -> tuple[XfadeDirection, ...]:
    return tuple(XfadeDirection(d, f"{prefix}{d}{suffix}") for d in ("left", "right", "up", "down"))


#: The curated ffmpeg ``xfade`` transitions the MP4 renderers offer
#: (issues #1244, #1259), in gallery order: the one list. ``XFADE_KINDS``,
#: the request validation, both CLIs' help and ``GET /api/looks`` derive
#: from it; every name exists in FFmpeg 6.1 and later (CI's, the hosted
#: image's and the desktop's builds), pinned by a real-ffmpeg test.
XFADE_FAMILIES: tuple[XfadeFamily, ...] = (
    XfadeFamily("fade", "Fade", "Fades the stage into the next.", (XfadeDirection("default", "fade"),)),
    XfadeFamily(
        "fadeblack",
        "Fade through black",
        "Fades to black, then into the next stage.",
        (XfadeDirection("default", "fadeblack"),),
    ),
    XfadeFamily(
        "fadewhite",
        "Flash",
        "A white flash between the stages.",
        (XfadeDirection("default", "fadewhite"),),
    ),
    XfadeFamily(
        "dissolve",
        "Dissolve",
        "A grainy dissolve into the next stage.",
        (XfadeDirection("default", "dissolve"),),
    ),
    XfadeFamily("slide", "Slide", "The next stage slides in, pushing this one out.", _four("slide")),
    XfadeFamily("smooth", "Smooth", "A soft-edged wipe.", _four("smooth")),
    XfadeFamily("wipe", "Wipe", "A hard-edged wipe.", _four("wipe")),
    XfadeFamily("cover", "Cover", "The next stage slides in over this one.", _four("cover")),
    XfadeFamily("reveal", "Reveal", "This stage slides away, revealing the next.", _four("reveal")),
    XfadeFamily(
        "wind",
        "Wind",
        "This stage blows away in streaks.",
        (
            XfadeDirection("left", "hlwind"),
            XfadeDirection("right", "hrwind"),
            XfadeDirection("up", "vuwind"),
            XfadeDirection("down", "vdwind"),
        ),
    ),
    XfadeFamily(
        "circle",
        "Circle",
        "A circle opens onto the next stage, or closes on this one.",
        (XfadeDirection("open", "circleopen"), XfadeDirection("close", "circleclose")),
    ),
    XfadeFamily(
        "radial", "Radial", "A clock hand sweeps the next stage in.", (XfadeDirection("default", "radial"),)
    ),
    XfadeFamily(
        "zoomin",
        "Zoom in",
        "Zooms into the stage and out into the next.",
        (XfadeDirection("default", "zoomin"),),
    ),
    XfadeFamily(
        "hblur",
        "Horizontal blur",
        "Blurs sideways out of the stage and into the next.",
        (XfadeDirection("default", "hblur"),),
    ),
    XfadeFamily(
        "pixelize",
        "Pixelize",
        "Breaks into blocks and re-forms as the next stage.",
        (XfadeDirection("default", "pixelize"),),
    ),
    XfadeFamily(
        "squeeze",
        "Squeeze",
        "This stage squeezes to a line, the next stretches out of it.",
        (XfadeDirection("horizontal", "squeezeh"), XfadeDirection("vertical", "squeezev")),
    ),
)
XFADE_KINDS: tuple[str, ...] = tuple(d.kind for f in XFADE_FAMILIES for d in f.directions)


def xfade_family(kind: str) -> tuple[XfadeFamily, XfadeDirection] | None:
    """The family and direction an xfade ``kind`` belongs to, or ``None``."""
    for family in XFADE_FAMILIES:
        for direction in family.directions:
            if direction.kind == kind:
                return family, direction
    return None


#: The two kinds the FCPXML emitter draws natively (FCP's .motr effects).
FCP_KINDS: tuple[str, ...] = ("zoom", "static")
#: A transition kind (issue #1245): an xfade name (``XFADE_KINDS``), an FCP
#: effect (``FCP_KINDS``) or ``sting:<name>`` where ``<name>`` is a variant
#: of the Look's ``transition`` slot. Open on purpose: the Look decides
#: which stings exist, so the type is ``str`` and
#: :func:`validate_transition_kind` is the grammar check every request
#: surface (the Pydantic bodies, the presets, both CLIs) runs.
TransitionKind = str
STING_PREFIX = "sting:"
STING_NAME_RE = re.compile(r"^[a-z][a-z0-9_-]{0,31}$")  # the shape of a Look variant name
_XFADE_FOR_FCP_KIND = {"zoom": "zoomin", "static": "fadeblack"}


def is_sting(kind: str) -> bool:
    """Whether ``kind`` names a Look sting (``sting:<name>``)."""
    return kind.startswith(STING_PREFIX)


def sting_name(kind: str) -> str:
    """The sting's name (the ``transition`` slot variant) in ``kind``."""
    if not is_sting(kind):
        raise ValueError(f"{kind!r} is not a sting kind")
    return kind[len(STING_PREFIX) :]


def validate_transition_kind(kind: str, *, allow_none: bool = True) -> str:
    """``kind`` when it is ``"none"`` (unless ``allow_none`` is off), an
    xfade name, an FCP effect or a well-formed ``sting:<name>``; else
    ``ValueError`` naming the grammar. Whether the sting exists is the
    Look's business at render time (a missing one is a fade plus a
    degradation), not the request's."""
    if kind == "none" and allow_none:
        return kind
    if kind in XFADE_KINDS or kind in FCP_KINDS:
        return kind
    if is_sting(kind) and STING_NAME_RE.match(sting_name(kind)):
        return kind
    raise ValueError(
        f"transition kind {kind!r} is not 'none', an xfade ({', '.join(XFADE_KINDS)}), an FCP effect "
        f"({', '.join(FCP_KINDS)}) or 'sting:<name>' (a letter, then letters, digits, '-' and '_')"
    )


def xfade_name(kind: TransitionKind) -> str:
    """The ``xfade`` transition an MP4 renderer draws for ``kind``: an
    xfade kind is its own name; the two FCP effects take the nearest
    xfade (``zoom`` -> ``zoomin``, ``static`` -> ``fadeblack``); a sting
    rides a plain ``fade`` under its template (issue #1245)."""
    if is_sting(kind):
        return "fade"
    return _XFADE_FOR_FCP_KIND.get(kind, kind)


def uniform_transitions(kind: str, duration_seconds: float, stage_count: int) -> tuple[Transition, ...]:
    """One ``kind`` transition of ``duration_seconds`` between every pair of
    consecutive stages; none for ``"none"`` or fewer than two stages."""
    if kind == "none" or stage_count < 2:
        return ()
    return tuple(
        Transition(from_stage_index=i, to_stage_index=i + 1, kind=kind, duration_seconds=duration_seconds)
        for i in range(stage_count - 1)
    )


def fcp_kind(kind: TransitionKind) -> tuple[Literal["zoom", "static"], bool]:
    """The FCP effect ``kind`` lowers to and whether that is a substitution
    (``True`` for every xfade kind: the caller reports an anomaly)."""
    if kind == "static":
        return "static", False
    return "zoom", kind != "zoom"


@dataclass(frozen=True)
class Transition:
    """Stage-boundary transition (issue #195).

    ``from_stage_index`` / ``to_stage_index`` are positions in
    ``Composition.stages``; consecutive indices only for v1
    (``to_stage_index == from_stage_index + 1`` -- enforced by the
    FCPXML emitter, ignored by other renderers until they grow
    transition support).

    ``duration_seconds`` is split half-before / half-after the boundary
    per FCPXML semantics. The exporter validates that each adjacent
    stage's effective window contains at least ``duration_seconds / 2``
    of material before emitting the timeline.

    The FCPXML renderer emits ``zoom`` and ``static`` via FCP's
    built-in .motr motion templates (Blurs / Lights categories).
    The FCP7 XML and ffmpeg renderers ignore transitions for now --
    they'll grow support in follow-up PRs.
    """

    from_stage_index: int
    to_stage_index: int
    kind: TransitionKind = "zoom"
    duration_seconds: float = 0.5
    color: str | None = None  # reserved for future colour-bearing kinds

    def __post_init__(self) -> None:
        # The IR is the last gate before ``kind`` reaches ffmpeg's filter
        # graph (``xfade=transition=<kind>``): a caller that skipped the
        # request validators (the MCP tool annotates the open string) is
        # refused here, with the same message (review of #1245).
        validate_transition_kind(self.kind, allow_none=False)


TitleStyle = Literal["slate", "lower-third"]


@dataclass(frozen=True)
class TitleCard:
    """Title overlay attached to a stage (issue #196).

    ``slate`` -- a short pre-stage card on the spine; extends the
    timeline by ``duration_seconds``. Lands before the stage's
    primary so the user reads the card, then the action begins.

    ``lower-third`` -- a connected text clip on the topmost lane that
    overlaps the start of the stage; doesn't extend the timeline.

    ``font_size`` is in FCPXML points at the timeline's native scale;
    bigger sequences may want larger sizes but Basic Title scales
    automatically across formats.

    The FCPXML renderer emits both styles via FCP's Basic Title
    generator, from ``text`` alone. The MP4 renderer (issue #973) draws
    the card itself through the overlay typography
    (``splitsmith.overlay.card``) and also draws ``info`` -- optional
    smaller lines under the text, such as the stage's round count.
    FCP users restyle a Basic Title in FCP, so the extra lines are not
    lowered there; the FCP7 XML renderer ignores titles altogether.
    """

    text: str
    duration_seconds: float
    style: TitleStyle = "slate"
    font_size: int = 144
    font: str = "Helvetica"
    color: str = "1 1 1 1"
    info: tuple[str, ...] = ()
    #: The Look template variant that draws it (``looks.DEFAULT_VARIANT``
    #: is the still card); a variant the Look lacks falls back to default.
    variant: str = "default"


@dataclass(frozen=True)
class BrandMark:
    """The video maker's brand from their account (spec 2026-10-08): a logo
    on this disk and a line, resolved by the request layer like the event
    logo. Drawn on the title page and the closing card when the Look has no
    brand of its own (``look_brand.brand_json``)."""

    logo_path: Path | None = None
    line: str | None = None


#: The closing card's YouTube end screen style (``card-end-screen.html``):
#: the right of the frame is left clear for YouTube's end screen elements,
#: which need at least 5 s and at most the last 20 s of a video.
END_SCREEN_VARIANT = "end-screen"
#: The least an end screen holds, whatever the card duration asks.
END_SCREEN_SECONDS = 10.0


def closing_seconds(variant: str, seconds: float) -> float:
    """How long the closing card holds: ``seconds``, or at least
    :data:`END_SCREEN_SECONDS` for the end screen style."""
    return max(seconds, END_SCREEN_SECONDS) if variant == END_SCREEN_VARIANT else seconds


@dataclass(frozen=True)
class MatchTitle:
    """A generated full-frame card for the match itself (issue #973).

    ``Composition.title_page`` is the head of the timeline (the match
    name, with optional info lines: date, shooter, a free-text line);
    ``Composition.closing`` is the tail. Both are rendered from data
    splitsmith already has, in the overlay typography, so the video
    reads as one piece with the live overlay and the stage summary.

    Only the MP4 renderers draw these. FCPXML / FCP7 XML have no
    generated-card path (intro / outro there are user-supplied clips,
    issue #173), so they ignore the field and the request layer records
    an anomaly saying so.
    """

    text: str
    info: tuple[str, ...] = ()
    duration_seconds: float = 3.0
    #: The Look template variant that draws it (``looks.DEFAULT_VARIANT``
    #: is the still card); a variant the Look lacks falls back to default.
    variant: str = "default"
    #: The event's own logo, a file on this disk (the branding work): the
    #: centrepiece of the title page and the closing card.
    logo: Path | None = None
    #: "Made with splitsmith" at the bottom; drawn on the closing card only.
    credit: bool = False
    #: The account's brand, for a Look without one; ``None`` draws none.
    brand: BrandMark | None = None


@dataclass(frozen=True)
class Segment:
    """Intro / outro segment (issue #173).

    Plays before stage 0 (intro) or after stage N-1 (outro) on the
    spine. ``name`` is the on-timeline label that surfaces in FCP's
    inspector; falls back to the asset's file stem when empty.

    ``title`` is reserved for a future "auto-overlay a TitleCard on
    the segment" feature; the FCPXML renderer ignores it for now.
    """

    asset: Asset
    name: str = ""
    title: TitleCard | None = None


@dataclass(frozen=True)
class CompositionShooter:
    """One shooter as the templates see them (spec 2026-10-06 section 2):
    the identity resolved against the Look by the caller, so renderers
    read, never resolve. ``logo_path`` may name a file that is gone; the
    template layer draws without it."""

    label: str
    accent: str | None
    logo_path: Path | None
    club: str | None


@dataclass(frozen=True)
class Composition:
    """A complete renderer-agnostic timeline (#194).

    ``chapter_markers`` (issue #204): when ``True``, renderers emit
    NLE-native chapter markers at each stage's visible head + on the
    intro / outro segments. The FCPXML renderer carries them as
    ``<chapter-marker>``; FCP / Premiere / DaVinci forward chapter
    markers into the chapter atom on MP4 export, which is what
    YouTube reads. Off by default to keep existing exports unchanged.

    ``title_page`` / ``closing`` (issue #973) are generated
    :class:`MatchTitle` cards at the head and tail. Spine order on a
    renderer that honours everything: intro, title page, stages (each
    with its own slate first), closing, outro.
    """

    project_name: str
    sequence: SequenceFormat
    stages: tuple[Stage, ...]
    intro: Segment | None = None
    outro: Segment | None = None
    transitions: tuple[Transition, ...] = ()
    chapter_markers: bool = False
    title_page: MatchTitle | None = None
    closing: MatchTitle | None = None
    #: The shooters in the video (one for a single-shooter export), as
    #: ``data.shooters`` reaches every card template (#1243).
    shooters: tuple[CompositionShooter, ...] = ()
    #: The match summary card after the last stage, before ``closing``
    #: (spec 2026-10-07-match-summary-design); only the MP4 renderer draws it.
    match_summary: MatchSummary | None = None
    #: The Look's ``match_summary`` variant: ``default`` is the engine's card.
    match_summary_variant: str = "default"
    #: Where logos go beyond the cards (``logo_spots``): empty draws what the
    #: renderers always drew; the request layer sends the export's choice.
    logo_spots: frozenset[str] = frozenset()
    #: The account's brand for the spots that draw it (the wipe), when the
    #: Look has none of its own; the cards carry theirs on ``MatchTitle``.
    brand: BrandMark | None = None
    #: Where the ``watermark`` spot puts your brand over the footage; the
    #: request layer moves it right when the HUD sits top left.
    watermark_corner: Literal["top-left", "top-right"] = "top-left"
    #: The colour grade the footage takes (``splitsmith.grade``), resolved by
    #: the request layer; ``None`` grades nothing, the render as it was.
    grade: ResolvedGrade | None = None


# --- conversions -----------------------------------------------------------


def _pip_to_transform(
    pip: fcpxml_gen.PipPlacement,
    seq: SequenceFormat,
) -> Transform:
    """Resolve a ``PipPlacement`` (corner / scale / margin_pct) into a
    renderer-agnostic ``Transform`` by asking ``PipPlacement.resolve`` for
    pixel-space coordinates."""
    scale, (x, y) = pip.resolve(
        sequence_width=seq.width,
        sequence_height=seq.height,
    )
    return Transform(scale=scale, position=(x, y))


def from_stage_compositions(
    stages: SequenceProto[fcpxml_gen.StageComposition],
    *,
    project_name: str,
    transitions: SequenceProto[Transition] = (),
    titles: dict[int, TitleCard] | None = None,
    intro: Segment | None = None,
    outro: Segment | None = None,
    chapter_markers: bool = False,
    title_page: MatchTitle | None = None,
    closing: MatchTitle | None = None,
    summaries: dict[int, SummaryHold] | None = None,
    shooters: SequenceProto[CompositionShooter] = (),
    match_summary: MatchSummary | None = None,
    match_summary_variant: str = "default",
    logo_spots: frozenset[str] = frozenset(),
    brand: BrandMark | None = None,
    watermark_corner: Literal["top-left", "top-right"] = "top-left",
    grade: ResolvedGrade | None = None,
) -> Composition:
    """Build a :class:`Composition` from today's ``StageComposition`` inputs.

    The shared sequence format is taken from ``stages[0]`` -- the existing
    composer requires same fps across stages, and we additionally require
    same width/height for a single shared sequence (FCP scales mismatched
    cams within a stage via per-cam formats; mismatched primaries across
    stages would need cross-fps timeline support which is out of scope).

    ``transitions`` (issue #195): optional stage-boundary transitions
    that the FCPXML renderer emits between consecutive stages. Each
    transition's ``from_stage_index`` / ``to_stage_index`` must point at
    valid stage positions; v1 only accepts consecutive pairs.

    ``titles`` (issue #196): optional mapping from stage index to a
    :class:`TitleCard`. The IR attaches each title to its
    :class:`Stage`; the FCPXML renderer emits slate / lower-third
    via FCP's Basic Title generator.

    ``intro`` / ``outro`` (issue #173): optional :class:`Segment`s
    placed before stage 0 / after stage N-1 on the spine. The
    segment's video must match the timeline frame rate; the FCPXML
    renderer raises ``ValueError`` otherwise.

    ``title_page`` / ``closing`` (issue #973): optional generated
    :class:`MatchTitle` cards; only the MP4 renderers draw them.

    ``summaries`` (issue #972): optional mapping from stage index to a
    :class:`SummaryHold`; only the MP4 renderer draws it.
    """
    titles_map = dict(titles) if titles else {}
    summaries_map = dict(summaries) if summaries else {}
    if not stages:
        raise ValueError("Composition requires at least one stage")
    base = stages[0].video
    seq = SequenceFormat.from_video(base)

    ir_stages: list[Stage] = []
    for stage_idx, stage_comp in enumerate(stages):
        secondaries: list[ConnectedClip] = []
        for sec in stage_comp.secondaries:
            transform = _pip_to_transform(sec.pip, seq) if sec.pip is not None else None
            secondaries.append(
                ConnectedClip(
                    asset=Asset(path=sec.video_path, metadata=sec.video),
                    label=sec.label,
                    role="cam",
                    beep_offset_seconds=sec.beep_offset_seconds,
                    transform=transform,
                    enabled=sec.enabled,
                )
            )

        overlay: ConnectedClip | None = None
        if stage_comp.overlay_path is not None:
            overlay_meta = (
                stage_comp.overlay_video if stage_comp.overlay_video is not None else stage_comp.video
            )
            overlay = ConnectedClip(
                asset=Asset(path=stage_comp.overlay_path, metadata=overlay_meta),
                label="Splitsmith overlay",
                role="overlay",
            )

        markers = tuple(
            Marker(
                time_seconds=stage_comp.beep_offset_seconds + s.time_from_beep,
                shot=s,
            )
            for s in stage_comp.shots
        )

        ir_stages.append(
            Stage(
                name=stage_comp.stage_name,
                primary=Asset(path=stage_comp.video_path, metadata=stage_comp.video),
                beep_offset_seconds=stage_comp.beep_offset_seconds,
                head_pad_seconds=stage_comp.head_pad_seconds,
                tail_pad_seconds=stage_comp.tail_pad_seconds,
                secondaries=tuple(secondaries),
                overlay=overlay,
                markers=markers,
                events=tuple(stage_comp.events),
                title=titles_map.get(stage_idx),
                summary=summaries_map.get(stage_idx),
                number=stage_comp.stage_number,
            )
        )

    return Composition(
        project_name=project_name,
        sequence=seq,
        stages=tuple(ir_stages),
        transitions=tuple(transitions),
        intro=intro,
        outro=outro,
        chapter_markers=chapter_markers,
        title_page=title_page,
        closing=closing,
        shooters=tuple(shooters),
        match_summary=match_summary,
        match_summary_variant=match_summary_variant,
        logo_spots=frozenset(logo_spots),
        brand=brand,
        watermark_corner=watermark_corner,
        grade=grade,
    )


def to_stage_compositions(
    composition: Composition,
) -> list[fcpxml_gen.StageComposition]:
    """Lower a :class:`Composition` back to ``StageComposition`` inputs.

    The bridge that lets ``render_fcpxml`` reuse today's emitter without
    forking it. ``Transform`` -> ``PipPlacement`` is lossy (we don't
    recover the original corner / margin_pct), so we synthesise a
    ``PipPlacement`` carrying the absolute position via a custom corner
    that lowers to the same pixel coordinates. For now we only handle the
    single supported case (uniform scale, axis-aligned corner) by
    matching the IR's stored position back to a corner -- if the user
    constructed a ``Transform`` by hand at an arbitrary position, the
    bridge raises rather than silently snapping. Future PRs will replace
    this bridge with direct emission and the lossy step disappears.
    """
    out: list[fcpxml_gen.StageComposition] = []
    for stage in composition.stages:
        secondaries: list[fcpxml_gen.SecondaryClip] = []
        for sec in stage.secondaries:
            pip = (
                _transform_to_pip(sec.transform, composition.sequence) if sec.transform is not None else None
            )
            assert sec.beep_offset_seconds is not None  # cam role guarantees this
            secondaries.append(
                fcpxml_gen.SecondaryClip(
                    video_path=sec.asset.path,
                    video=sec.asset.metadata,
                    beep_offset_seconds=sec.beep_offset_seconds,
                    label=sec.label,
                    pip=pip,
                    enabled=sec.enabled,
                )
            )
        overlay_path = stage.overlay.asset.path if stage.overlay is not None else None
        overlay_video = stage.overlay.asset.metadata if stage.overlay is not None else None
        out.append(
            fcpxml_gen.StageComposition(
                stage_name=stage.name,
                video_path=stage.primary.path,
                video=stage.primary.metadata,
                shots=[m.shot for m in stage.markers],
                beep_offset_seconds=stage.beep_offset_seconds,
                head_pad_seconds=stage.head_pad_seconds,
                tail_pad_seconds=stage.tail_pad_seconds,
                overlay_path=overlay_path,
                overlay_video=overlay_video,
                events=stage.events,
                secondaries=tuple(secondaries),
            )
        )
    return out


def _transform_to_pip(
    transform: Transform,
    seq: SequenceFormat,
) -> fcpxml_gen.PipPlacement:
    """Recover a ``PipPlacement`` from an absolute ``Transform``.

    Inverts ``_pip_to_transform``: given the stored scale + pixel
    position, find the corner / margin_pct that would have produced
    those values for this sequence size. Raises ``ValueError`` if the
    transform doesn't match a corner-aligned PiP (the only kind today's
    emitter knows how to produce).
    """
    px, py = transform.position
    scale = transform.scale
    half_w = seq.width / 2.0
    half_h = seq.height / 2.0
    clip_half_w = half_w * scale
    clip_half_h = half_h * scale
    # |abs(px) - (half_w - clip_half_w - margin_x)| ~ 0
    # -> margin_x = half_w - clip_half_w - abs(px)
    margin_x = half_w - clip_half_w - abs(px)
    margin_y = half_h - clip_half_h - abs(py)
    margin_pct_x = margin_x / seq.width * 100.0
    margin_pct_y = margin_y / seq.height * 100.0
    if abs(margin_pct_x - margin_pct_y) > 1e-6:
        raise ValueError(
            "Transform does not match a corner-aligned PiP "
            f"(margin_pct mismatch: x={margin_pct_x}, y={margin_pct_y})"
        )
    if px >= 0 and py >= 0:
        corner: fcpxml_gen.PipCorner = "top-right"
    elif px < 0 and py >= 0:
        corner = "top-left"
    elif px >= 0 and py < 0:
        corner = "bottom-right"
    else:
        corner = "bottom-left"
    return fcpxml_gen.PipPlacement(
        corner=corner,
        scale=scale,
        margin_pct=margin_pct_x,
    )


# --- renderers -------------------------------------------------------------


def render_fcpxml(
    composition: Composition,
    *,
    output_path: Path,
    config: OutputConfig,
) -> None:
    """Render ``composition`` as FCPXML 1.10.

    v1 implementation: lower the IR to ``StageComposition`` and call the
    existing ``generate_match_fcpxml``. This guarantees byte-identical
    output to today's path; a sibling test fixture compares the IR-driven
    output against the legacy emitter on every supported input shape.

    Future PRs will replace this bridge with direct emission off the IR
    so transitions / titles / new renderers can reach the wire.
    """
    legacy_stages = to_stage_compositions(composition)
    has_titles = any(s.title is not None for s in composition.stages)
    if (
        len(legacy_stages) == 1
        and composition.intro is None
        and composition.outro is None
        and not composition.transitions
        and not has_titles
        and not composition.chapter_markers
    ):
        # Single stage with no intro/outro/transitions/titles mirrors
        # today's per-stage path. Use generate_fcpxml so the file is
        # byte-identical to a single-stage export.
        stage = legacy_stages[0]
        fcpxml_gen.generate_fcpxml(
            video_path=stage.video_path,
            video=stage.video,
            shots=stage.shots,
            beep_offset_seconds=stage.beep_offset_seconds,
            output_path=output_path,
            project_name=composition.project_name,
            config=config,
            secondaries=list(stage.secondaries),
            overlay_path=stage.overlay_path,
            overlay_video=stage.overlay_video,
            events=stage.events,
        )
        return
    fcpxml_gen.generate_match_fcpxml(
        stages=legacy_stages,
        output_path=output_path,
        project_name=composition.project_name,
        config=config,
        transitions=_lower_transitions(composition.transitions),
        titles=_lower_titles(composition),
        intro=_lower_segment(composition.intro),
        outro=_lower_segment(composition.outro),
        chapter_markers=composition.chapter_markers,
    )


def _lower_segment(
    segment: Segment | None,
) -> fcpxml_gen.IntroOutroSegment | None:
    """Lower an IR :class:`Segment` to ``fcpxml_gen.IntroOutroSegment``.

    v1 ignores ``segment.title`` -- the FCPXML emitter doesn't paint a
    title onto an intro/outro yet (auto-overlay would need a slate-
    style ``<title>`` connected to the segment's asset-clip; tracked
    as a follow-up).
    """
    if segment is None:
        return None
    return fcpxml_gen.IntroOutroSegment(
        video_path=segment.asset.path,
        video=segment.asset.metadata,
        name=segment.name,
    )


def _lower_transitions(
    transitions: tuple[Transition, ...],
) -> list[fcpxml_gen.StageTransition]:
    """Lower IR transitions to ``fcpxml_gen.StageTransition`` for the
    legacy emitter. v1: only consecutive transitions
    (``to_index == from_index + 1``) are accepted."""
    out: list[fcpxml_gen.StageTransition] = []
    for t in transitions:
        if t.to_stage_index != t.from_stage_index + 1:
            raise ValueError(
                "non-consecutive transitions are not supported "
                f"(from_stage_index={t.from_stage_index}, "
                f"to_stage_index={t.to_stage_index})"
            )
        out.append(
            fcpxml_gen.StageTransition(
                after_stage_index=t.from_stage_index,
                kind=fcp_kind(t.kind)[0],
                duration_seconds=t.duration_seconds,
                color=t.color,
            )
        )
    return out


def _lower_titles(composition: Composition) -> list[fcpxml_gen.StageTitle]:
    """Lower per-stage IR titles to ``fcpxml_gen.StageTitle`` for the
    legacy emitter (issue #196)."""
    out: list[fcpxml_gen.StageTitle] = []
    for idx, stage in enumerate(composition.stages):
        if stage.title is None:
            continue
        out.append(
            fcpxml_gen.StageTitle(
                stage_index=idx,
                text=stage.title.text,
                style=stage.title.style,
                duration_seconds=stage.title.duration_seconds,
                font_size=stage.title.font_size,
                font=stage.title.font,
                color=stage.title.color,
            )
        )
    return out


__all__ = [
    "Asset",
    "Composition",
    "ConnectedClip",
    "ConnectedRole",
    "Marker",
    "MatchTitle",
    "Segment",
    "SequenceFormat",
    "Stage",
    "SummaryHold",
    "TitleCard",
    "TitleStyle",
    "Transform",
    "Transition",
    "STING_PREFIX",
    "XFADE_FAMILIES",
    "XFADE_KINDS",
    "XfadeDirection",
    "XfadeFamily",
    "TransitionKind",
    "from_stage_compositions",
    "is_sting",
    "render_fcpxml",
    "sting_name",
    "to_stage_compositions",
    "validate_transition_kind",
    "xfade_family",
]
