"""Where everything sits in a match video before it is rendered (spec
2026-12-28, B2).

The plan is the export's own composition (``match_exports.build_composition``)
walked by the renderer's own arithmetic (``mp4_render.planned_entries``), so
it can only differ from the render where the render leaves something out: a
card with no browser to draw it, a transition that fails.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import replace
from functools import lru_cache
from pathlib import Path

from pydantic import BaseModel

from .. import fcpxml_gen, mp4_render, music
from ..audit_data import StageExportError, audit_shots_to_engine_shots, read_audit_data
from ..fcpxml_gen import VideoMetadata
from ..match_project import MatchProject
from ..render_timeline import TimelineEntry
from . import match_exports


class PlanItem(BaseModel):
    """One card, clip, stage or transition, in seconds of the video."""

    kind: str
    #: The stage's name; "" for anything else.
    label: str = ""
    #: The stage's number in the match, for a stage.
    stage_number: int | None = None
    start: float
    end: float
    beep: float | None = None
    #: The stage's last shot; ``None`` when it has no shots.
    action_end: float | None = None
    #: The stage is not cut yet: its length is reckoned from its time.
    estimated: bool = False


class PlanMusic(BaseModel):
    """The song on the video (``music.Placement``) and its level."""

    start: float
    end: float
    song_start: float
    #: What could not be lined up as asked, for the user.
    note: str | None = None
    #: (seconds of the video, gain) with straight lines between: the page
    #: draws and plays these and works out none of its own.
    levels: list[tuple[float, float]]


class ExportPlan(BaseModel):
    seconds: float
    items: list[PlanItem]
    #: ``None`` when the body asks for no music.
    music: PlanMusic | None = None


def _plan_music(timeline: Sequence[TimelineEntry], bed: music.MusicBed) -> PlanMusic:
    track = music.load_track(bed.track)
    place = music.place_music(timeline, bed, track.seconds)
    return PlanMusic(
        start=place.start,
        end=place.end,
        song_start=place.song_start,
        note=place.note,
        levels=list(music.levels(timeline, bed, track, place)),
    )


@lru_cache(maxsize=256)
def _probed(path: Path, _mtime_ns: int, _size: int) -> VideoMetadata:
    return fcpxml_gen.probe_video(path)


def _probe(path: Path) -> VideoMetadata:
    """``probe_video``, once per file as it stands: the page asks for a plan
    at every change, and a match is a dozen trims."""
    stat = path.stat()
    return _probed(path, stat.st_mtime_ns, stat.st_size)


def _uncut(
    project: MatchProject, stages: Sequence[match_exports.MatchStageInput]
) -> tuple[dict[Path, VideoMetadata], set[int]]:
    """What the cuts still to be made will be as long as, and the stages
    they are the picture of. The export cuts from the pre-buffer before the
    beep to the post-buffer after the stage time (``trim.trim_video``)."""
    planned: dict[Path, VideoMetadata] = {}
    estimated: set[int] = set()
    for stage in stages:
        if not stage.trimmed_path.exists():
            estimated.add(stage.stage_number)
        seconds = stage.stage_time_seconds
        if seconds is None:
            try:
                shots = audit_shots_to_engine_shots(
                    read_audit_data(stage.audit_path), beep_time_in_source=0.0
                )
            except StageExportError:
                shots = []
            seconds = max((s.time_from_beep for s in shots), default=0.0)
        for cam in match_exports.stage_cameras(stage):
            if not cam.path.exists():
                planned[cam.path] = VideoMetadata(
                    width=1920,
                    height=1080,
                    duration_seconds=cam.beep_offset_seconds + seconds + project.trim_post_buffer_seconds,
                    frame_rate_num=30,
                    frame_rate_den=1,
                )
    return planned, estimated


def plan_export(
    project: MatchProject,
    root: Path,
    stage_numbers: Sequence[int],
    request: match_exports.MatchExportRequestData,
) -> ExportPlan:
    """The MP4's timeline for ``request``. Raises what the export's own
    composer raises for stages it cannot use."""
    stages = match_exports.stage_inputs_for_project(project, root, stage_numbers)
    planned, estimated = _uncut(project, stages)
    built = match_exports.build_composition(
        stages=stages,
        # Drawn over the picture or coloured: none of it takes time.
        request=replace(
            request, include_overlay=False, inset_camera=None, pip_layout="stacked", grade="none"
        ),
        probe=_probe,
        planned=planned,
    )
    timeline = mp4_render.plan_timeline(built.composition)
    entries = mp4_render.planned_entries(timeline)
    return ExportPlan(
        seconds=timeline.duration_seconds,
        items=[
            PlanItem(
                kind=entry.kind,
                label=(
                    built.composition.stages[entry.stage_index].name
                    if entry.kind == "stage" and entry.stage_index is not None
                    else ""
                ),
                stage_number=entry.stage_number,
                start=entry.start,
                end=entry.end,
                beep=entry.beep,
                action_end=entry.action_end,
                estimated=entry.stage_number in estimated,
            )
            for entry in entries
        ],
        music=_plan_music(entries, request.music) if request.music is not None else None,
    )
