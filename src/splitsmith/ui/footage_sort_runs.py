"""The run in a sorted clip's own audio: its beep and the shots after it.

A clip whose clock says nothing can still say how long its run was, and a
stage's official time names the run (``footage_sort._time_pass``). Reading it
takes the beep detector and the shot detector, so it happens in the scan's
background pass, one file per clip in a cache directory: never on the scan
record, which the user's decisions are being saved to meanwhile.
"""

from __future__ import annotations

import hashlib
import logging
import tempfile
from pathlib import Path

from pydantic import BaseModel, Field

from ..beep.detect import BeepNotFoundError, detect_beep, load_audio
from ..compute import ComputeBackend
from ..config import BeepDetectConfig
from ..ensemble import camera_class_from_mount
from ..footage_sort import SortClip
from ..match_project import _heuristic_mount_from_make, atomic_write_json
from ..runtime import runtime as process_runtime
from . import audio

logger = logging.getLogger(__name__)

_SAMPLE_RATE = 48000
#: How long past the longest official time the shots are looked for: the
#: matcher wants to see the quiet after the last one.
_TAIL_S = 6.0


class RunReading(BaseModel):
    """What was heard. ``beep`` is ``None`` when no beep was found or the
    audio could not be read: read once, never tried again."""

    beep: float | None = None
    # Seconds from the beep, ascending.
    shots: list[float] = Field(default_factory=list)


def _path(cache_dir: Path, source: Path) -> Path:
    try:
        stamp = str(source.stat().st_mtime_ns)
    except OSError:
        stamp = ""
    key = hashlib.sha256(f"{source.as_posix()}|{stamp}".encode()).hexdigest()[:24]
    return cache_dir / f"{key}.json"


def cached_run(cache_dir: Path, source: Path) -> RunReading | None:
    try:
        return RunReading.model_validate_json(_path(cache_dir, source).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def ensure_run(
    cache_dir: Path, source: Path, clip: SortClip, *, longest_s: float, compute: ComputeBackend
) -> RunReading:
    """Read the clip's run and keep it. A clip that cannot be read keeps an
    empty reading, so a poll never waits for it again."""
    done = cached_run(cache_dir, source)
    if done is not None:
        return done
    cache_dir.mkdir(parents=True, exist_ok=True)
    try:
        reading = _read(source, clip, longest_s=longest_s, compute=compute)
    except Exception:  # noqa: BLE001 -- a clip that will not read only stays undecided
        logger.warning("footage sort: no run read from %s", source, exc_info=True)
        reading = RunReading()
    atomic_write_json(_path(cache_dir, source), reading.model_dump(mode="json"))
    return reading


def _read(source: Path, clip: SortClip, *, longest_s: float, compute: ComputeBackend) -> RunReading:
    with tempfile.TemporaryDirectory() as tmp:
        wav = Path(tmp) / "clip.wav"
        audio._extract_audio(source, wav, _SAMPLE_RATE, process_runtime().ffmpeg_binary)
        samples, rate = load_audio(wav)
    try:
        beep = detect_beep(samples, rate, BeepDetectConfig()).time
    except BeepNotFoundError:
        return RunReading()
    left = len(samples) / rate - beep
    if left <= 0:
        return RunReading(beep=beep)
    result = compute.detect_stage(
        audio=samples,
        sample_rate=rate,
        beep_time_in_clip=beep,
        stage_time_seconds=min(left, longest_s + _TAIL_S),
        # No make names a phone, so an unknown camera is a hand-held one.
        camera_class=camera_class_from_mount(_heuristic_mount_from_make(clip.make) or "hand"),
        camera_make=clip.make,
        camera_model=clip.model,
    )
    return RunReading(beep=beep, shots=sorted(c.time - beep for c in result.candidates if c.kept))
