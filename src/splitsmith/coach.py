"""Coaching annotations on audit-JSON shot dicts (issue #158).

The Coach page persists per-shot coaching data into the existing per-stage
audit JSON. The wire format is a flat extension of each ``shots[i]`` dict:

- ``interval_class``: one of the values in :data:`COACH_INTERVAL_CLASSES`
  or absent.
- ``interval_class_source``: ``"auto"`` or ``"manual"`` -- absent iff
  ``interval_class`` is absent. ``manual`` survives re-classification.
- ``improvement_flag``: bool, defaults False.
- ``makeup``: bool, defaults False. The shot repaired an earlier hit. A mark
  beside the class, not a class: a make-up can follow a split or a
  transition, and an older install raises on a class it does not know but
  keeps a key it does not know.
- ``coaching_note``: free text, absent when not set.

This module is the single source of truth for those field names and the
shape of a coach-annotated shot dict; the auto-classifier (#160), the
HTTP layer (#161), and the histogram path (#163) all go through it.

Pure functions only -- no I/O. Callers own the audit JSON read/write.
"""

from __future__ import annotations

import math
import os
import statistics
from collections.abc import Sequence
from pathlib import Path
from typing import Any, Final, Protocol, TypeVar, get_args

from .config import (
    CoachAutoClassifyConfig,
    Config,
    IntervalClass,
    IntervalClassSource,
    Shot,
    StageEvent,
)
from .runtime import ENV_CONFIG_FILE

COACH_INTERVAL_CLASSES: Final[tuple[str, ...]] = get_args(IntervalClass)
COACH_INTERVAL_CLASS_SOURCES: Final[tuple[str, ...]] = get_args(IntervalClassSource)

# Public field names. Importers should reference these constants rather
# than hard-coding strings so a future rename has one place to land.
FIELD_INTERVAL_CLASS: Final = "interval_class"
FIELD_INTERVAL_CLASS_SOURCE: Final = "interval_class_source"
FIELD_IMPROVEMENT_FLAG: Final = "improvement_flag"
FIELD_MAKEUP: Final = "makeup"
FIELD_COACHING_NOTE: Final = "coaching_note"

COACH_FIELDS: Final[tuple[str, ...]] = (
    FIELD_INTERVAL_CLASS,
    FIELD_INTERVAL_CLASS_SOURCE,
    FIELD_IMPROVEMENT_FLAG,
    FIELD_MAKEUP,
    FIELD_COACHING_NOTE,
)

#: A stage-level note on the stage audit doc (#1376): free text, written
#: on the Coach review page, absent when there is none. An older install
#: never reads it and keeps it through every save (audit docs are dicts).
#: Merged by sync like a shot's ``coaching_note``; private on a share.
FIELD_STAGE_NOTE: Final = "stage_note"


def read_coach_fields(shot: dict[str, Any]) -> dict[str, Any]:
    """Extract coach annotations from an audit-JSON shot dict.

    Returns a dict containing only the coach fields that are set, with
    canonical types. Fields that are absent or carry a placeholder value
    (False ``improvement_flag``, ``None`` note) are omitted from the
    return so callers can ``len()`` it to ask "is this shot annotated?".
    """
    out: dict[str, Any] = {}
    cls = shot.get(FIELD_INTERVAL_CLASS)
    src = shot.get(FIELD_INTERVAL_CLASS_SOURCE)
    if cls is not None:
        if cls not in COACH_INTERVAL_CLASSES:
            raise ValueError(f"unknown interval_class: {cls!r}")
        if src not in COACH_INTERVAL_CLASS_SOURCES:
            raise ValueError(
                f"interval_class_source must be one of {COACH_INTERVAL_CLASS_SOURCES} "
                f"when interval_class is set; got {src!r}"
            )
        out[FIELD_INTERVAL_CLASS] = cls
        out[FIELD_INTERVAL_CLASS_SOURCE] = src
    elif src is not None:
        raise ValueError("interval_class_source set without interval_class -- inconsistent state")
    flag = shot.get(FIELD_IMPROVEMENT_FLAG, False)
    if flag:
        out[FIELD_IMPROVEMENT_FLAG] = bool(flag)
    if shot.get(FIELD_MAKEUP) is True:
        out[FIELD_MAKEUP] = True
    note = shot.get(FIELD_COACHING_NOTE)
    if isinstance(note, str) and note != "":
        out[FIELD_COACHING_NOTE] = note
    return out


