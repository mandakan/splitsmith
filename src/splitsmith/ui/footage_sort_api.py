"""Sort a shared footage folder across the match's shooters (spec 2026-10-01).

Local mode only: every route 404s hosted. A scan walks one parent folder
(club mates' subfolders), probes every video once, and stores the result in
``<match>/footage_sort/<scan_id>.json`` with the user's anchors, overrides
and check marks, so the review survives a reload. Every read re-runs the
pure engine (:func:`splitsmith.footage_sort.propose`) over the stored scan,
so the rules live in one place. Import registers each checked clip under its
shooter through the same ``register_video`` / ``assign_video`` the scan
route uses, queues beeps through the same hook, and writes
``<scan_id>-report.json``: every clip, the decision, who made it, the
outcome. Local files, never a ``state_docs`` kind (that would enter the sync
manifest).
"""

from __future__ import annotations

import json
import logging
import os
import shutil
import subprocess
import unicodedata
import uuid
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Literal

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from starlette.concurrency import run_in_threadpool

from .. import match_model, stage_details, thumbnail
from ..config import Config, FootageSortConfig
from ..fingerprint import clip_fingerprint
from ..footage_sort import (
    Anchor,
    CameraShooter,
    ClipProposal,
    Override,
    ShooterScorecards,
    SortCamera,
    SortClip,
    SortProposal,
    propose,
)
from ..match_project import VIDEO_EXTENSIONS, StageAutoMatch, atomic_write_json
from ..runtime import ENV_CONFIG_FILE
from ..video_match import recording_start_from_tags
from . import footage_sort_reference as reference
from . import footage_sort_runs as runs
from .context import _hosted_mode_active

logger = logging.getLogger(__name__)

router = APIRouter()

JOB_KIND = "footage_sort_scan"
#: Builds the compare panel's reference frames for a scan (spec
#: 2026-10-21); queued by the view when a project reference lacks one.
FRAMES_JOB_KIND = "footage_sort_frames"
SORT_DIR = "footage_sort"
#: Reference frames, under the sort directory, shared by every scan.
REFERENCE_DIR = "reference"
#: The runs heard in clips, under the sort directory, shared by every scan.
RUNS_DIR = "runs"

# ``discarded``: the user dropped the review; kept for the audit trail and
# no longer offered on Footage.
ScanStatus = Literal["scanning", "ready", "failed", "imported", "discarded"]


class ScannedClip(BaseModel):
    """One probed video of the scan. Where the file is already registered is
    looked up live on every read (:func:`_registrations`), never stored: the
    user imports and assigns between scan and review."""

    clip: SortClip
    path: str
    # Content fingerprint (``fingerprint.clip_fingerprint``), so the same
    # recording reaching the sort from another path reads as imported
    # (#1124). ``None`` for an empty file or a scan from before it existed.
    fingerprint: str | None = None
    # Written by scans before 0.46.1; ignored.
    imported_by: str | None = None
    thumbnail: bool = False


class Registration(BaseModel):
    """Where a scanned file is already registered."""

    shooter: str
    # ``StageVideo.path`` in that shooter's project.
    video_path: str
    # On a stage: done, never imported again. Unassigned: sorted like a new
    # file, and moved to the right shooter on import.
    assigned: bool


class ScanRecord(BaseModel):
    """``<match>/footage_sort/<scan_id>.json``."""

    scan_id: str
    # The folder walked, or for an ``unassigned`` scan the common parent of
    # its files (clip ids and camera folders are relative to it).
    source_dir: str
    # An ``unassigned`` scan reads exactly these files instead of a walk.
    paths: list[str] = Field(default_factory=list)
    created_at: datetime
    status: ScanStatus = "scanning"
    error: str | None = None
    clips: list[ScannedClip] = Field(default_factory=list)
    # Files that are not video (photos, sidecars), counted for the report.
    skipped_files: int = 0
    anchors: list[Anchor] = Field(default_factory=list)
    overrides: list[Override] = Field(default_factory=list)
    # Whose clips a camera holds, as the user said (spec 2026-10-22).
    camera_shooters: list[CameraShooter] = Field(default_factory=list)
    # The user's check marks; a clip absent here is checked when the engine
    # is confident (``high``) and the clip is not imported yet.
    checked: dict[str, bool] = Field(default_factory=dict)


class ShooterRef(BaseModel):
    key: str
    name: str
    stages: list[int]
    # Stages with a video in the project: the compare panel's "has it".
    stages_with_footage: list[int]


class SortReference(BaseModel):
    """A shooter's stage as the compare panel can show it: the primary in
    their project, else this sort's checked clip for it."""

    shooter: str
    stage: int
    source: Literal["project", "sort"]
    # ``project``: ``StageVideo.path`` and id for the stream route.
    video_path: str | None
    video_id: str | None
    # ``sort``: the clip, played through the sort's own video route.
    clip_id: str | None
    stream_kind: Literal["trim", "auto"]
    # The tile's frame exists (a project frame, or the sort clip's thumbnail).
    frame: bool


class SortStage(BaseModel):
    stage_number: int
    # Empty for a placeholder stage, whose name is generic.
    stage_name: str


class ClipView(BaseModel):
    clip_id: str
    index: int
    folder: str
    filename: str
    start: datetime | None
    duration: float | None
    model: str | None
    # The shooter whose stage already has this file (never imported again).
    imported_by: str | None
    # The shooter whose unassigned list holds it (import moves it as needed).
    unassigned_in: str | None
    thumbnail: bool
    # A hover-scrub strip exists (built after the scan, while the user
    # reviews; :func:`run_footage_sort_scan`).
    strip: bool
    checked: bool
    proposal: ClipProposal


