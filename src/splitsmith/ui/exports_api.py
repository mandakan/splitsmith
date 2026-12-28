"""Export routes: per-stage + match export submission, the overview, the
deliverable download, and the run history (#629).

Lifted out of ``server.py`` under #919's standing rule -- every feature
that touches ``server.py`` lifts its own routes to a domain router on the
way past. Paths are unchanged, so the ``/api/matches/{id}/`` alias
middleware, the test harness's ``_SCOPED_PREFIXES`` and every SPA call
site are untouched.

**This module must never import ``server``**: ``server`` imports the two
request models from here, so an import back would be a cycle at load
time. Anything shared goes to a third module -- that is why
``ensure_source_reachable`` lives in ``http_errors``.

``GET /api/match/templates`` stays in ``server.py``: it is an export-
dialog route by name only -- it serves the template registry, owns no
export state, and moving it would widen this module past the routes
#629 actually touches.

The export *job bodies* stay in ``server.py``. Lifting
``register_job_bodies`` is a separate and much larger job.
"""

from __future__ import annotations

from collections.abc import Callable
from datetime import datetime
from pathlib import Path
from typing import Any, Literal

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel, Field, field_validator, model_validator

from .. import composition, export_runs, youtube_sidecar
from ..access import Feature
from ..compare.mp4_grid import DEFAULT_CANVAS_HEIGHT, DEFAULT_CANVAS_WIDTH
from ..logo_spots import DEFAULT_LOGO_SPOTS, LogoSpot
from ..looks import look_names
from ..match_project import MatchProject, trim_blocker
from ..music import MusicBed, MusicError, load_track
from ..overlay.hud import OverlayStyleFields
from ..overlay.theme import ThemeName
from . import export_storage, match_exports
from .access_gate import require_feature
from .context import _hosted_mode_active
from .export_plan import ExportPlan, plan_export
from .export_slot import export_slot
from .http_errors import source_unreachable
from .jobs import Job
from .system_api import require_renderer

router = APIRouter()


def installed_look(value: str) -> str:
    """``value`` when it names an installed Look (#1246), else ``ValueError``
    naming the installed ones, so the 422 tells the user what exists."""
    names = look_names()
    if value in names:
        return value
    raise ValueError(f"unknown Look {value!r}; installed: {', '.join(names)}")


class ExportStageRequest(OverlayStyleFields, BaseModel):
    """Body for POST /api/stages/{n}/export.

    Each toggle defaults True; turning one off skips that artefact while
    leaving the others on. ``write_trim`` produces the lossless stream-copy
    trim into ``<project>/exports/`` -- distinct from the audit-mode
    short-GOP scrub copy in ``<project>/trimmed/``. The FCPXML always
    references the lossless trim so SPA exports match ``splitsmith single``.
    """

    write_trim: bool = True
    write_csv: bool = True
    write_fcpxml: bool = True
    write_report: bool = True
    # Pre-rendered alpha overlay MOV (issue #45). Defaults False because
    # the render rasterizes sprites through a browser and encodes them --
    # non-trivially slower than the other writers. The Analysis & Export
    # checkbox opts-in per stage.
    write_overlay: bool = False
    # Overlay format knobs (issue #45 follow-up). Defaults match the
    # legacy ProRes 4444 path on platforms without VideoToolbox; on macOS
    # ``"auto"`` switches to ``hevc-alpha`` (~10-20x smaller). Resolution
    # and fps caps are off by default to preserve frame-for-frame parity
    # with the source clip.
    overlay_codec: Literal["auto", "hevc-alpha", "prores-4444"] = "auto"
    overlay_max_height: int | None = None
    overlay_max_fps: float | None = None
    # Issue #972 (option 1). Also write the stage's summary card
    # (``<base>_summary.png`` + a held ``.mov``) next to the overlay.
    write_summary_card: bool = False
    summary_hold_seconds: float = 3.0
    # The Look's summary style (spec 2026-10-16-summary-templates-design).
    summary_variant: str = "default"
    # "Use Breakdown": off exports the stage as one nobody broke down.
    breakdown: bool = True
    # Palette preset for the overlay text + stroke. ``"splitsmith"``
    # (default) uses the same tokens the web UI ships, mirrored into
    # ``data/looks/splitsmith/look.json``. ``"clean"`` is the neutral
    # white-on-amber alternative; any installed Look since #1246.
    overlay_theme: ThemeName = "splitsmith"

    @field_validator("overlay_theme")
    @classmethod
    def _installed_look(cls, value: str) -> str:
        return installed_look(value)

    # Multi-cam selection (issue #54). Allowlist of secondary
    # ``video_id``s to ride the FCPXML / get their own lossless trim. The
    # default ``None`` means "include every secondary with a beep" -- the
    # legacy behaviour. An empty list excludes all secondaries; a non-empty
    # list ships only the named cams (silently dropping any id not on the
    # stage). Cams without a beep are still skipped regardless of selection
    # since they can't be sync-aligned.
    secondary_video_ids: list[str] | None = None