def write_coach_fields(
    shot: dict[str, Any],
    *,
    interval_class: str | None = None,
    interval_class_source: str | None = None,
    improvement_flag: bool | None = None,
    makeup: bool | None = None,
    coaching_note: str | None = None,
    clear_class: bool = False,
    clear_note: bool = False,
) -> dict[str, Any]:
    """Patch coach annotations on a shot dict, returning the same dict.

    Each kwarg defaults to ``None`` meaning "leave alone". Use
    ``clear_class=True`` to drop both class fields (e.g. when reverting a
    manual override back to auto-classified). Use ``clear_note=True`` to
    drop the note explicitly. ``improvement_flag`` and ``makeup`` are set
    with a literal bool; pass ``False`` to clear one.

    Validates the same invariant as :class:`Shot`: ``interval_class`` and
    ``interval_class_source`` must be set or unset together.
    """
    if clear_class:
        shot.pop(FIELD_INTERVAL_CLASS, None)
        shot.pop(FIELD_INTERVAL_CLASS_SOURCE, None)
    elif interval_class is not None or interval_class_source is not None:
        if interval_class is None or interval_class_source is None:
            raise ValueError("interval_class and interval_class_source must be set together")
        if interval_class not in COACH_INTERVAL_CLASSES:
            raise ValueError(f"unknown interval_class: {interval_class!r}")
        if interval_class_source not in COACH_INTERVAL_CLASS_SOURCES:
            raise ValueError(f"unknown interval_class_source: {interval_class_source!r}")
        shot[FIELD_INTERVAL_CLASS] = interval_class
        shot[FIELD_INTERVAL_CLASS_SOURCE] = interval_class_source

    if improvement_flag is not None:
        if improvement_flag:
            shot[FIELD_IMPROVEMENT_FLAG] = True
        else:
            shot.pop(FIELD_IMPROVEMENT_FLAG, None)

    if makeup is not None:
        if makeup:
            shot[FIELD_MAKEUP] = True
        else:
            shot.pop(FIELD_MAKEUP, None)

    if clear_note:
        shot.pop(FIELD_COACHING_NOTE, None)
    elif coaching_note is not None:
        if coaching_note == "":
            shot.pop(FIELD_COACHING_NOTE, None)
        else:
            shot[FIELD_COACHING_NOTE] = coaching_note

    return shot


# ---------------------------------------------------------------------------
# Auto-classifier (#160). The rule is purely a function of the gap to the
# previous shot (or "first shot" for index 0). Manual classifications are
# always preserved; auto-classifications are recomputed every call so a
# timing edit reflows automatically.
# ---------------------------------------------------------------------------


def _classify_gap(
    gap_s: float | None, config: CoachAutoClassifyConfig, *, reload_overlap: bool = False
) -> IntervalClass:
    """Map a gap to the auto-class. ``None`` means "this is shot 1".

    ``reload_overlap`` is the one input a stage event adds (spec
    2026-10-08): a gap long enough to be movement that overlaps a reload
    region is a reload. Splits and transitions never change -- a region
    spanning a shot says nothing about that shot's split.
    """
    if gap_s is None:
        return "first_shot"
    if gap_s <= config.split_max_s:
        return "split"
    if gap_s <= config.transition_max_s:
        return "transition"
    return "reload" if reload_overlap else "movement"


def gap_overlaps_reload(prev_t: float, t: float, events: Sequence[StageEvent]) -> bool:
    """True when the open interval (prev_t, t) overlaps a *confirmed* reload
    region (``source == "manual"``, the rule of ``events.confirmed``).

    An auto proposal is a guess nobody looked at: it shows on Breakdown and
    never touches a stored class, so every classifier caller (the audit
    writers, the coach GET's heal and ``stale``, Reclassify, ``match
    reclassify``) gets the same answer whatever list it passes."""
    return any(e.kind == "reload" and e.source == "manual" and e.start < t and prev_t < e.end for e in events)