class SortView(BaseModel):
    scan_id: str
    status: ScanStatus
    error: str | None
    source_dir: str
    skipped_files: int
    shooters: list[ShooterRef]
    # The match's stage table, so the page names a stage rather than numbering it.
    stages: list[SortStage]
    cameras: list[SortCamera]
    clips: list[ClipView]
    # Scrub strips still being built; the page polls while this is > 0.
    strips_pending: int
    references: list[SortReference]
    # Project reference frames still being built; polled like the strips.
    frames_pending: int
    # Clips still to be listened to for their stage time; polled the same way.
    runs_pending: int
    # The stored decisions, so the page edits them rather than rebuilding.
    anchors: list[Anchor]
    overrides: list[Override]
    camera_shooters: list[CameraShooter]
    user_checked: dict[str, bool]


class ScanRequest(BaseModel):
    """Exactly one of: a folder to walk, files the user picked, or
    ``unassigned``: every video that sits unassigned in any shooter's
    project (the Footage page's "Sort across shooters")."""

    source_dir: str | None = None
    source_paths: list[str] | None = None
    unassigned: bool = False


class SortSummary(BaseModel):
    """One unfinished sort, as Footage offers it to continue."""

    scan_id: str
    source_dir: str
    created_at: datetime
    status: ScanStatus
    clips: int
    # Clips not yet on a stage in any shooter's project.
    to_review: int


class DecisionsRequest(BaseModel):
    anchors: list[Anchor] = Field(default_factory=list)
    overrides: list[Override] = Field(default_factory=list)
    checked: dict[str, bool] = Field(default_factory=dict)
    #: None keeps the stored choices; a list replaces them.
    camera_shooters: list[CameraShooter] | None = None


class ImportRequest(BaseModel):
    link_mode: Literal["symlink", "copy"] = "symlink"
    # Import only these shooters' checked clips and keep the review open
    # (the page's per-shooter Import); ``None`` imports everything checked
    # and closes it.
    shooters: list[str] | None = None


class ImportedClip(BaseModel):
    clip_id: str
    shooter: str
    stage: int
    role: str
    path: str


class ImportResponse(BaseModel):
    imported: list[ImportedClip]
    # clip_id -> why it was not imported.
    not_imported: dict[str, str]
    report: str
    # Clips still to place after this import (see :func:`_left_to_place`);
    # while any remain the sort stays open.
    remaining: int = 0


def _left_to_place(view: SortView) -> int:
    """Clips that still want a decision: not on a stage anywhere and not
    skipped (by the engine as nobody's run, or by the user). A sort stays
    open on Footage while this is above 0."""
    return sum(1 for c in view.clips if c.imported_by is None and c.proposal.confidence != "skipped")


def _local_only() -> None:

    if _hosted_mode_active():
        raise HTTPException(status_code=404, detail="not found")


def _sort_dir(state: Any) -> Path:
    root: Path = state.match_root
    return root / SORT_DIR


def _record_path(state: Any, scan_id: str) -> Path:
    if not scan_id.isalnum():
        raise HTTPException(status_code=404, detail="scan not found")
    return _sort_dir(state) / f"{scan_id}.json"


def _load(state: Any, scan_id: str) -> ScanRecord:
    path = _record_path(state, scan_id)
    if not path.exists():
        raise HTTPException(status_code=404, detail="scan not found")
    return ScanRecord.model_validate_json(path.read_text(encoding="utf-8"))


def _save(state: Any, record: ScanRecord) -> None:
    atomic_write_json(_record_path(state, record.scan_id), record.model_dump(mode="json"))


def _shot_order(project: Any) -> list[int]:
    """The order the shooter shot the stages: typed on Stage details, else
    the order their scorecards were entered in."""
    typed = sorted((s for s in project.stages if s.shot_order is not None), key=lambda s: s.shot_order)
    return [s.stage_number for s in typed] or stage_details.scorecard_order(project)


def _modified(path: Path) -> datetime | None:
    try:
        return datetime.fromtimestamp(path.stat().st_mtime, UTC)
    except OSError:
        return None


def _shooters(state: Any) -> tuple[list[ShooterScorecards], list[ShooterRef]]:
    """Every shooter of the match with the scorecards their project holds."""
    cards: list[ShooterScorecards] = []
    refs: list[ShooterRef] = []
    for slug in match_model.Match.load(state.match_root).shooters:
        project = state.shooter_project(slug)
        name = project.competitor_name or project.name or slug
        cards.append(
            ShooterScorecards(
                key=slug,
                name=name,
                scorecards={
                    s.stage_number: s.scorecard_updated_at
                    for s in project.stages
                    if s.scorecard_updated_at is not None
                },
                order=_shot_order(project),
                covered=[s.stage_number for s in project.stages if s.videos],
                stages=[s.stage_number for s in project.stages],
                times={s.stage_number: s.time_seconds for s in project.stages if s.time_seconds > 0},
            )
        )
        refs.append(
            ShooterRef(
                key=slug,
                name=name,
                stages=[s.stage_number for s in project.stages],
                stages_with_footage=[s.stage_number for s in project.stages if s.videos],
            )
        )
    return cards, refs


def _reference_dir(state: Any) -> Path:
    return _sort_dir(state) / REFERENCE_DIR


def _project_references(state: Any) -> list[reference.ProjectReference]:
    """Every (shooter, stage) with reference footage in a project."""
    match = match_model.Match.load(state.match_root)
    out: list[reference.ProjectReference] = []
    for slug in match.shooters:
        project = state.shooter_project(slug)
        root = state.shooter_root(slug)
        for stage in match.stages:
            ref = reference.project_reference(project, root, slug, stage.stage_number)
            if ref is not None:
                out.append(ref)
    return out