class MatchExportRequest(OverlayStyleFields, BaseModel):
    """Body for POST /api/match/export (issue #171).

    Stitches the listed stages into one FCPXML, in the order given. Each
    stage must already have a lossless trim + audit shots (run the per-stage
    export first); the match export composes from those without re-encoding.
    ``head_pad_seconds`` / ``tail_pad_seconds`` are the visible padding
    around the beep / final shot per stage and are clamped server-side to
    the project's pre/post buffer settings (default 5.0s) -- exceeding the
    cap returns 400. ``project_name`` defaults to the bound project's name
    when omitted.
    """

    stage_numbers: list[int]
    head_pad_seconds: float = 5.0
    tail_pad_seconds: float = 5.0
    include_secondaries: bool = True
    include_overlay: bool = True
    # Overlay format knobs forwarded to per-stage re-renders. Match the
    # single-stage defaults so a match export with no overlay edits is
    # byte-comparable with the per-stage export.
    overlay_codec: Literal["auto", "hevc-alpha", "prores-4444"] = "auto"
    overlay_max_height: int | None = None
    overlay_max_fps: float | None = None
    overlay_theme: ThemeName = "splitsmith"
    project_name: str | None = None

    @field_validator("overlay_theme")
    @classmethod
    def _installed_look(cls, value: str) -> str:
        return installed_look(value)

    # Issue #193. ``"stacked"`` keeps secondaries full-frame (today's
    # behaviour). ``"pip-corners"`` adds an ``<adjust-transform>`` to each
    # secondary, rotating through TR -> TL -> BR -> BL at 25% scale.
    pip_layout: Literal["stacked", "pip-corners"] = "stacked"
    # The picture and its inset (see ``MatchExportRequestData``).
    # ``"default"`` is the shooter's saved camera (``compare_camera``).
    main_camera: str = "default"
    inset_camera: str | None = None
    inset_corner: Literal["top-right", "top-left", "bottom-right", "bottom-left"] = "bottom-right"
    inset_size: Literal["small", "medium", "large"] = "medium"
    # Issue #197. ``"fcpxml"`` writes Final Cut Pro 1.10 (the default).
    # ``"fcp7xml"`` writes a Final Cut Pro 7-style xmeml ``.xml``
    # importable into Premiere Pro and DaVinci Resolve. Issue #174:
    # ``"mp4"`` bakes the stitched composition into a single MP4 via
    # ffmpeg (overlays / PiP burned in, no NLE needed).
    output_format: Literal["fcpxml", "fcp7xml", "mp4"] = "fcpxml"
    # Issue #195. Uniform transition between every consecutive stage
    # pair, or ``"none"`` for hard cuts. Currently only the FCPXML
    # renderer emits transitions; FCP7 / MP4 surface a "transitions
    # ignored" anomaly when set together with those formats.
    transition_kind: match_exports.TransitionKind = "none"
    transition_duration_seconds: float = Field(0.5, gt=0)

    @field_validator("transition_kind")
    @classmethod
    def _transition_kind(cls, value: str) -> str:
        return composition.validate_transition_kind(value)

    # Issue #196. Per-stage title cards. ``"slate"`` adds a pre-stage
    # card on the spine; ``"lower-third"`` is a connected text clip
    # overlaid on the start of the primary. FCPXML only today;
    # FCP7 / MP4 surface a "titles ignored" anomaly when combined.
    title_kind: Literal["none", "slate", "lower-third"] = "none"
    title_duration_seconds: float = 1.5
    # Issue #173. Optional intro / outro video paths. Server expands
    # ``~`` and probes the file to validate frame rate against the
    # timeline. Missing files surface as anomalies; non-fatal so the
    # rest of the export still ships.
    intro_path: str | None = None
    outro_path: str | None = None
    # Issue #204 layer 1. Generate a YouTube-shaped JSON sidecar
    # alongside the export plus a per-shot ``.srt``, and chapters in
    # the output itself: markers on the FCPXML timeline, chapter atoms
    # in the MP4.
    youtube_sidecar: bool = False
    # Text the sidecar's description opens with, above the chapter list.
    description_lead: str | None = None
    # Issue #204 layer 2. Encode the MP4 with YouTube's recommended
    # H.264 profile / GOP / colour / audio params. Only meaningful for
    # ``output_format == "mp4"``; ignored otherwise (anomaly surfaced).
    youtube_preset: bool = False
    # Issue #973. Generated cards in the rendered MP4: a title page at
    # the head (match name, date, shooter, plus ``title_info`` as a
    # free-text line) and a closing card at the tail. Other renderers
    # surface an "ignored" anomaly.
    title_page: bool = False
    title_info: str | None = None
    # The shooter's division as the scoreboard spells it ("Classic
    # Major"), on its own line under the name. On by default; a shooter
    # with no division on record simply gets no line.
    title_division: bool = True
    title_page_duration_seconds: float = 3.0
    closing_card: bool = False
    #: "Made with splitsmith" at the bottom of the closing card.
    made_with: bool = True
    #: The Look's sounds (its ``sounds/`` folder) mixed into the rendered MP4
    #: after the render (``audio_dress.dress_in_place``); a Look without
    #: sounds is untouched either way.
    look_sounds: bool = True
    #: Your own music on the rendered MP4 (``splitsmith.music``); the track
    #: is a file on this computer, so desktop only.
    music: MusicBed | None = None
    #: The colour grade the footage takes (``splitsmith.grade``): ``look``
    #: (the Look's own, the default: none for a Look without one), ``none``,
    #: ``preset:<id>`` or ``user:<file>``; the MP4 only.
    grade: str = Field(
        default="look",
        pattern=r"^(look|none|preset:[a-z0-9][a-z0-9-]{0,40}|user:[a-z0-9][a-z0-9-]{0,40}-[0-9a-f]{12}\.cube)$",
    )
    #: 0..1; ``None`` is the grade's own (the Look's, else full).
    grade_strength: float | None = Field(default=None, ge=0.0, le=1.0)
    #: Your account's brand on the title page and the closing card, for a
    #: Look without one of its own (spec 2026-10-08).
    account_brand: bool = True
    #: Where logos go beyond the cards (``logo_spots``); polished by default.
    logo_spots: list[LogoSpot] = Field(default_factory=lambda: sorted(DEFAULT_LOGO_SPOTS))
    # Issue #1242. The Look template variant every generated card draws
    # with; ``default`` is the still card, the shipped Look adds ``rise``.
    # The CLI's one knob and the fallback for the per-slot fields below.
    card_variant: str = "default"
    # Issue #1246. The gallery's per-slot choice; ``None`` is the knob.
    title_page_variant: str | None = None
    stage_card_variant: str | None = None
    closing_card_variant: str | None = None
    # The summaries' Look styles (spec 2026-10-16-summary-templates-design);
    # ``None`` is ``default`` (the engine's card), never ``card_variant``.
    summary_variant: str | None = None
    match_summary_variant: str | None = None
    # "Use Breakdown": off exports every stage as one nobody broke down (no
    # region reaches a figure, overlay, marker or CSV).
    breakdown: bool = True
    # Issue #972. Hold each stage's summary (name, scoring, splits over
    # the blurred last frame) for this many seconds after its action in
    # the rendered MP4. 0 is off. Other renderers surface an anomaly.
    summary_hold_seconds: float = 0.0
    # The match summary card after the last stage (spec
    # 2026-10-07-match-summary-design); rendered MP4 only, an anomaly elsewhere.
    match_summary: bool = False
    match_summary_seconds: float = Field(default=6.0, ge=0.5, le=30.0)
    # Issue #1000. Chain a ``youtube_upload`` job onto this export. Needs
    # the sidecar (it is the upload's metadata) and a rendered MP4.
    youtube_upload: bool = False
    youtube_privacy: Literal["unlisted", "private", "public"] = "unlisted"
    youtube_playlist: str | None = None
    youtube_playlist_id: str | None = None
    youtube_publish_at: datetime | None = None
    youtube_notify_subscribers: bool = True

    @model_validator(mode="after")
    def _youtube_upload_needs_an_mp4_and_a_sidecar(self) -> MatchExportRequest:
        if self.youtube_upload and not (self.youtube_sidecar and self.output_format == "mp4"):
            raise ValueError("youtube_upload needs youtube_sidecar and output_format mp4")
        return self