def reload_hinted(gap_s: float | None, config: CoachAutoClassifyConfig) -> bool:
    """True when the auto-class is movement *and* the gap exceeds the
    reload-hint threshold. UI surfaces a "could be reload?" badge.
    """
    if gap_s is None:
        return False
    return gap_s > config.reload_hint_min_s


def likely_makeups(
    times: Sequence[float],
    *,
    expected_rounds: int | None,
    marked: int = 0,
    config: CoachAutoClassifyConfig,
) -> set[int]:
    """Indexes into ``times`` (seconds from the beep, ascending) of the shots
    that look most like make-ups. A suggestion only: nothing stores it.

    Only a stage shot with more rounds than its minimum has any, and never
    more than the surplus less those already ``marked``. Paper is shot in
    pairs, so a shot with no quick gap before or after it stands alone; of
    those the ones closest to the shot before come first, since a make-up
    stays on the target. A plate stands alone too, which is why the surplus
    caps it and the user has the last word.
    """
    if not expected_rounds or len(times) < 3:
        return set()
    room = len(times) - expected_rounds - marked
    if room <= 0:
        return set()
    gaps = [b - a for a, b in zip(times, times[1:], strict=False)]
    quick = statistics.quantiles(gaps, n=4)[0] * config.makeup_quick_factor
    alone = [
        (gaps[i - 1], i)
        for i in range(1, len(times))
        if quick < gaps[i - 1] <= config.split_max_s and (i == len(times) - 1 or gaps[i] > quick)
    ]
    return {i for _, i in sorted(alone)[:room]}


# ---------------------------------------------------------------------------
# Split statistics (#772). Best/avg/worst figures describe shooting, not
# the run's dead time, so only ``"split"``-classed intervals feed them.
# ---------------------------------------------------------------------------


def auto_classify_config() -> CoachAutoClassifyConfig:
    """The auto-classifier's thresholds, from ``SPLITSMITH_CONFIG`` (a YAML
    ``config.Config`` document) when set, else the shipped defaults.

    The one place the server, the CLI and the statistics read them.
    Every call site used to construct ``CoachAutoClassifyConfig()`` bare,
    which made "it is config" true on paper and false in practice: no
    running process ever loaded a config, so the defaults were the only
    values a user could get.
    """
    raw = os.environ.get(ENV_CONFIG_FILE, "").strip()
    if not raw:
        return CoachAutoClassifyConfig()
    return Config.load(Path(raw).expanduser()).coach_auto_classify


# The unclassified fallback mirrors the auto-classifier's split rule
# (``CoachAutoClassifyConfig.split_max_s``), so classifying a stage never
# moves the figures (issue #773). Read through the same accessor the
# classifier uses; a module-level constant froze the shipped default and
# ignored any configured value.
def split_stat_split_max() -> float:
    return auto_classify_config().split_max_s


#: The shipped default, for callers that want a fixed number in a
#: signature or a docstring. Runtime code reads :func:`split_stat_split_max`.
SPLIT_STAT_SPLIT_MAX: Final[float] = CoachAutoClassifyConfig().split_max_s


class SplitStatInterval(Protocol):
    """What :func:`statistic_splits` reads off a shot record."""

    @property
    def split(self) -> float: ...

    @property
    def interval_class(self) -> IntervalClass | None: ...


_Interval = TypeVar("_Interval", bound=SplitStatInterval)


def is_makeup(shot: object) -> bool:
    """Whether a shot record is marked a make-up. Read off the object rather
    than required by :class:`SplitStatInterval`, so a record with no such
    field is simply unmarked."""
    return getattr(shot, "makeup", False) is True


def statistic_splits(
    shots: Sequence[SplitStatInterval],
    *,
    split_max: float | None = None,
) -> list[float]:
    """The splits eligible for split statistics (best/avg/worst), in order.

    ``shots`` is one stage's full time-ordered shot sequence, draw first.
    On a stage with any classified interval, exactly the ``"split"``-classed
    intervals count - transitions, movement and reloads are the run's dead
    time, not its shooting. A stage with no classification at all falls
    back to the auto-classifier's split rule (:func:`_classify_gap`):
    index 0 is the draw, anything above ``split_max`` is not a split (the
    boundary itself is inclusive, as in the rule).

    A shot marked a make-up never counts, whatever its class: its gap is the
    cost of repairing a hit, not a split.

    An empty return is meaningful - a stage of transitions and reloads has
    no splits to average, and callers render nothing rather than a zero.

    Mirrored by ``statisticSplits`` in ``ui_static/src/lib/splits.ts``; if
    the rule changes, update both.

    Partial classification (#775): the save endpoint and the coach GET
    both run the auto-classifier, so an audited stage is fully classified
    for every shot that has ``ms_after_beep``. The ``any`` branch in
    :func:`statistic_split_shots` is therefore all-or-nothing in practice;
    shots without ``ms_after_beep`` never reach this function
    (audit_shots_to_engine_shots drops them).
    """
    return [s.split for s in statistic_split_shots(shots, split_max=split_max)]