def _references(state: Any, clips: list[ClipView]) -> tuple[list[SortReference], int]:
    """Project footage first; else the checked, not yet imported clip this
    sort proposes for the stage (the run's primary before a secondary).
    Also how many project frames are still to build: missing ones, minus
    those marked failed (they would otherwise queue a job on every poll)."""
    out: list[SortReference] = []
    taken: set[tuple[str, int]] = set()
    cache = _reference_dir(state)
    pending = 0
    for ref in _project_references(state):
        taken.add((ref.shooter, ref.stage))
        frame = reference.cached_frame(cache, ref) is not None
        if not frame and not reference.frame_failed(cache, ref):
            pending += 1
        out.append(
            SortReference(
                shooter=ref.shooter,
                stage=ref.stage,
                source="project",
                video_path=ref.video_path,
                video_id=ref.video_id,
                clip_id=None,
                stream_kind=ref.stream_kind,
                frame=frame,
            )
        )
    candidates = sorted(
        (c for c in clips if c.checked and c.imported_by is None and c.proposal.shooter and c.proposal.stage),
        key=lambda c: (c.proposal.role != "primary", c.index),
    )
    for c in candidates:
        key = (c.proposal.shooter, c.proposal.stage)
        if key in taken:
            continue
        taken.add(key)  # type: ignore[arg-type]
        out.append(
            SortReference(
                shooter=c.proposal.shooter,  # type: ignore[arg-type]
                stage=c.proposal.stage,  # type: ignore[arg-type]
                source="sort",
                video_path=None,
                video_id=None,
                clip_id=c.clip_id,
                stream_kind="auto",
                frame=c.thumbnail,
            )
        )
    return out, pending


def _propose(
    state: Any, record: ScanRecord, cards: list[ShooterScorecards], config: FootageSortConfig
) -> SortProposal:
    """The engine over the stored scan and the runs heard so far."""
    cache = _sort_dir(state) / RUNS_DIR
    clips = []
    for scanned in record.clips:
        heard = runs.cached_run(cache, Path(scanned.path))
        clips.append(
            scanned.clip.model_copy(update={"run_shots": heard.shots}) if heard is not None else scanned.clip
        )
    return propose(
        clips,
        cards,
        anchors=record.anchors,
        overrides=record.overrides,
        camera_shooters=record.camera_shooters,
        root_folder=Path(record.source_dir).name,
        config=config,
    )


def _to_hear(
    state: Any,
    record: ScanRecord,
    proposal: SortProposal,
    cards: list[ShooterScorecards],
    config: FootageSortConfig,
    registered: dict[Path, Registration],
    by_fingerprint: dict[str, Registration],
) -> list[ScannedClip]:
    """Clips no other evidence placed, not listened to yet and not on a stage
    already. None when no shooter has an official time to compare with."""
    if not any(c.times for c in cards):
        return []
    open_ids = {p.clip_id for p in proposal.clips if p.decided_by == "engine" and p.confidence == "needs_you"}
    cache = _sort_dir(state) / RUNS_DIR
    out = []
    for scanned in record.clips:
        if (
            scanned.clip.clip_id not in open_ids
            or not 0 < (scanned.clip.duration or 0) <= config.time_clip_max_s
        ):
            continue
        reg = _registration_of(registered, by_fingerprint, scanned.path, scanned.fingerprint)
        if (reg is None or not reg.assigned) and runs.cached_run(cache, Path(scanned.path)) is None:
            out.append(scanned)
    return out


def _view(state: Any, record: ScanRecord) -> SortView:
    cards, refs = _shooters(state)
    config = _config()
    proposal = _propose(state, record, cards, config)
    by_id = {p.clip_id: p for p in proposal.clips}
    # The engine ranks a run among the clips of this sort; the import never
    # replaces a stage's primary (a clip joins as secondary). Show what the
    # import will do, not a primary that would not happen.
    occupied = {
        (slug, stage.stage_number)
        for slug in match_model.Match.load(state.match_root).shooters
        for stage in state.shooter_project(slug).stages
        if stage.primary() is not None
    }
    for p in proposal.clips:
        if p.role == "primary" and (p.shooter, p.stage) in occupied:
            p.role = "secondary"
    anchored = {c.key for c in proposal.cameras if c.clock == "anchored"}
    registered = _registrations(state)
    by_fingerprint = _fingerprint_registrations(state)
    thumbs = _sort_dir(state) / "thumbs"
    clips = []
    for index, scanned in enumerate(record.clips):
        p = by_id[scanned.clip.clip_id]
        reg = _registration_of(registered, by_fingerprint, scanned.path, scanned.fingerprint)
        imported_by = reg.shooter if reg is not None and reg.assigned else None
        # Pre-checked: what the engine is sure of, and what the user's own
        # anchor placed (they answered for that camera already).
        sure = p.confidence == "high" or (p.confidence == "medium" and p.camera_key in anchored)
        default = sure and imported_by is None
        importable = p.shooter is not None and p.stage is not None and imported_by is None
        clips.append(
            ClipView(
                clip_id=scanned.clip.clip_id,
                index=index,
                folder=scanned.clip.folder,
                filename=scanned.clip.filename,
                start=scanned.clip.start,
                duration=scanned.clip.duration,
                model=scanned.clip.model or scanned.clip.make,
                imported_by=imported_by,
                unassigned_in=reg.shooter if reg is not None and not reg.assigned else None,
                thumbnail=scanned.thumbnail,
                strip=thumbnail.cached_strip(Path(scanned.path), thumbs) is not None,
                checked=importable and record.checked.get(scanned.clip.clip_id, default),
                proposal=p,
            )
        )
    references, frames_pending = _references(state, clips) if record.status == "ready" else ([], 0)
    return SortView(
        scan_id=record.scan_id,
        status=record.status,
        error=record.error,
        source_dir=record.source_dir,
        skipped_files=record.skipped_files,
        shooters=refs,
        stages=[
            SortStage(stage_number=s.stage_number, stage_name="" if s.placeholder else s.stage_name)
            for s in match_model.Match.load(state.match_root).stages
        ],
        cameras=proposal.cameras,
        clips=clips,
        strips_pending=(
            sum(1 for c in clips if not c.strip and (c.duration or 0) > 0) if record.status == "ready" else 0
        ),
        references=references,
        frames_pending=frames_pending,
        runs_pending=(
            len(_to_hear(state, record, proposal, cards, config, registered, by_fingerprint))
            if record.status == "ready"
            else 0
        ),
        anchors=record.anchors,
        overrides=record.overrides,
        camera_shooters=record.camera_shooters,
        user_checked=record.checked,
    )