class CompareGridRequest(BaseModel):
    """Body for POST /api/match/compare-export (phase 0).

    The response is a Job snapshot the SPA polls, since a full-match grid
    re-encode runs for minutes; the result's ``output_name`` is the
    deliverable, downloadable in either mode (#755). ``cameras`` keys match
    either a shooter's slug or its display name, mirroring ``compare
    export``'s ``--camera SHOOTER=VALUE`` flag. ``canvas_width`` /
    ``canvas_height`` default to 4K; the frame rate is never taken from
    the request -- it always derives from the audio-source shooter's
    footage (see ``mp4_grid.derive_frame_rate``).
    """

    stage_numbers: list[int]
    audio_from: str
    cameras: dict[str, str] = Field(default_factory=dict)
    canvas_width: int = DEFAULT_CANVAS_WIDTH
    canvas_height: int = DEFAULT_CANVAS_HEIGHT
    output_name: str = "compare-grid"
    # Issue #973. Generated cards on the rendered grid: a match title
    # page (name, date, plus ``title_info`` as a free-text line), a
    # closing card, and a card per stage (``slate`` before it, or a
    # ``lower-third`` over its head). All off by default.
    title_page: bool = False
    title_info: str | None = None
    # The shooter's division as the scoreboard spells it ("Classic
    # Major"), on its own line under the name. On by default; a shooter
    # with no division on record simply gets no line.
    title_division: bool = True
    title_page_duration_seconds: float = 3.0
    closing_card: bool = False
    #: "Made with splitsmith" at the bottom of the closing card.
    made_with: bool = True
    #: "Use Breakdown": off, no stage region reaches a hold or the match summary.
    breakdown: bool = True
    #: Your account's brand on the title page and the closing card, for a
    #: Look without one of its own (spec 2026-10-08).
    account_brand: bool = True
    #: Where logos go beyond the cards (``logo_spots``); polished by default.
    logo_spots: list[LogoSpot] = Field(default_factory=lambda: sorted(DEFAULT_LOGO_SPOTS))
    # Issue #1242. The Look template variant every generated card draws
    # with; ``default`` is the still card, the shipped Look adds ``rise``.
    # The CLI's one knob and the fallback for the per-slot fields (#1246).
    card_variant: str = "default"
    title_page_variant: str | None = None
    stage_card_variant: str | None = None
    closing_card_variant: str | None = None
    stage_titles: Literal["none", "slate", "lower-third"] = "none"
    title_duration_seconds: float = 1.5
    #: Every shooter's match figures in their own tile, after the last
    #: stage and before the closing card (spec 2026-10-08).
    match_summary: bool = False
    match_summary_seconds: float = Field(6.0, ge=0.5, le=30)
    # Issue #1244: one transition between every pair of stages, the same
    # kinds the single-shooter MP4 draws; the grid renders them on its own
    # boundary segments.
    transition_kind: match_exports.TransitionKind = "none"
    transition_duration_seconds: float = Field(0.5, gt=0)

    @field_validator("transition_kind")
    @classmethod
    def _transition_kind(cls, value: str) -> str:
        return composition.validate_transition_kind(value)

    # Issue #705. The splits overlay (per-tile counter and split, the
    # running clock) in the grid's own typography, and the end-of-stage
    # summary hold in seconds. The hold needs the overlay: it is drawn
    # from the overlay's own data, so a hold on a clean grid would be a
    # blurred still with nothing on it -- the endpoint refuses that shape
    # as a 400 rather than queueing a job the engine then fails.
    overlay: bool = False
    overlay_theme: ThemeName = "splitsmith"
    summary_hold_seconds: float = Field(default=0.0, ge=0.0)

    @field_validator("overlay_theme")
    @classmethod
    def _installed_look(cls, value: str) -> str:
        return installed_look(value)

    # The YouTube sidecar and the chained upload, as for one shooter's
    # MP4 (``MatchExportRequest``): title, a description with a chapter per
    # stage, tags and a thumbnail beside the grid; ``youtube_upload`` then
    # queues the same ``youtube_upload`` job on the match-level file.
    # Another of each shooter's cameras small in a corner of their tile
    # (2026-10-02): one selector (a mount or role) for the whole grid,
    # resolved per shooter and stage among that shooter's other cameras.
    # A shooter without it on a stage shows just their tile.
    inset_camera: str | None = None
    inset_corner: Literal["top-left", "top-right", "bottom-left", "bottom-right"] = "bottom-right"
    inset_size: Literal["small", "medium", "large"] = "medium"
    # What a cell no shooter fills shows (2x2 with three shooters): the
    # stage card, the stage's splits per shooter, the match card, or black.
    free_cell: Literal["blank", "stage", "splits", "match", "race"] = "blank"
    youtube_sidecar: bool = False
    description_lead: str | None = None
    youtube_upload: bool = False
    youtube_privacy: Literal["unlisted", "private", "public"] = "unlisted"
    youtube_playlist: str | None = None
    youtube_playlist_id: str | None = None
    youtube_publish_at: datetime | None = None
    youtube_notify_subscribers: bool = True
    #: Your own music on the mix, the track that plays; desktop only.
    music: MusicBed | None = None

    @model_validator(mode="after")
    def _grid_upload_needs_a_sidecar(self) -> CompareGridRequest:
        if self.youtube_upload and not self.youtube_sidecar:
            raise ValueError("youtube_upload needs youtube_sidecar")
        return self