def statistic_split_shots(
    shots: Sequence[_Interval],
    *,
    split_max: float | None = None,
) -> list[_Interval]:
    """The shots whose split :func:`statistic_splits` selects, in order -- the
    same rule, handing back the shots themselves so a caller can partition
    the selection by something else the shot carries (the stage summary's
    static and moving rows split it by ``TileShot.moving``)."""
    if any(s.interval_class is not None for s in shots):
        return [s for s in shots if s.interval_class == "split" and not is_makeup(s)]
    cutoff = split_max if split_max is not None else split_stat_split_max()
    return [s for i, s in enumerate(shots) if i > 0 and s.split <= cutoff and not is_makeup(s)]


def classify_intervals_in_dicts(
    shots: list[dict[str, Any]],
    config: CoachAutoClassifyConfig,
    *,
    events: Sequence[StageEvent] = (),
) -> list[dict[str, Any]]:
    """Apply the auto-classifier to a list of audit-JSON shot dicts.

    Mutates ``shots`` in place and returns it. Walks in time order (by
    ``ms_after_beep``, falling back to ``shot_number`` then list index).
    Shots whose ``interval_class_source`` is ``"manual"`` are left
    untouched. Shots with ``"auto"`` or no source are (re)written to the
    rule's verdict with ``source="auto"``.

    Required per-shot fields: ``ms_after_beep`` (number, milliseconds
    from the beep). Shots without it are skipped (no class is written).

    ``events`` (spec 2026-10-08) lets a would-be-movement gap that
    overlaps a confirmed reload region auto-class as ``reload`` instead; see
    :func:`_classify_gap`.
    """
    indexed = list(enumerate(shots))
    indexed.sort(key=_sort_key)
    prev_ms: float | None = None
    for _orig_idx, shot in indexed:
        # An unreadable time (a string, NaN: a hand-edited doc) is skipped
        # like a missing one; it sorts last, so it breaks no gap.
        ms = _readable_ms(shot)
        if ms is None:
            prev_ms = None
            continue
        gap_s: float | None
        if prev_ms is None:
            gap_s = None  # first shot in the stage
        else:
            gap_s = (float(ms) - prev_ms) / 1000.0
        prev_before = prev_ms
        prev_ms = float(ms)

        if shot.get(FIELD_INTERVAL_CLASS_SOURCE) == "manual":
            continue

        overlap = prev_before is not None and gap_overlaps_reload(
            prev_before / 1000.0, float(ms) / 1000.0, events
        )
        new_class = _classify_gap(gap_s, config, reload_overlap=overlap)
        write_coach_fields(
            shot,
            interval_class=new_class,
            interval_class_source="auto",
        )
    return shots