def _config() -> FootageSortConfig:
    """From ``SPLITSMITH_CONFIG`` when set, like the coach thresholds."""
    raw = os.environ.get(ENV_CONFIG_FILE, "").strip()
    if not raw:
        return FootageSortConfig()
    return Config.load(Path(raw).expanduser()).footage_sort


def probe_clip(path: Path, *, timeout: float = 8.0) -> dict[str, Any]:
    """One ffprobe: duration, the embedded start, make and model. Missing
    values are ``None``; a failed probe yields all ``None``."""
    if not shutil.which("ffprobe"):
        return {}
    cmd = [
        "ffprobe",
        "-hide_banner",
        "-loglevel",
        "error",
        "-print_format",
        "json",
        "-show_entries",
        "format=duration:format_tags",
        str(path),
    ]
    try:
        completed = subprocess.run(
            cmd, check=True, capture_output=True, text=True, encoding="utf-8", timeout=timeout
        )
        fmt = json.loads(completed.stdout).get("format") or {}
    except (subprocess.SubprocessError, OSError, json.JSONDecodeError):
        return {}
    tags = {str(k).lower(): str(v) for k, v in (fmt.get("tags") or {}).items()}
    try:
        duration = float(fmt["duration"]) if fmt.get("duration") is not None else None
    except (TypeError, ValueError):
        duration = None
    return {
        "start": recording_start_from_tags(tags),
        "duration": duration,
        "make": tags.get("com.apple.quicktime.make") or tags.get("make"),
        "model": tags.get("com.apple.quicktime.model") or tags.get("model"),
    }


def _resolved(path: str | Path) -> Path:
    """The path as a lookup key: symlinks followed, Unicode composed. macOS
    lists names decomposed (``o`` + combining diaeresis) while a typed or
    pasted path is composed (``ö``); both open the same file, and a club
    mate's folder named after a match like "Höstfinalen" must match itself."""
    try:
        resolved = Path(path).resolve()
    except OSError:
        resolved = Path(path)
    return Path(unicodedata.normalize("NFC", str(resolved)))


def _registrations(state: Any) -> dict[Path, Registration]:
    """Resolved source path -> where it is registered. An assigned entry
    wins over an unassigned one for the same file."""
    out: dict[Path, Registration] = {}
    for slug in match_model.Match.load(state.match_root).shooters:
        project = state.shooter_project(slug)
        root = state.shooter_root(slug)
        entries = [(v, False) for v in project.unassigned_videos]
        entries += [(v, True) for s in project.stages for v in s.videos]
        for video, assigned in entries:
            try:
                source = _resolved(project.resolve_video_path(root, video.path))
            except OSError:
                continue
            if source in out and out[source].assigned and not assigned:
                continue
            out[source] = Registration(shooter=slug, video_path=video.path.as_posix(), assigned=assigned)
    return out


def _fingerprint_registrations(state: Any) -> dict[str, Registration]:
    """Content fingerprint -> where that recording is registered (#1124), the
    same precedence as :func:`_registrations`. Reads stored fingerprints
    only; :func:`_backfill_fingerprints` fills older videos at scan time."""
    out: dict[str, Registration] = {}
    for slug in match_model.Match.load(state.match_root).shooters:
        project = state.shooter_project(slug)
        entries = [(v, False) for v in project.unassigned_videos]
        entries += [(v, True) for s in project.stages for v in s.videos]
        for video, assigned in entries:
            if video.fingerprint is None:
                continue
            if video.fingerprint in out and out[video.fingerprint].assigned and not assigned:
                continue
            out[video.fingerprint] = Registration(
                shooter=slug, video_path=video.path.as_posix(), assigned=assigned
            )
    return out


def _registration_of(
    registered: dict[Path, Registration],
    by_fingerprint: dict[str, Registration],
    path: str | Path,
    fingerprint: str | None,
) -> Registration | None:
    """Where a file is registered: by its resolved path, else by content --
    the same clip arriving from a second path is the same clip (#1124)."""
    reg = registered.get(_resolved(path))
    if reg is None and fingerprint is not None:
        reg = by_fingerprint.get(fingerprint)
    return reg


def _backfill_fingerprints(state: Any) -> None:
    """Fill fingerprints on every shooter's videos registered before they
    existed, from sources reachable on this machine (#1124). Once per scan,
    so a review read never hashes files."""
    for slug in match_model.Match.load(state.match_root).shooters:
        project = state.shooter_project(slug)
        root = state.shooter_root(slug)
        if project.backfill_fingerprints(root):
            project.save(root)