@router.get("/api/shooters/{slug}/exports/overview")
def export_overview(slug: str, request: Request) -> JSONResponse:
    """Match-overview payload for the Analysis & Export screen.

    Returns one row per stage with audit + export status (shot count,
    pending candidates, file paths, last export time, ready-to-export
    flag). Pure stat: no detection, no rewriting of audit JSON.

    ``match_exports`` lists the match-level deliverables the same way
    (#629). Before this, the only thing that knew a match FCPXML
    existed was the export job's own ``Job.result``, so a hosted user
    who reloaded lost the download link to a file that was in R2 the
    whole time -- the per-stage rows survived a reload and the match
    output did not.
    """
    state = request.app.state.splitsmith_state
    project = state.shooter_project(slug)
    # Hosted: audit docs live in state_docs, not on this container's
    # disk, so load each stage's doc and hand it to the overview
    # (which would otherwise read an absent local file -> 0 shots).
    # Local: load_audit reads the file, same as before.
    root = state.shooter_root(slug)
    rows = project.export_overview(root, audit_docs=state.load_audit_docs(slug))
    match_files = project.match_export_files(root)
    return JSONResponse(
        {
            "stages": [r.model_dump(mode="json") for r in rows],
            "match_exports": [m.model_dump(mode="json") for m in match_files],
        }
    )