def heal_unclassified(
    shots: Any,
    config: CoachAutoClassifyConfig | None = None,
    *,
    events: Sequence[StageEvent] = (),
) -> bool:
    """Backfill ``interval_class`` on a legacy audit doc's shot list (#780).

    Every consumer of :func:`statistic_splits` that reads raw audit shots
    needs this: a doc written before #775 carries no classes at all, and
    without a heal it silently falls back to the threshold rule and
    reports different figures than its neighbours. This is the one
    definition of "needs a heal" -- four surfaces used to carry a copy and
    one had already drifted.

    ``shots`` is the raw ``audit["shots"]`` value, since that is what
    every caller has; anything that is not a list is "nothing to heal",
    and non-dict entries inside the list are skipped.

    Returns True iff the classifier ran, so a caller on a writable surface
    can decide whether to persist. Read-only surfaces (the share card, the
    overlay renderer, the compare payload) ignore the result: they must
    reach the same in-memory verdict without writing back.

    A shot with no ``interval_class`` but ``interval_class_source ==
    "manual"`` is an explicitly-cleared "do not reclassify" marker and
    does not call for a heal. :func:`classify_intervals_in_dicts` skips
    such a shot per-shot anyway, so this clause only decides whether the
    pass runs at all -- which is exactly what decides whether the other
    shots' stale auto classes get rewritten, and whether a persisting
    caller has anything to write.

    Mutates the shot dicts in place.
    """
    if not isinstance(shots, list):
        return False
    dicts = [s for s in shots if isinstance(s, dict)]
    needs_heal = any(
        _readable_ms(s) is not None
        and s.get(FIELD_INTERVAL_CLASS) is None
        and s.get(FIELD_INTERVAL_CLASS_SOURCE) != "manual"
        for s in dicts
    )
    if not needs_heal:
        return False
    classify_intervals_in_dicts(dicts, config or auto_classify_config(), events=events)
    return True


def classify_intervals_in_models(
    shots: list[Shot],
    config: CoachAutoClassifyConfig,
    *,
    events: Sequence[StageEvent] = (),
) -> list[Shot]:
    """Pydantic equivalent of :func:`classify_intervals_in_dicts`.

    Returns a new list of Shot instances; the inputs are not mutated.
    Walks in ``time_from_beep`` order (matching the dict path's behaviour).
    """
    indexed = sorted(enumerate(shots), key=lambda p: (p[1].time_from_beep, p[1].shot_number))
    new_classes: dict[int, tuple[IntervalClass | None, IntervalClassSource | None]] = {}
    prev_t: float | None = None
    for orig_idx, shot in indexed:
        t = shot.time_from_beep
        gap_s = None if prev_t is None else (t - prev_t)
        prev_t_before = prev_t
        prev_t = t
        if shot.interval_class_source == "manual":
            new_classes[orig_idx] = (shot.interval_class, "manual")
        else:
            overlap = prev_t_before is not None and gap_overlaps_reload(prev_t_before, t, events)
            new_classes[orig_idx] = (_classify_gap(gap_s, config, reload_overlap=overlap), "auto")
    out: list[Shot] = []
    for i, shot in enumerate(shots):
        cls, src = new_classes[i]
        out.append(shot.model_copy(update={"interval_class": cls, "interval_class_source": src}))
    return out


def is_classification_stale(
    shot: dict[str, Any] | Shot,
    *,
    gap_s: float | None,
    config: CoachAutoClassifyConfig,
    reload_overlap: bool = False,
) -> bool:
    """Return True iff the stored auto-classification disagrees with what
    the rule would assign now. Computed on read; never persisted.

    For ``manual`` shots the stale flag is also surfaced (the rule's
    verdict differs from the user's pick) so the UI can show a hint, but
    the caller decides whether to act on it. For shots with no class
    set, returns False.

    ``reload_overlap`` is whether the gap overlaps a confirmed reload region
    (:func:`gap_overlaps_reload`); without it a region-derived auto
    ``reload`` would read as stale against the region-blind rule.
    """
    if isinstance(shot, Shot):
        cls = shot.interval_class
    else:
        cls = shot.get(FIELD_INTERVAL_CLASS)
    if cls is None:
        return False
    return _classify_gap(gap_s, config, reload_overlap=reload_overlap) != cls


def _readable_ms(shot: dict[str, Any]) -> float | None:
    """``ms_after_beep`` as a finite number, else None (the rule of
    ``events.shot_ms``): a classifier pass never raises on a doc a coach GET
    has to serve."""
    raw = shot.get("ms_after_beep")
    if raw is None or isinstance(raw, bool):
        return None
    try:
        ms = float(raw)
    except (TypeError, ValueError):
        return None
    return ms if math.isfinite(ms) else None


def _sort_key(pair: tuple[int, dict[str, Any]]) -> tuple[float, int, int]:
    orig_idx, shot = pair
    ms = _readable_ms(shot)
    ms_key = ms if ms is not None else float("inf")
    sn = shot.get("shot_number")
    sn_key = int(sn) if isinstance(sn, (int, float)) else orig_idx
    return (ms_key, sn_key, orig_idx)