def imported_elsewhere(state: Any, slug: str) -> dict[str, str]:
    """Content fingerprint -> why the per-shooter scan skips that recording
    (#1124): another shooter already has it. One run is one shooter's, so a
    copy of it reaching a second shooter's import is the same clip, not a
    new one. A clip on another shooter's stage reads "already imported for
    <name>"; one still in their unassigned tray says where it is, because
    the fix is moving it from there (#1227). Assigned wins, as in
    :func:`_registrations`. Backfills older videos first."""
    _backfill_fingerprints(state)
    match = match_model.Match.load(state.match_root)
    assigned: dict[str, str] = {}
    unassigned: dict[str, str] = {}
    for other in match.shooters:
        if other == slug:
            continue
        project = state.shooter_project(other)
        name = match.load_shooter(state.match_root, other).name or other
        for stage in project.stages:
            for video in stage.videos:
                if video.fingerprint is not None:
                    assigned.setdefault(video.fingerprint, f"already imported for {name}")
        in_tray = f"in {name}'s unassigned clips (move it from Unassigned)"
        for video in project.unassigned_videos:
            if video.fingerprint is not None:
                unassigned.setdefault(video.fingerprint, in_tray)
    return unassigned | assigned


def keep_this_shooters(
    state: Any,
    slug: str,
    project: Any,
    root: Path,
    suggestions: dict[int, StageAutoMatch],
) -> dict[int, StageAutoMatch]:
    """Filter the per-shooter scan's :meth:`MatchProject.auto_match`
    suggestions through the footage sort engine.

    ``auto_match`` sees one shooter's scorecard windows, and a squad mate's
    run minutes earlier falls in them (Höstfinalen XI 2026: Albin's glasses
    clips auto-assigned as Mathias's primaries). With two or more shooters
    in the match, a clip stays suggested only when the engine, over every
    shooter's scorecards, puts it on ``slug`` with ``high`` or ``medium``
    confidence; the rest stay unassigned for the sort. One shooter: the
    suggestions are returned as they are.
    """
    cards, _ = _shooters(state)
    if sum(1 for c in cards if c.scorecards) < 2 or not suggestions:
        return suggestions
    stored = [p for s in suggestions.values() for p in ([s.primary] if s.primary else []) + s.secondaries]
    clips = []
    for path in stored:
        source = project.resolve_video_path(root, path)
        meta = probe_clip(source)
        clips.append(
            SortClip(
                clip_id=path.as_posix(),
                folder=str(_resolved(source).parent),
                filename=source.name,
                start=meta.get("start"),
                duration=meta.get("duration"),
                make=meta.get("make"),
                model=meta.get("model"),
                modified=_modified(source),
            )
        )
    proposal = propose(clips, cards, config=_config())
    ours = {p.clip_id for p in proposal.clips if p.shooter == slug and p.confidence in ("high", "medium")}
    kept: dict[int, StageAutoMatch] = {}
    for stage_number, s in suggestions.items():
        if s.primary is None:
            secondaries = [p for p in s.secondaries if p.as_posix() in ours]
            if secondaries:
                kept[stage_number] = StageAutoMatch(primary=None, secondaries=secondaries)
            continue
        run = [p for p in [s.primary, *s.secondaries] if p.as_posix() in ours]
        if run:
            kept[stage_number] = StageAutoMatch(primary=run[0], secondaries=run[1:])
    return kept


def run_footage_sort_scan(handle: Any, *, state: Any, scan_id: str) -> None:
    """Job body for ``footage_sort_scan``: walk, probe, thumbnail, save."""
    record = _load(state, scan_id)
    source = Path(record.source_dir)
    try:
        if record.paths:
            videos = [Path(p) for p in record.paths]
        else:
            files = sorted(p for p in source.rglob("*") if p.is_file() and not p.name.startswith("."))
            videos = [p for p in files if p.suffix.lower() in VIDEO_EXTENSIONS]
            record.skipped_files = len(files) - len(videos)
        thumbs = _sort_dir(state) / "thumbs"
        _backfill_fingerprints(state)
        scanned: list[ScannedClip] = []
        for i, path in enumerate(videos):
            handle.check_cancel()
            handle.update(progress=i / max(len(videos), 1), message=f"Reading {path.name}")
            meta = probe_clip(path)
            folder = path.parent.relative_to(source).as_posix() if path.parent != source else ""
            clip = SortClip(
                clip_id=path.relative_to(source).as_posix(),
                folder=folder,
                filename=path.name,
                start=meta.get("start"),
                duration=meta.get("duration"),
                make=meta.get("make"),
                model=meta.get("model"),
                modified=_modified(path),
            )
            has_thumb = False
            try:
                thumbnail.ensure(path, cache_dir=thumbs, duration=meta.get("duration"))
                has_thumb = True
            except Exception:  # noqa: BLE001 -- a thumbnail never fails the scan
                logger.debug("footage sort: no thumbnail for %s", path, exc_info=True)
            try:
                fingerprint = clip_fingerprint(path)
            except OSError:
                fingerprint = None
            scanned.append(
                ScannedClip(
                    clip=clip,
                    path=str(path),
                    fingerprint=fingerprint,
                    thumbnail=has_thumb,
                )
            )
        record.clips = scanned
        record.status = "ready"
        handle.update(progress=1.0, message=f"{len(scanned)} videos read")
    except Exception as exc:
        record.status = "failed"
        record.error = str(exc)
        _save(state, record)
        raise
    _save(state, record)
    # The review is usable now; the compare panel's frames come first (a
    # hunt wants them before a hover preview), then the scrub strips.
    _build_frames(state, handle)
    _hear_runs(state, handle, record)
    # Scrub strips follow, one ffmpeg call each
    # (1-3 s from a USB drive). They are files, never fields on the record,
    # so this loop cannot race the user's decisions being saved.
    for i, item in enumerate(record.clips):
        handle.check_cancel()
        handle.update(progress=i / max(len(record.clips), 1), message=f"Preview {item.clip.filename}")
        if not item.clip.duration:
            continue
        try:
            thumbnail.ensure_strip(Path(item.path), cache_dir=thumbs, duration=item.clip.duration)
        except Exception:  # noqa: BLE001 -- a preview never fails the scan
            logger.debug("footage sort: no strip for %s", item.path, exc_info=True)