def youtube_record_for(
    exports_dir: Path, artifacts: list[dict], *, pull: Callable[[Path], object]
) -> dict | None:
    """The sidecar's ``upload`` block for one run, or ``None`` (issue #1000).

    Read per request like ``available``, from the first ``-youtube.json``
    artifact the run lists; ``pull`` mirrors it down from object storage
    first (a no-op locally). Never raises: a missing or unparseable
    sidecar is ``None``, the history never 500s over bookkeeping.
    """
    for artifact in artifacts:
        name = str(artifact.get("filename", ""))
        if not name.endswith("-youtube.json"):
            continue
        path = exports_dir / name
        try:
            pull(path)
            record = youtube_sidecar.load_sidecar(path).upload
        except Exception:  # noqa: BLE001 -- see docstring
            return None
        if record is None:
            return None
        return {
            "video_id": record.video_id,
            "url": record.url,
            "privacy": record.privacy,
            "uploaded_at": record.uploaded_at.isoformat().replace("+00:00", "Z"),
            "playlist_title": record.playlist_title,
            "publish_at": (
                record.publish_at.isoformat().replace("+00:00", "Z") if record.publish_at else None
            ),
        }
    return None


@router.get("/api/shooters/{slug}/exports/runs")
def list_export_runs(slug: str, request: Request) -> JSONResponse:
    """The shooter's export history, newest first (#629).

    Deliberately separate from ``exports/overview``: the overview answers
    "what can I download now" and this answers "what happened". Run
    grouping, duration, selected formats and anomaly count are the four
    facts a directory listing cannot reconstruct, which is the whole
    reason a record is written at export time.

    A malformed or unreadable log reads as an empty history rather than a
    500 -- ``export_runs.load_log`` drops what it cannot parse.

    Each run carries ``youtube`` (the sidecar's upload record, or null)
    and each artefact carries an ``available`` flag the SPA uses to decide
    whether to render a download link. It is derived here, per request,
    from ``MatchProject.existing_export_names`` -- the same presence
    source ``exports/overview`` reads -- and is deliberately **not** part
    of the stored record. The record says what a run produced and that
    never changes; whether the bytes are still there is a property of
    now. The user's own cleanup deletes export files and does not touch
    the history, so a run whose artefacts are all gone is a normal,
    reachable state rather than an error.
    """
    state = request.app.state.splitsmith_state
    doc, _version = state.load_export_runs(slug)
    log = export_runs.load_log(doc)
    project = state.shooter_project(slug)
    present = project.existing_export_names(state.shooter_root(slug))
    exports_dir = project.exports_path(state.shooter_root(slug))
    runs = []
    for run in log.runs:
        row = run.model_dump(mode="json")
        for artifact in row["artifacts"]:
            artifact["available"] = artifact["filename"] in present
        # The upload record rides on the sidecar, not on the stored run
        # (#1000): one record for the CLI and the UI, cleared by a re-render.
        row["youtube"] = youtube_record_for(
            exports_dir, row["artifacts"], pull=lambda p: export_storage.pull_export_file(project, p)
        )
        runs.append(row)
    return JSONResponse({"runs": runs})


@router.get("/api/shooters/{slug}/exports/file/{filename:path}")
def download_export_file(slug: str, filename: str, request: Request) -> FileResponse:
    """Serve an export deliverable for download.

    Local mode reads the file straight off the project's ``exports/``
    dir. Hosted mode pulls it from object storage first: the worker that
    produced it ran in a separate container, so the bytes only exist in
    S3 until this seam mirrors them down (the export analogue of
    ``stream_video``'s ``pull_trimmed_video``). The SPA uses this in
    place of "Reveal in Finder", which is meaningless across containers.

    ``filename`` is confined to the ``exports/`` dir: the resolved path
    must stay inside it, so ``..`` traversal is a 400.
    """
    state = request.app.state.splitsmith_state
    project = state.shooter_project(slug)
    exports_dir = project.exports_path(state.shooter_root(slug)).resolve()
    target = (exports_dir / filename).resolve()
    try:
        target.relative_to(exports_dir)
    except ValueError as exc:
        raise HTTPException(
            status_code=400, detail="download path must be inside the exports folder"
        ) from exc
    if not (target.exists() and target.is_file()):
        export_storage.pull_export_file(project, target)
    if not (target.exists() and target.is_file()):
        raise HTTPException(status_code=404, detail=f"export not found: {filename}")
    media_types = {
        ".mp4": "video/mp4",
        ".mov": "video/quicktime",
        ".fcpxml": "application/xml",
        ".xml": "application/xml",
        ".csv": "text/csv",
        ".txt": "text/plain",
        ".srt": "application/x-subrip",
        ".json": "application/json",
        ".jpg": "image/jpeg",
    }
    media_type = media_types.get(target.suffix.lower(), "application/octet-stream")
    return FileResponse(target, media_type=media_type, filename=target.name)


