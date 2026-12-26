"""Where one shooter's time goes, across every match they have checked.

Pure: callers hand in the shooter's checked stages and get back, per interval
type, the level they reach in their best quarter and the seconds every slower
interval cost against it. The measure is always the shooter's own; nobody
else's times are read.

Movement, reloads and activations depend on the stage as much as on the
shooter (how far, how many), so ``stage_dependent`` marks them and the page
says so. A make-up is no split or transition and is left out, as in the match
distributions; a draw from a table or an unloaded start is no draw.
"""

from __future__ import annotations

import statistics
from collections.abc import Sequence
from datetime import UTC, date, datetime

from pydantic import BaseModel, Field

from .coach import FIELD_INTERVAL_CLASS, FIELD_MAKEUP, classify_intervals_in_dicts
from .config import AcrossMatchesConfig, CoachAutoClassifyConfig, IntervalClass
from .events import confirmed_from_doc

STAGE_DEPENDENT: frozenset[IntervalClass] = frozenset({"movement", "reload", "activation"})


class CheckedStage(BaseModel):
    """One stage the shooter's shots were checked on, with its audit doc."""

    stage_number: int
    stage_name: str
    standard_start: bool = True
    doc: dict


class CheckedMatch(BaseModel):
    """One match of the shooter's, holding only its checked stages."""

    match_id: str | None
    match_name: str
    match_date: date | None = None
    updated_at: datetime
    slug: str
    shooter_name: str
    stages: list[CheckedStage] = Field(default_factory=list)


class SlowInterval(BaseModel):
    """One interval, with what a link to its shot needs."""

    match_id: str | None
    match_name: str
    slug: str
    stage_number: int
    stage_name: str
    shot_number: int
    at_s: float
    seconds: float


class ClassTime(BaseModel):
    """One interval type. ``good_s`` is the shooter's best quarter and
    ``lost_s`` the sum of what every slower interval took beyond it."""

    interval_class: IntervalClass
    stage_dependent: bool
    count: int
    good_s: float
    median_s: float
    lost_s: float
    lost_per_stage_s: float
    slowest: list[SlowInterval]


class MatchTime(BaseModel):
    """One match in date order. A figure with too few intervals is ``None``."""

    match_id: str | None
    match_name: str
    match_date: date | None
    slug: str
    stage_count: int
    draw_s: float | None
    split_s: float | None
    transition_s: float | None


class ShooterTime(BaseModel):
    """``shooter_id`` is ``None`` when the account has not said who it is."""

    shooter_id: int | None = None
    name: str | None = None
    you: bool = False
    stage_count: int = 0
    classes: list[ClassTime] = Field(default_factory=list)
    matches: list[MatchTime] = Field(default_factory=list)


def stage_intervals(
    match: CheckedMatch, stage: CheckedStage, coach: CoachAutoClassifyConfig
) -> list[tuple[IntervalClass, SlowInterval]]:
    """The stage's intervals by type, the draw first, in time order."""
    raw = stage.doc.get("shots")
    shots = [
        dict(s)
        for s in (raw if isinstance(raw, list) else [])
        if isinstance(s, dict) and isinstance(s.get("ms_after_beep"), int | float)
    ]
    classify_intervals_in_dicts(shots, coach, events=confirmed_from_doc(stage.doc))
    shots.sort(key=lambda s: float(s["ms_after_beep"]))
    out: list[tuple[IntervalClass, SlowInterval]] = []
    before = 0.0
    for index, shot in enumerate(shots):
        at = float(shot["ms_after_beep"]) / 1000.0
        seconds, before = at - before, at
        cls = shot.get(FIELD_INTERVAL_CLASS)
        # The first shot is timed from the beep whatever it is called, and
        # nothing later can be a draw.
        if cls is None or (cls == "first_shot") != (index == 0) or shot.get(FIELD_MAKEUP) is True:
            continue
        if cls == "first_shot" and not stage.standard_start:
            continue
        out.append(
            (
                cls,
                SlowInterval(
                    match_id=match.match_id,
                    match_name=match.match_name,
                    slug=match.slug,
                    stage_number=stage.stage_number,
                    stage_name=stage.stage_name,
                    shot_number=int(shot.get("shot_number") or index + 1),
                    at_s=at,
                    seconds=seconds,
                ),
            )
        )
    return out


def _class_time(
    cls: IntervalClass, entries: list[SlowInterval], stage_count: int, config: AcrossMatchesConfig
) -> ClassTime | None:
    if len(entries) < config.min_intervals:
        return None
    values = [e.seconds for e in entries]
    good = statistics.quantiles(values, n=4)[0]
    lost = sum(v - good for v in values if v > good)
    return ClassTime(
        interval_class=cls,
        stage_dependent=cls in STAGE_DEPENDENT,
        count=len(values),
        good_s=good,
        median_s=statistics.median(values),
        lost_s=lost,
        lost_per_stage_s=lost / stage_count,
        slowest=sorted(entries, key=lambda e: e.seconds, reverse=True)[: config.slowest],
    )


def _in_date_order(matches: Sequence[CheckedMatch]) -> list[CheckedMatch]:
    """Oldest first, by the match's date, else by when it was last worked on."""

    def key(m: CheckedMatch) -> tuple[date, str]:
        return (m.match_date or m.updated_at.astimezone(UTC).date(), m.match_name)

    return sorted(matches, key=key)


def shooter_time(
    matches: Sequence[CheckedMatch],
    *,
    coach: CoachAutoClassifyConfig,
    config: AcrossMatchesConfig,
) -> ShooterTime:
    """The shooter's types, most seconds lost first, and their matches in date
    order. Matches without a checked stage are left out."""
    pool: dict[IntervalClass, list[SlowInterval]] = {}
    rows: list[MatchTime] = []
    stage_count = 0
    for match in _in_date_order([m for m in matches if m.stages]):
        own: dict[IntervalClass, list[float]] = {}
        for stage in match.stages:
            for cls, interval in stage_intervals(match, stage, coach):
                pool.setdefault(cls, []).append(interval)
                own.setdefault(cls, []).append(interval.seconds)
        stage_count += len(match.stages)

        def median(cls: IntervalClass, own: dict[IntervalClass, list[float]] = own) -> float | None:
            values = own.get(cls, [])
            return statistics.median(values) if len(values) >= config.min_per_match else None

        rows.append(
            MatchTime(
                match_id=match.match_id,
                match_name=match.match_name,
                match_date=match.match_date,
                slug=match.slug,
                stage_count=len(match.stages),
                draw_s=median("first_shot"),
                split_s=median("split"),
                transition_s=median("transition"),
            )
        )
    classes = [
        found
        for cls, entries in pool.items()
        if (found := _class_time(cls, entries, stage_count, config)) is not None
    ]
    classes.sort(key=lambda c: c.lost_s, reverse=True)
    return ShooterTime(stage_count=stage_count, classes=classes, matches=rows)