def _hear_runs(state: Any, handle: Any, record: ScanRecord) -> None:
    """Listen to the clips nothing else placed. Files, like the strips, so it
    cannot race the user's decisions."""
    cards, _ = _shooters(state)
    config = _config()
    waiting = _to_hear(
        state,
        record,
        _propose(state, record, cards, config),
        cards,
        config,
        _registrations(state),
        _fingerprint_registrations(state),
    )
    longest = max((t for c in cards for t in c.times.values()), default=0.0)
    for i, item in enumerate(waiting):
        handle.check_cancel()
        handle.update(progress=i / len(waiting), message=f"Listening to {item.clip.filename}")
        runs.ensure_run(
            _sort_dir(state) / RUNS_DIR,
            Path(item.path),
            item.clip,
            longest_s=longest,
            compute=state.compute,
        )


def _build_frames(state: Any, handle: Any) -> None:
    """Extract the missing reference frame of every project reference.
    A frame that fails is logged and skipped; the tile stays blank."""
    cache = _reference_dir(state)
    try:
        refs = _project_references(state)
    except Exception:  # noqa: BLE001 -- a project that will not load is not this job's failure
        logger.warning("footage sort: reference footage could not be listed", exc_info=True)
        return
    for ref in refs:
        handle.check_cancel()
        if reference.cached_frame(cache, ref) is not None or reference.frame_failed(cache, ref):
            continue
        handle.update(message=f"Frame for {ref.shooter} stage {ref.stage}")
        try:
            reference.ensure_frame(cache, ref)
        except Exception:  # noqa: BLE001 -- a frame never fails the job
            logger.warning(
                "footage sort: no reference frame for %s stage %s", ref.shooter, ref.stage, exc_info=True
            )
            reference.mark_failed(cache, ref)


def run_footage_sort_frames(handle: Any, *, state: Any, scan_id: str) -> None:
    """Job body for ``footage_sort_frames``: the frames a view found missing
    (a scan reopened later, an import mid-review, a re-trim), and the clips
    it found not listened to."""
    record = _load(state, scan_id)
    _build_frames(state, handle)
    _hear_runs(state, handle, record)


def _move_unassigned(
    state: Any,
    source_project: Any,
    source_root: Path,
    target_project: Any,
    target_root: Path,
    reg: Registration,
) -> Path:
    """Move one unassigned video between shooters with
    :func:`shooter_move.move_shooter` and return its path in the target.
    An unassigned video has no stage, so no audit is read or written."""
    from .shooter_move import move_shooter

    def no_audit(*_: Any) -> None:
        return None

    outcome = move_shooter(
        source_project=source_project,
        source_root=source_root,
        target_project=target_project,
        target_root=target_root,
        video_paths=[reg.video_path],
        load_target_audit=no_audit,
        save_target_audit=no_audit,
        load_source_audit=no_audit,
        clear_source_audit=no_audit,
        storage=state.storage,
    )
    if outcome.blocked:
        raise ValueError(outcome.blocked[0].reason)
    return Path(outcome.moved[0].video_path)


@router.post("/api/match/footage-sort/scan")
async def start_scan(req: ScanRequest, request: Request) -> dict[str, Any]:
    _local_only()
    state = request.app.state.splitsmith_state
    if len(match_model.Match.load(state.match_root).shooters) == 0:
        raise HTTPException(status_code=409, detail="add the match's shooters first")
    if sum([req.source_dir is not None, req.source_paths is not None, req.unassigned]) != 1:
        raise HTTPException(status_code=400, detail="give one of source_dir, source_paths or unassigned")
    paths: list[str] = []
    if req.source_paths is not None:
        files = [Path(p).expanduser() for p in req.source_paths]
        missing = [str(f) for f in files if not f.is_file()]
        if missing:
            raise HTTPException(status_code=400, detail=f"not a file: {missing[0]}")
        paths = sorted({str(f.resolve()) for f in files if f.suffix.lower() in VIDEO_EXTENSIONS})
        if not paths:
            raise HTTPException(status_code=400, detail="no video among the picked files")
        source = Path(os.path.commonpath(paths))
        if source.is_file():
            source = source.parent
    elif req.unassigned:
        paths = sorted(
            {str(path) for path, reg in _registrations(state).items() if not reg.assigned and path.is_file()}
        )
        if not paths:
            raise HTTPException(status_code=409, detail="no unassigned videos to sort")
        source = Path(os.path.commonpath(paths))
        if source.is_file():
            source = source.parent
    else:
        assert req.source_dir is not None
        source = Path(req.source_dir).expanduser()
        if not source.is_dir():
            raise HTTPException(status_code=400, detail=f"not a folder: {source}")
        source = source.resolve()
    record = ScanRecord(
        scan_id=uuid.uuid4().hex[:12], source_dir=str(source), paths=paths, created_at=datetime.now(UTC)
    )
    _save(state, record)
    job = await state.jobs.submit(kind=JOB_KIND, args={"scan_id": record.scan_id})
    return {"scan_id": record.scan_id, "job": job.model_dump(mode="json")}


@router.get("/api/match/footage-sort", response_model=list[SortSummary])
def list_sorts(request: Request) -> list[SortSummary]:
    """Sorts still open (scanning, or ready with clips left to place),
    newest first: Footage offers to continue them."""
    _local_only()
    state = request.app.state.splitsmith_state
    folder = _sort_dir(state)
    if not folder.is_dir():
        return []
    out: list[SortSummary] = []
    for path in folder.glob("*.json"):
        if "-report" in path.name:
            continue
        try:
            record = ScanRecord.model_validate_json(path.read_text(encoding="utf-8"))
        except ValueError:
            continue
        if record.status not in ("scanning", "ready"):
            continue
        left = _left_to_place(_view(state, record)) if record.status == "ready" else len(record.clips)
        if record.status == "ready" and left == 0:
            continue
        out.append(
            SortSummary(
                scan_id=record.scan_id,
                source_dir=record.source_dir,
                created_at=record.created_at,
                status=record.status,
                clips=len(record.clips),
                to_review=left,
            )
        )
    out.sort(key=lambda s: s.created_at, reverse=True)
    return out