@router.post("/api/shooters/{slug}/stages/{stage_number}/export")
async def export_stage(
    slug: str, stage_number: int, req: ExportStageRequest, request: Request
) -> JSONResponse:
    """Submit a per-stage export job.

    Wraps the ``export_helpers.export_stage`` orchestrator (lossless trim
    + CSV + FCPXML + report) in a JobRegistry entry so the SPA's
    JobsPanel surfaces progress alongside detect-beep / trim /
    shot-detect. Returns a Job snapshot; the SPA polls
    ``/api/jobs/{id}`` until status leaves running, then re-fetches
    ``/api/exports/overview`` to refresh paths and ``last_export_at``.

    Pre-flight validations (stage exists, primary present, beep ready,
    source reachable, scoreboard not placeholder) still raise HTTP
    errors up front so the SPA can show a clear error before queueing
    a useless job.
    """
    state = request.app.state.splitsmith_state
    _check_stage_exportable(state, slug, stage_number, req)
    existing = await state.jobs.find_active(kind="export", stage_number=stage_number, shooter_slug=slug)
    if existing is not None:
        return JSONResponse(existing.model_dump(mode="json"))
    async with export_slot(request):
        job = await _submit_stage_export(state, slug, stage_number, req)
    return JSONResponse(job.model_dump(mode="json"))


def _check_stage_exportable(state: Any, slug: str, stage_number: int, req: ExportStageRequest) -> None:
    """The stage export's pre-flight: raise the HTTP error the SPA shows
    before a useless job is queued."""
    project = state.shooter_project(slug)
    try:
        stage = project.stage(stage_number)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    # One rule, three surfaces (#613): ``trim_blocker`` is what the CLI
    # planner and ``export_overview.ready_to_trim`` ask too. The verdict
    # is only decomposed here to word the 400 -- the SPA shows the
    # detail verbatim, so "no beep" and "no stage time" can't share one
    # message. Note a positive ``time_seconds`` is the whole duration
    # test: an untouched placeholder has 0.0. Also demanding a
    # ``scorecard_updated_at`` or a ``time_seconds_manual`` stamp used to
    # reject a scoreboard row whose timestamp failed to parse -- a stage
    # the CLI cut without complaint.
    primary = stage.primary()
    blocker = trim_blocker(stage, primary)
    if blocker is not None:
        detail = {
            "skipped": f"stage {stage_number} is marked skipped; un-skip it before exporting",
            "no_beep": (
                f"stage {stage_number} has no primary or no beep yet; finish ingest + audit before exporting"
            ),
            "no_stage_time": (
                f"stage {stage_number} is a placeholder; set a stage time "
                "or import a scoreboard before exporting"
            ),
        }[blocker]
        raise HTTPException(status_code=400, detail=detail)
    assert primary is not None  # guaranteed: ``trim_blocker`` said no_beep otherwise
    # Source-reachability surfaces as a structured 424 so the SPA
    # renders the same "reconnect external storage" message used
    # elsewhere -- even if the user only wants CSV/report (those would
    # still work, but the explicit 424 lets them re-try after
    # reconnecting rather than hunting for the partial degradation
    # message in the per-row anomaly list).
    # ``source_present``, not ``resolve_video_path``: the export job owns
    # the ffmpeg pass, so resolving here mirrored the raw source into the
    # API container purely as an existence check (#638).
    if req.write_trim or req.write_fcpxml:
        root = state.shooter_root(slug)
        if not project.source_present(root, primary.path):
            raise source_unreachable(stage_number, root / primary.path)


async def _submit_stage_export(state: Any, slug: str, stage_number: int, req: ExportStageRequest) -> Job:
    return await state.jobs.submit(
        kind="export",
        stage_number=stage_number,
        shooter_slug=slug,
        args={"slug": slug, "stage_number": stage_number, "req": req},
    )


class TrimsExportRequest(BaseModel):
    stage_numbers: list[int] = Field(min_length=1)


class TrimsExportResponse(BaseModel):
    jobs: list[Job]


@router.post(
    "/api/shooters/{slug}/exports/trims",
    response_model=TrimsExportResponse,
    dependencies=[Depends(require_feature(Feature.hosted_compute))],
)
async def export_trims(slug: str, body: TrimsExportRequest, request: Request) -> TrimsExportResponse:
    """Trims only, as one export (spec 2026-10-25): a trim job per stage,
    queued together so the export limit counts them once. Every stage is
    checked before any is queued; a stage with an export already running
    answers with that job, as the per-stage route does."""
    state = request.app.state.splitsmith_state
    req = ExportStageRequest(
        write_trim=True, write_csv=False, write_fcpxml=False, write_report=False, write_overlay=False
    )
    for stage_number in body.stage_numbers:
        _check_stage_exportable(state, slug, stage_number, req)
    jobs: list[Job] = []
    queue: list[int] = []
    for stage_number in body.stage_numbers:
        existing = await state.jobs.find_active(kind="export", stage_number=stage_number, shooter_slug=slug)
        if existing is not None:
            jobs.append(existing)
        else:
            queue.append(stage_number)
    if queue:
        async with export_slot(request):
            for stage_number in queue:
                jobs.append(await _submit_stage_export(state, slug, stage_number, req))
    return TrimsExportResponse(jobs=jobs)


