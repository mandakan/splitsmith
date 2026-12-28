"""Your own music on a rendered match video (spec 2026-12-28).

A track is a file on this computer, like a LUT of your own
(:func:`splitsmith.grade.add_user_lut`): ``<user_config_dir>/music/<id>.flac``
with an ``<id>.json`` beside it. :class:`MusicBed` is how an export asks for
one, and :func:`envelope` is where the music gives way to the shooting: the
beep and the last shot of every stage are known, so the level follows the
timeline and never a compressor. :mod:`splitsmith.audio_dress` mixes it.

Desktop only: hosted keeps no copy of anybody's music.
"""

from __future__ import annotations

import hashlib
import re
import subprocess
import uuid
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

import soundfile as sf
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

from . import fs_atomic
from .render_timeline import TimelineEntry
from .user_config import user_config_dir

#: The largest file read as a track, and the longest music kept from one.
MAX_BYTES = 300 * 1024 * 1024
MAX_SECONDS = 30 * 60
#: The meter needs 0.4 s to hear anything; shorter is no song.
MIN_SECONDS = 1.0
TRACK_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,40}-[0-9a-f]{12}$")
#: Below this a file holds nothing to hear (``ebur128`` reads silence as -70).
SILENT_LUFS = -60.0

#: Every track is brought here before the user's volume, so 0 dB is one
#: level whatever the song was mastered at.
MUSIC_LUFS = -16.0
#: The level under the shooting, and how the music gets there and back.
DUCK_DB = -14.0
DUCK_RAMP_S = 0.4
#: Down before the beep and after the last shot by this much.
DUCK_MARGIN_S = 0.5
RELEASE_S = 1.2
#: Two stages closer than this are one stretch: coming up between them would
#: be a pump, not a return.
MIN_GAP_S = 2.0
FADE_IN_S = 0.5
FADE_OUT_S = 3.0

Runner = Callable[..., subprocess.CompletedProcess]


class MusicError(ValueError):
    """A file that is no track, or a track that is not there."""


class MusicTooLargeError(MusicError):
    """A file past :data:`MAX_BYTES`."""


class Track(BaseModel):
    """What is known of a track without opening its audio."""

    model_config = ConfigDict(extra="ignore")

    id: str
    label: str
    seconds: float = Field(gt=0)
    lufs: float


class MusicAnchor(BaseModel):
    """A moment in the song and the moment in the video it falls on."""

    model_config = ConfigDict(extra="forbid")

    #: Past the song's end is a later time through it, so the bound is the
    #: longest video's and not the longest song's.
    song_at: float = Field(ge=0.0, le=48 * 3600)
    #: ``start`` is where the music's part of the video begins, ``beep`` a
    #: stage's beep, ``time`` a place in the video.
    to: Literal["start", "beep", "time"] = "start"
    stage_number: int | None = None
    video_at: float | None = Field(default=None, ge=0.0, le=24 * 3600)

    @model_validator(mode="after")
    def _names_its_moment(self) -> MusicAnchor:
        if self.to == "beep" and self.stage_number is None:
            raise ValueError("a beep needs its stage_number")
        if self.to == "time" and self.video_at is None:
            raise ValueError("a time needs its video_at")
        return self


class MusicBed(BaseModel):
    """The music an export asks for."""

    model_config = ConfigDict(extra="forbid")

    track: str = Field(pattern=TRACK_RE.pattern)
    #: Where in the song the video starts.
    start_at: float = Field(default=0.0, ge=0.0, le=MAX_SECONDS)
    volume_db: float = Field(default=0.0, ge=-12.0, le=6.0)
    during_stages: Literal["low", "silent"] = "low"
    #: Lines the song up with the video, in place of ``start_at``.
    anchor: MusicAnchor | None = None


@dataclass(frozen=True)
class Placement:
    """Where the song lies on the video: from ``start`` to ``end``, from
    ``song_start`` seconds into the song, over again when it is shorter."""

    start: float
    end: float
    song_start: float
    #: What could not be lined up as asked, for the user.
    note: str | None = None


@dataclass(frozen=True)
class Loudness:
    lufs: float
    true_peak: float