@router.delete("/api/match/footage-sort/{scan_id}", response_model=SortSummary)
def discard_sort(scan_id: str, request: Request) -> SortSummary:
    """Drop a review. The record stays (status ``discarded``) for the audit
    trail; nothing imported is touched."""
    _local_only()
    state = request.app.state.splitsmith_state
    record = _load(state, scan_id)
    if record.status == "scanning":
        raise HTTPException(status_code=409, detail="the scan is still reading; discard it when it is done")
    record.status = "discarded"
    _save(state, record)
    return SortSummary(
        scan_id=record.scan_id,
        source_dir=record.source_dir,
        created_at=record.created_at,
        status=record.status,
        clips=len(record.clips),
        to_review=0,
    )


@router.get("/api/match/footage-sort/{scan_id}", response_model=SortView)
async def get_scan(scan_id: str, request: Request) -> SortView:
    _local_only()
    state = request.app.state.splitsmith_state
    view = await run_in_threadpool(_view, state, _load(state, scan_id))
    # A project reference without a frame, or a clip not listened to (the
    # app closed mid-scan, a decision taken back): queue the one job that
    # does both (never on a request), unless one is already at it; a
    # running scan does them in its own pass.
    if (
        (view.frames_pending > 0 or view.runs_pending > 0)
        and await state.jobs.find_active(kind=FRAMES_JOB_KIND) is None
        and await state.jobs.find_active(kind=JOB_KIND) is None
    ):
        await state.jobs.submit(kind=FRAMES_JOB_KIND, args={"scan_id": scan_id})
    return view


@router.put("/api/match/footage-sort/{scan_id}/decisions", response_model=SortView)
def put_decisions(scan_id: str, req: DecisionsRequest, request: Request) -> SortView:
    _local_only()
    state = request.app.state.splitsmith_state
    record = _load(state, scan_id)
    if record.status != "ready":
        raise HTTPException(status_code=409, detail=f"scan is {record.status}")
    known = {c.clip.clip_id for c in record.clips}
    unknown = [a.clip_id for a in req.anchors if a.clip_id not in known] + [
        o.clip_id for o in req.overrides if o.clip_id not in known
    ]
    if unknown:
        raise HTTPException(status_code=400, detail=f"unknown clips: {unknown[:3]}")
    record.anchors, record.overrides = req.anchors, req.overrides
    if req.camera_shooters is not None:
        record.camera_shooters = req.camera_shooters
    record.checked = {k: v for k, v in req.checked.items() if k in known}
    _save(state, record)
    return _view(state, record)


@router.get("/api/match/footage-sort/{scan_id}/thumbs/{index}.jpg")
def get_thumbnail(scan_id: str, index: int, request: Request) -> FileResponse:
    _local_only()
    state = request.app.state.splitsmith_state
    record = _load(state, scan_id)
    if not 0 <= index < len(record.clips):
        raise HTTPException(status_code=404, detail="no such clip")
    hit = thumbnail.cached(Path(record.clips[index].path), _sort_dir(state) / "thumbs")
    if hit is None:
        raise HTTPException(status_code=404, detail="no thumbnail")
    return FileResponse(hit, media_type="image/jpeg")


@router.get("/api/match/footage-sort/{scan_id}/thumbs/{index}/strip.jpg")
def get_strip(scan_id: str, index: int, request: Request) -> FileResponse:
    _local_only()
    state = request.app.state.splitsmith_state
    record = _load(state, scan_id)
    if not 0 <= index < len(record.clips):
        raise HTTPException(status_code=404, detail="no such clip")
    hit = thumbnail.cached_strip(Path(record.clips[index].path), _sort_dir(state) / "thumbs")
    if hit is None:
        raise HTTPException(status_code=404, detail="no strip yet")
    return FileResponse(hit, media_type="image/jpeg")


@router.get("/api/match/footage-sort/{scan_id}/reference-frames/{slug}/{stage}.jpg")
def get_reference_frame(scan_id: str, slug: str, stage: int, request: Request) -> FileResponse:
    """The compare panel's frame for a shooter's stage; 404 until built."""
    _local_only()
    state = request.app.state.splitsmith_state
    _load(state, scan_id)
    if slug not in match_model.Match.load(state.match_root).shooters:
        raise HTTPException(status_code=404, detail="shooter not found")
    ref = reference.project_reference(state.shooter_project(slug), state.shooter_root(slug), slug, stage)
    hit = reference.cached_frame(_reference_dir(state), ref) if ref is not None else None
    if hit is None:
        raise HTTPException(status_code=404, detail="no frame yet")
    return FileResponse(hit, media_type="image/jpeg")


@router.get("/api/match/footage-sort/{scan_id}/clips/{index}/video")
def get_clip_video(scan_id: str, index: int, request: Request) -> FileResponse:
    """The scanned file itself, so the review can play a clip before it is
    imported. Only files the scan recorded; range requests are served."""
    _local_only()
    state = request.app.state.splitsmith_state
    record = _load(state, scan_id)
    if not 0 <= index < len(record.clips):
        raise HTTPException(status_code=404, detail="no such clip")
    path = Path(record.clips[index].path)
    if not path.is_file():
        raise HTTPException(status_code=404, detail="file is gone")
    return FileResponse(path)