def match_export_needs_renderer(req: MatchExportRequest) -> bool:
    """Whether the match export draws anything through the renderer (the
    headless Chromium): the overlay, a generated card (title page, stage
    slate or lower third, closing card), a summary hold or the match
    summary. A plain cut with none of them renders without it."""
    return bool(
        req.include_overlay
        or req.title_page
        or req.closing_card
        or req.title_kind != "none"
        or req.summary_hold_seconds > 0
        or req.match_summary
    )


def check_music(bed: MusicBed | None) -> None:
    """The user's own music on an export or a grid: a 400 hosted, where no
    song is kept, and for a track that is gone."""
    if bed is None:
        return
    if _hosted_mode_active():
        raise HTTPException(status_code=400, detail="music plays on exports in the desktop app only")
    try:
        load_track(bed.track)
    except MusicError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from None


def export_request_data(
    project: MatchProject, req: MatchExportRequest
) -> match_exports.MatchExportRequestData:
    """The composer's request from the body: every field the body and the
    project settle by themselves. The export job adds what only a render
    needs (logos, the shooter's identity, the brand); the plan needs none of
    it."""
    return match_exports.MatchExportRequestData(
        stage_numbers=tuple(req.stage_numbers),
        head_pad_seconds=req.head_pad_seconds,
        tail_pad_seconds=req.tail_pad_seconds,
        include_secondaries=req.include_secondaries,
        include_overlay=req.include_overlay,
        project_name=req.project_name or project.name or "match",
        pip_layout=req.pip_layout,
        main_camera=(
            (project.compare_camera or "primary") if req.main_camera == "default" else req.main_camera
        ),
        inset_camera=req.inset_camera,
        inset_corner=req.inset_corner,
        inset_size=req.inset_size,
        output_format=req.output_format,
        transition_kind=req.transition_kind,
        transition_duration_seconds=req.transition_duration_seconds,
        title_kind=req.title_kind,
        title_duration_seconds=req.title_duration_seconds,
        intro_path=Path(req.intro_path).expanduser() if req.intro_path else None,
        outro_path=Path(req.outro_path).expanduser() if req.outro_path else None,
        youtube_sidecar=req.youtube_sidecar,
        description_lead=req.description_lead,
        youtube_preset=req.youtube_preset,
        title_page=req.title_page,
        title_page_duration_seconds=req.title_page_duration_seconds,
        closing_card=req.closing_card,
        made_with=req.made_with,
        look_sounds=req.look_sounds,
        music=req.music,
        grade=req.grade,
        grade_strength=req.grade_strength,
        logo_spots=frozenset(req.logo_spots),
        watermark_corner="top-right" if req.overlay_position == "top-left" else "top-left",
        card_variant=req.card_variant,
        title_page_variant=req.title_page_variant,
        stage_card_variant=req.stage_card_variant,
        closing_card_variant=req.closing_card_variant,
        summary_variant=req.summary_variant,
        match_summary_variant=req.match_summary_variant,
        breakdown=req.breakdown,
        overlay_theme=req.overlay_theme,
        summary_hold_seconds=req.summary_hold_seconds,
        match_summary=req.match_summary,
        match_summary_seconds=req.match_summary_seconds,
        shooter_label=project.competitor_name,
    )