def tracks_dir() -> Path:
    return user_config_dir() / "music"


def _slug(stem: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", stem.lower()).strip("-")[:40].strip("-") or "track"


def ebur128_command(
    inputs: Sequence[str], graph: str, *, ffmpeg_binary: str, label: str = "[m]"
) -> tuple[str, ...]:
    """Play ``graph`` (which ends in ``label``) into the loudness meter and
    nowhere else."""
    return (
        ffmpeg_binary, "-hide_banner", "-nostats", *inputs,
        "-filter_complex", f"{graph};{label}ebur128=peak=true:framelog=quiet[loud]",
        "-map", "[loud]", "-f", "null", "-",
    )  # fmt: skip


def parse_ebur128(stderr: str) -> Loudness:
    """The meter's closing summary (its running lines say ``I:`` too)."""
    summary = stderr[stderr.rfind("Summary:") :] if "Summary:" in stderr else ""
    level = re.search(r"\bI:\s+(-?[\d.]+|-inf|nan) LUFS", summary)
    peak = re.search(r"\bPeak:\s+(-?[\d.]+|-inf|nan) dBFS", summary)
    if level is None or peak is None:
        raise MusicError("its loudness could not be measured")

    def number(text: str) -> float:
        return -70.0 if text in ("-inf", "nan") else float(text)

    return Loudness(number(level.group(1)), number(peak.group(1)))


def track_path(track_id: str) -> Path:
    """The track's audio; :class:`MusicError` when ``track_id`` names none."""
    path = tracks_dir() / f"{track_id}.flac"
    if not TRACK_RE.match(track_id) or path.is_symlink() or not path.is_file():
        raise MusicError("That track is no longer here. Choose another.")
    return path


def load_track(track_id: str) -> Track:
    path = track_path(track_id)
    try:
        return Track.model_validate_json(path.with_suffix(".json").read_text(encoding="utf-8"))
    except (OSError, ValidationError) as exc:
        raise MusicError("That track is no longer here. Choose another.") from exc


def list_tracks() -> list[Track]:
    """Every whole track, by name."""
    folder = tracks_dir()
    if not folder.is_dir():
        return []
    found = []
    for path in folder.glob("*.flac"):
        try:
            found.append(load_track(path.stem))
        except MusicError:
            continue
    return sorted(found, key=lambda t: (t.label.lower(), t.id))


def remove_track(track_id: str) -> None:
    path = track_path(track_id)
    path.unlink()
    path.with_suffix(".json").unlink(missing_ok=True)
    for peaks in path.parent.glob(f"{track_id}.peaks-*.json"):
        peaks.unlink(missing_ok=True)


def add_track(source: Path, name: str, *, ffmpeg_binary: str, runner: Runner = subprocess.run) -> Track:
    """Keep ``source`` as a track called ``name``: its first audio stream as
    48 kHz stereo FLAC (one format every webview plays, nothing lost before
    the export's own encode), named by the file's bytes so the same file
    twice is one track. :class:`MusicError` for a file with no music in it."""
    if source.stat().st_size > MAX_BYTES:
        raise MusicTooLargeError(f"The file is larger than {MAX_BYTES // 2**20} MB.")
    with source.open("rb") as fh:
        digest = hashlib.file_digest(fh, "sha256").hexdigest()[:12]
    folder = tracks_dir()
    folder.mkdir(parents=True, exist_ok=True)
    for known in list_tracks():
        if known.id.endswith(digest):
            return known
    track_id = f"{_slug(name)}-{digest}"
    # A name of its own: the same song added twice at once is two writers.
    token = uuid.uuid4().hex
    partial = folder / f".{token}.partial.flac"
    meta_partial = folder / f".{token}.partial.json"
    try:
        try:
            # The upload is a file and may only read as one: a playlist
            # naming an address or another file opens nothing.
            runner(
                [ffmpeg_binary, "-hide_banner", "-nostats", "-y", "-protocol_whitelist", "file",
                 "-i", str(source), "-map", "0:a:0", "-vn", "-map_metadata", "-1",
                 "-t", str(MAX_SECONDS + 1), "-ar", "48000", "-ac", "2", "-sample_fmt", "s16",
                 # Safari cannot play ffmpeg's own block size at 48 kHz (4608).
                 "-frame_size", "4096", str(partial)],
                check=True, capture_output=True, text=True, encoding="utf-8", errors="replace",
            )  # fmt: skip
            seconds = float(sf.info(str(partial)).duration)
        except (subprocess.CalledProcessError, sf.LibsndfileError) as exc:
            raise MusicError("That file could not be read as music.") from exc
        if seconds < MIN_SECONDS:
            raise MusicError("The track is too short.")
        if seconds > MAX_SECONDS:
            raise MusicError(f"The track is longer than {MAX_SECONDS // 60} minutes.")
        try:
            loud = measure_file(partial, ffmpeg_binary=ffmpeg_binary, runner=runner)
        except (subprocess.CalledProcessError, MusicError) as exc:
            raise MusicError("That file could not be read as music.") from exc
        if loud.lufs <= SILENT_LUFS:
            raise MusicError("That file is silent.")
        track = Track(id=track_id, label=name.strip()[:80] or "Track", seconds=seconds, lufs=loud.lufs)
        meta = folder / f"{track_id}.json"
        meta_partial.write_text(track.model_dump_json(indent=2) + "\n", encoding="utf-8")
        # The audio last: a track is there once its .flac is.
        fs_atomic.replace(meta_partial, meta)
        fs_atomic.replace(partial, folder / f"{track_id}.flac")
        return track
    finally:
        partial.unlink(missing_ok=True)
        meta_partial.unlink(missing_ok=True)


def measure_file(path: Path, *, ffmpeg_binary: str, runner: Runner = subprocess.run) -> Loudness:
    cmd = ebur128_command(["-i", str(path)], "[0:a]anull[m]", ffmpeg_binary=ffmpeg_binary)
    done = runner(list(cmd), check=True, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return parse_ebur128(done.stderr or "")


def music_span(timeline: Sequence[TimelineEntry]) -> tuple[float, float]:
    """Where the music plays: after the intro clip and before the outro
    clip, which bring their own sound."""
    if not timeline:
        return (0.0, 0.0)
    start = max((e.end for e in timeline if e.kind == "intro"), default=0.0)
    end = min((e.start for e in timeline if e.kind == "outro"), default=max(e.end for e in timeline))
    return (start, max(start, end))


def place_music(timeline: Sequence[TimelineEntry], bed: MusicBed, track_seconds: float) -> Placement:
    """The song on ``timeline``, with the anchor's two moments on each
    other. What the anchor asks for and the video does not have falls back
    to the start, with a note."""
    start, end = music_span(timeline)
    anchor = bed.anchor or MusicAnchor(song_at=bed.start_at)
    # Past the song's end is a later time through it: a moment marked where
    # the song had already come round leaves the music where it was.
    song_at = anchor.song_at
    note: str | None = None
    at = start
    if anchor.to == "beep":
        beep = next(
            (e.beep for e in timeline if e.stage_number == anchor.stage_number and e.beep is not None), None
        )
        if beep is None:
            note = (
                f"Stage {anchor.stage_number} is not in the video, so the music is lined up with the start."
            )
        else:
            at = beep
    elif anchor.to == "time" and anchor.video_at is not None:
        at = anchor.video_at
    #: How far into the song the music's part of the video begins.
    into = song_at - (at - start)
    if into < 0 and start - into >= end:
        note = "The song would start after the video ends, so the music is lined up with the start."
        into = song_at
    if into < 0:
        return Placement(start=start - into, end=end, song_start=0.0, note=note)
    return Placement(start=start, end=end, song_start=into % track_seconds, note=note)


def quiet_windows(timeline: Sequence[TimelineEntry]) -> tuple[tuple[float, float], ...]:
    """The stretches the music is down for: each stage from just before its
    beep to just after its last shot (its end, with no shots), joined where
    there is no room to come up in between."""
    windows: list[tuple[float, float]] = []
    for entry in timeline:
        if entry.kind != "stage" or entry.beep is None:
            continue
        end = entry.end if entry.action_end is None else entry.action_end + DUCK_MARGIN_S
        window = (entry.beep - DUCK_MARGIN_S, max(end, entry.beep))
        if windows and window[0] - windows[-1][1] < MIN_GAP_S:
            windows[-1] = (windows[-1][0], max(windows[-1][1], window[1]))
        else:
            windows.append(window)
    return tuple(windows)


def envelope(
    timeline: Sequence[TimelineEntry], during_stages: Literal["low", "silent"]
) -> tuple[tuple[float, float], ...]:
    """The music's level over the export's clock as (seconds, gain) points,
    straight lines between them: 1.0 is the user's volume."""
    low = 0.0 if during_stages == "silent" else 10 ** (DUCK_DB / 20)
    points: list[tuple[float, float]] = []
    for start, end in quiet_windows(timeline):
        points += [(start - DUCK_RAMP_S, 1.0), (start, low), (end, low), (end + RELEASE_S, 1.0)]
    return tuple(points)


def levels(
    timeline: Sequence[TimelineEntry], bed: MusicBed, track: Track, placement: Placement
) -> tuple[tuple[float, float], ...]:
    """The gain on the song over the export's clock as (seconds, gain)
    points, straight lines between them: its level and volume, the fades at
    its two ends and :func:`envelope`. The mix and the page both play these,
    so what is heard on the page is what the export does. Nothing plays
    before the first point or after the last."""
    start, end = placement.start, placement.end
    length = end - start
    if length <= 0:
        return ()
    full = 10 ** ((MUSIC_LUFS - track.lufs + bed.volume_db) / 20)
    fades = (
        (start, 0.0),
        (start + min(FADE_IN_S, length / 2), 1.0),
        (end - min(FADE_OUT_S, length / 2), 1.0),
        (end, 0.0),
    )
    duck = envelope(timeline, bed.during_stages)

    def at(points: Sequence[tuple[float, float]], t: float) -> float:
        if not points:
            return 1.0
        if t <= points[0][0]:
            return points[0][1]
        for (t0, g0), (t1, g1) in zip(points, points[1:], strict=False):
            if t <= t1:
                return g1 if t1 <= t0 else g0 + (g1 - g0) * (t - t0) / (t1 - t0)
        return points[-1][1]

    times = {t for t, _ in (*fades, *duck) if start <= t <= end}
    # Where a fade and a duck overlap the product is a curve: a point every
    # 50 ms draws it.
    for a, b in ((fades[0][0], fades[1][0]), (fades[2][0], fades[3][0])):
        if any(t0 < b and t1 > a and g0 != g1 for (t0, g0), (t1, g1) in zip(duck, duck[1:], strict=False)):
            steps = int((b - a) / 0.05)
            times.update(a + (b - a) * i / steps for i in range(1, steps))
    return tuple((t, full * at(fades, t) * at(duck, t)) for t in sorted(times))


def volume_expression(points: Sequence[tuple[float, float]]) -> str:
    """``points`` as an ffmpeg expression of ``t``, level before the first
    and after the last. A balanced tree of ``if``: a long match's chain of
    them would nest past the parser's depth."""
    if not points:
        return "1"

    def segment(i: int) -> str:
        (t0, g0), (t1, g1) = points[i], points[i + 1]
        if g0 == g1 or t1 <= t0:
            return f"{g1:.5f}"
        return f"{g0:.5f}+{g1 - g0:.5f}*(t-({t0:.4f}))/{t1 - t0:.4f}"

    def tree(lo: int, hi: int) -> str:
        """Over segments ``lo`` to ``hi`` (exclusive)."""
        if hi - lo == 1:
            return segment(lo)
        mid = (lo + hi) // 2
        return f"if(lt(t,{points[mid][0]:.4f}),{tree(lo, mid)},{tree(mid, hi)})"

    body = tree(0, len(points) - 1) if len(points) > 1 else f"{points[0][1]:.5f}"
    return (
        f"if(lt(t,{points[0][0]:.4f}),{points[0][1]:.5f},"
        f"if(gte(t,{points[-1][0]:.4f}),{points[-1][1]:.5f},{body}))"
    )