@router.post("/api/match/footage-sort/{scan_id}/import", response_model=ImportResponse)
async def import_scan(scan_id: str, req: ImportRequest, request: Request) -> ImportResponse:
    """Register and assign every checked clip under its shooter.

    The user confirmed each (shooter, stage) on the review page, so a clip
    joins its stage: as primary when the stage has none (the run's primary
    first, so the head cam wins), otherwise as secondary.
    """
    _local_only()
    state = request.app.state.splitsmith_state
    record = _load(state, scan_id)
    if record.status != "ready":
        raise HTTPException(status_code=409, detail=f"scan is {record.status}")
    view = _view(state, record)
    paths = {c.clip.clip_id: Path(c.path) for c in record.clips}
    wanted = set(req.shooters) if req.shooters is not None else None
    chosen = [c for c in view.clips if c.checked and (wanted is None or c.proposal.shooter in wanted)]
    # Primaries before secondaries so a run's primary claims an empty stage.
    chosen.sort(key=lambda c: (c.proposal.shooter or "", c.proposal.stage or 0, c.proposal.role != "primary"))
    imported: list[ImportedClip] = []
    not_imported = {c.clip_id: "not checked" for c in view.clips if not c.checked}
    not_imported.update(
        {c.clip_id: "another shooter's import" for c in view.clips if c.checked and c not in chosen}
    )
    queued: list[tuple[str, Any, int, Any]] = []
    # A review saved before fingerprints existed reaches here unbackfilled.
    # Off the event loop, like the per-shooter scan's (#1227).
    await run_in_threadpool(_backfill_fingerprints, state)
    registered = _registrations(state)
    by_fingerprint = _fingerprint_registrations(state)
    fingerprints = {c.clip.clip_id: c.fingerprint for c in record.clips}
    projects: dict[str, tuple[Any, Path]] = {}

    def project_of(slug: str) -> tuple[Any, Path]:
        if slug not in projects:
            projects[slug] = (state.shooter_project(slug), state.shooter_root(slug))
        return projects[slug]

    for c in chosen:
        slug = c.proposal.shooter
        stage_number = c.proposal.stage
        assert slug is not None and stage_number is not None
        project, root = project_of(slug)
        fingerprint = fingerprints.get(c.clip_id)
        if fingerprint is None:
            try:
                fingerprint = clip_fingerprint(paths[c.clip_id])
            except OSError:
                fingerprint = None
        reg = _registration_of(registered, by_fingerprint, paths[c.clip_id], fingerprint)
        if reg is not None and reg.assigned:
            # Placed already -- earlier, or by its copy earlier in this
            # import. Assigning it here would move it off its stage.
            not_imported[c.clip_id] = f"already imported for {reg.shooter}"
            continue
        try:
            if reg is None:
                video_path = project.register_video(paths[c.clip_id], root, link_mode=req.link_mode).path
            elif reg.shooter == slug:
                # Imported earlier under the right shooter, never placed.
                video_path = Path(reg.video_path)
            else:
                # Imported earlier under the wrong shooter (the per-shooter
                # Add footage files everything under the active one): move
                # it through the one move path there is, then place it.
                video_path = _move_unassigned(state, *project_of(reg.shooter), project, root, reg)
            stage = project.stage(stage_number)
            role = "primary" if stage.primary() is None and c.proposal.role == "primary" else "secondary"
            video = project.assign_video(video_path, to_stage_number=stage_number, role=role)
        except (FileNotFoundError, KeyError, ValueError) as exc:
            not_imported[c.clip_id] = str(exc)
            continue
        placed = Registration(shooter=slug, video_path=video.path.as_posix(), assigned=True)
        registered[_resolved(paths[c.clip_id])] = placed
        if fingerprint is not None:
            by_fingerprint[fingerprint] = placed
        imported.append(
            ImportedClip(
                clip_id=c.clip_id,
                shooter=slug,
                stage=stage_number,
                role=video.role,
                path=video.path.as_posix(),
            )
        )
        queued.append((slug, project, stage_number, video))
    for project, root in projects.values():
        project.save(root)
    queue_beep = getattr(request.app.state, "auto_queue_beep", None)
    if queue_beep is not None:
        for slug, project, stage_number, video in queued:
            await queue_beep(slug, project, stage_number, video)

    # Placed clips now count as imported in a fresh view. The sort closes
    # only when nothing is left that wants a decision: a camera still
    # waiting for its anchor keeps it open, offered on Footage to continue.
    remaining = _left_to_place(_view(state, record))
    if wanted is None and remaining == 0:
        record.status = "imported"
        _save(state, record)
    # One report per import: a review imported shooter by shooter keeps
    # every batch's record.
    report_path = _sort_dir(state) / f"{scan_id}-report.json"
    n = 2
    while report_path.exists():
        report_path = _sort_dir(state) / f"{scan_id}-report-{n}.json"
        n += 1
    atomic_write_json(
        report_path,
        {
            "scan_id": scan_id,
            "source_dir": record.source_dir,
            "imported_at": datetime.now(UTC).isoformat(),
            "skipped_files": record.skipped_files,
            "cameras": [c.model_dump(mode="json") for c in view.cameras],
            "clips": [
                {
                    "clip_id": c.clip_id,
                    "path": str(paths[c.clip_id]),
                    "proposal": c.proposal.model_dump(mode="json"),
                    "checked": c.checked,
                    "outcome": next(
                        (i.model_dump(mode="json") for i in imported if i.clip_id == c.clip_id),
                        {"not_imported": not_imported.get(c.clip_id, "")},
                    ),
                }
                for c in view.clips
            ],
        },
    )
    return ImportResponse(
        imported=imported, not_imported=not_imported, report=str(report_path), remaining=remaining
    )