def check_match_export(state: Any, slug: str, req: MatchExportRequest) -> None:
    """The match export's pre-flight: stages chosen, pads within the
    project's trim buffers, each stage with a primary, a beep and a
    reachable source. Raises ``HTTPException`` with the route's status and
    message. Shared with the desktop's ``render_upload`` start, which
    reports the message to the phone instead of raising it."""

    if _hosted_mode_active():
        # Intro / outro clips are files on the machine running the server:
        # the operator's own disk locally, a shared container hosted.
        for field in ("intro_path", "outro_path"):
            if getattr(req, field):
                raise HTTPException(status_code=400, detail=f"{field} is not available in hosted mode")
        # Your own LUTs are files on the desktop that uploaded them.
        if req.grade.startswith("user:"):
            raise HTTPException(status_code=400, detail="your own LUTs grade exports in the desktop app only")
    check_music(req.music)
    project = state.shooter_project(slug)
    if not req.stage_numbers:
        raise HTTPException(status_code=400, detail="stage_numbers cannot be empty")
    if match_export_needs_renderer(req):
        # Before anything renders: without the renderer the export ran and
        # left out every overlay and card (0.83.0's DMG).
        require_renderer()

    # Padding cap: clamp at the project's pre/post buffer. Exceeding
    # the cap is a 400 with a precise message, not a silent clamp --
    # the user's slider in #172 already enforces the same bound, so a
    # value above it is a real bug worth surfacing.
    max_head = project.trim_pre_buffer_seconds
    max_tail = project.trim_post_buffer_seconds
    if not 0.0 <= req.head_pad_seconds <= max_head:
        raise HTTPException(
            status_code=400,
            detail=(
                f"head_pad_seconds={req.head_pad_seconds} out of range; "
                f"must be in [0.0, {max_head}] (project trim_pre_buffer)"
            ),
        )
    if not 0.0 <= req.tail_pad_seconds <= max_tail:
        raise HTTPException(
            status_code=400,
            detail=(
                f"tail_pad_seconds={req.tail_pad_seconds} out of range; "
                f"must be in [0.0, {max_tail}] (project trim_post_buffer)"
            ),
        )

    # Pre-flight stage validations. Loaded once here so a bad
    # selection 400s before we queue a worker. The audit-shots check
    # happens in the worker (it reads the JSON anyway) so we don't
    # double-parse.
    for stage_number in req.stage_numbers:
        try:
            stage = project.stage(stage_number)
        except KeyError as exc:
            raise HTTPException(
                status_code=400,
                detail=f"stage {stage_number} not found in project",
            ) from exc
        primary = stage.primary()
        if primary is None or primary.beep_time is None:
            raise HTTPException(
                status_code=400,
                detail=(
                    f"stage {stage_number} has no primary or no beep yet; "
                    "finish ingest + audit before match export"
                ),
            )
        # Source-reachability matters because the worker may have to
        # produce missing trims via ffmpeg. Surface up-front rather
        # than letting the worker fail mid-flight.
        # ``source_present``, not ``resolve_video_path``: the latter
        # mirrors a hosted object into the local cache, so a preflight
        # that only decides whether to queue downloaded every source
        # into the API container -- twice per stage (#637). The path
        # handed to the 424 helper is rebuilt rather than resolved;
        # ``root / path`` is what ``resolve_video_path`` returns in the
        # no-storage and mirror-hit cases, and ``pathlib`` drops the
        # left operand when ``primary.path`` is absolute.
        if not project.source_present(state.shooter_root(slug), primary.path):
            raise source_unreachable(stage_number, state.shooter_root(slug) / primary.path)


def http_detail_text(exc: HTTPException) -> str:
    """An ``HTTPException``'s detail as one line: the string itself, or a
    structured detail's ``message`` (``ensure_source_reachable``'s 424)."""
    detail = exc.detail
    if isinstance(detail, dict):
        return str(detail.get("message") or detail.get("detail") or detail)
    return str(detail)


@router.post("/api/shooters/{slug}/export/plan", response_model=ExportPlan)
def plan_match_export(slug: str, req: MatchExportRequest, request: Request) -> ExportPlan:
    """Where everything sits in the MP4 this body asks for, without
    rendering it (spec 2026-12-28, B2)."""
    if req.output_format != "mp4":
        raise HTTPException(status_code=400, detail="only an MP4 has a plan")
    if not req.stage_numbers:
        raise HTTPException(status_code=400, detail="stage_numbers cannot be empty")
    state = request.app.state.splitsmith_state
    project = state.shooter_project(slug)
    try:
        return plan_export(
            project, state.shooter_root(slug), req.stage_numbers, export_request_data(project, req)
        )
    except KeyError as exc:
        raise HTTPException(status_code=400, detail="a stage in the export is not in the project") from exc
    except (ValueError, match_exports.MatchExportError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/api/shooters/{slug}/export/match")
async def export_match(slug: str, req: MatchExportRequest, request: Request) -> JSONResponse:
    """Stitch N stages into one FCPXML (issue #171, #172).

    Job-queued: per-stage trims (and optional overlays) can take
    minutes for a real match, so the response is a Job snapshot the
    SPA polls via ``/api/me/jobs/{id}``. The worker re-runs any
    missing per-stage exports before invoking the match composer,
    so the user doesn't have to click Generate on each stage first.

    Validation up-front (404 on unbound project, 400 on empty
    selection / unknown stage / missing primary or beep / padding out
    of range) so the SPA shows a clear error before queueing.
    """
    state = request.app.state.splitsmith_state
    check_match_export(state, slug, req)

    # A phone's render-and-upload (#1100) renders to the same output path
    # and then uploads it: a desk export now could overwrite the MP4
    # mid-upload or rewrite the sidecar's upload record. Not its snapshot:
    # the SPA would follow that job as if it were this export.
    if await state.jobs.find_active(kind="render_upload", shooter_slug=slug) is not None:
        raise HTTPException(
            status_code=409,
            detail="a render and upload requested from the phone is running for this shooter; "
            "export when it finishes",
        )
    existing = await state.jobs.find_active(kind="match_export", shooter_slug=slug)
    if existing is not None:
        return JSONResponse(existing.model_dump(mode="json"))
    async with export_slot(request):
        job = await state.jobs.submit(
            kind="match_export",
            shooter_slug=slug,
            args={"slug": slug, "req": req},
        )
    return JSONResponse(job.model_dump(mode="json"))
