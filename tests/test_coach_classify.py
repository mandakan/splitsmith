"""Auto-classifier tests for Coach (issue #160).

Covers the gap-time rule table, manual stickiness, stale detection, and
the four edit cases the auto-classifier must handle when Audit moves /
inserts / deletes shots.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import pytest

from splitsmith.coach import (
    classify_intervals_in_dicts,
    classify_intervals_in_models,
    heal_unclassified,
    is_classification_stale,
    likely_makeups,
    read_coach_fields,
    reload_hinted,
    statistic_splits,
)
from splitsmith.config import CoachAutoClassifyConfig, Shot, StageEvent


@pytest.fixture
def cfg() -> CoachAutoClassifyConfig:
    return CoachAutoClassifyConfig()


def _shot(n: int, ms: int, **extra: Any) -> dict[str, Any]:
    base: dict[str, Any] = {"shot_number": n, "ms_after_beep": ms}
    base.update(extra)
    return base


# ---------------------------------------------------------------------------
# Rule table
# ---------------------------------------------------------------------------


def test_first_shot_classified_first_shot(cfg: CoachAutoClassifyConfig) -> None:
    shots = [_shot(1, 1500), _shot(2, 1700)]
    classify_intervals_in_dicts(shots, cfg)
    assert shots[0]["interval_class"] == "first_shot"
    assert shots[0]["interval_class_source"] == "auto"


def test_split_under_threshold(cfg: CoachAutoClassifyConfig) -> None:
    # gap = 0.30 s
    shots = [_shot(1, 1500), _shot(2, 1800)]
    classify_intervals_in_dicts(shots, cfg)
    assert shots[1]["interval_class"] == "split"


def test_split_at_boundary_inclusive(cfg: CoachAutoClassifyConfig) -> None:
    # gap exactly == split_max_s (1.00) -> split
    shots = [_shot(1, 1500), _shot(2, 2500)]
    classify_intervals_in_dicts(shots, cfg)
    assert shots[1]["interval_class"] == "split"


def test_transition_in_band(cfg: CoachAutoClassifyConfig) -> None:
    # gap = 1.50 s
    shots = [_shot(1, 1500), _shot(2, 3000)]
    classify_intervals_in_dicts(shots, cfg)
    assert shots[1]["interval_class"] == "transition"


def test_transition_at_boundary_inclusive(cfg: CoachAutoClassifyConfig) -> None:
    # gap exactly == transition_max_s (2.00)
    shots = [_shot(1, 1500), _shot(2, 3500)]
    classify_intervals_in_dicts(shots, cfg)
    assert shots[1]["interval_class"] == "transition"


def test_movement_above_transition(cfg: CoachAutoClassifyConfig) -> None:
    # gap = 2.20 s
    shots = [_shot(1, 1500), _shot(2, 3700)]
    classify_intervals_in_dicts(shots, cfg)
    assert shots[1]["interval_class"] == "movement"
    assert reload_hinted(2.2, cfg) is False


def test_movement_with_reload_hint(cfg: CoachAutoClassifyConfig) -> None:
    # gap = 3.00 s -> still movement, but reload_hinted=True
    shots = [_shot(1, 1500), _shot(2, 4500)]
    classify_intervals_in_dicts(shots, cfg)
    assert shots[1]["interval_class"] == "movement"
    assert reload_hinted(3.0, cfg) is True


def test_no_auto_assigns_reload_or_activation(cfg: CoachAutoClassifyConfig) -> None:
    # Spread of gaps across the full range; only first_shot/split/transition/movement.
    shots = [
        _shot(1, 1500),
        _shot(2, 1800),  # 0.30 split
        _shot(3, 2700),  # 0.90 transition
        _shot(4, 4200),  # 1.50 movement
        _shot(5, 8000),  # 3.80 movement (reload-hinted)
    ]
    classify_intervals_in_dicts(shots, cfg)
    classes = {s["interval_class"] for s in shots}
    assert "reload" not in classes
    assert "activation" not in classes


# ---------------------------------------------------------------------------
# Manual stickiness
# ---------------------------------------------------------------------------


def test_manual_class_preserved(cfg: CoachAutoClassifyConfig) -> None:
    shots = [
        _shot(1, 1500),
        _shot(
            2,
            5000,
            interval_class="reload",
            interval_class_source="manual",
            coaching_note="reloaded after array",
        ),
    ]
    classify_intervals_in_dicts(shots, cfg)
    assert shots[1]["interval_class"] == "reload"
    assert shots[1]["interval_class_source"] == "manual"
    assert shots[1]["coaching_note"] == "reloaded after array"


def test_manual_stays_stale_when_rule_disagrees(cfg: CoachAutoClassifyConfig) -> None:
    # Auto would call this "movement"; user marked it "reload". Both stay
    # set after re-classification, and is_classification_stale flags it.
    shots = [
        _shot(1, 1500),
        _shot(2, 5000, interval_class="reload", interval_class_source="manual"),
    ]
    classify_intervals_in_dicts(shots, cfg)
    assert shots[1]["interval_class"] == "reload"
    gap_s = (5000 - 1500) / 1000.0
    assert is_classification_stale(shots[1], gap_s=gap_s, config=cfg) is True


# ---------------------------------------------------------------------------
# Stale detection on auto entries
# ---------------------------------------------------------------------------


def test_auto_stale_when_gap_changes(cfg: CoachAutoClassifyConfig) -> None:
    shots = [_shot(1, 1500), _shot(2, 1800)]
    classify_intervals_in_dicts(shots, cfg)
    assert shots[1]["interval_class"] == "split"
    # Audit edit: shift shot 2 later so the gap is now 1.40 s -> transition.
    new_gap = 1.40
    assert is_classification_stale(shots[1], gap_s=new_gap, config=cfg) is True
    # Reclassify with the new gap; stale clears.
    shots[1]["ms_after_beep"] = 2900
    classify_intervals_in_dicts(shots, cfg)
    assert shots[1]["interval_class"] == "transition"
    assert is_classification_stale(shots[1], gap_s=new_gap, config=cfg) is False


def test_unannotated_never_stale(cfg: CoachAutoClassifyConfig) -> None:
    shot = _shot(1, 1500)
    assert is_classification_stale(shot, gap_s=0.3, config=cfg) is False


def test_region_derived_reload_is_stale_only_without_the_region(cfg: CoachAutoClassifyConfig) -> None:
    shot = _shot(2, 4500, interval_class="reload", interval_class_source="auto")
    assert is_classification_stale(shot, gap_s=3.0, config=cfg, reload_overlap=True) is False
    assert is_classification_stale(shot, gap_s=3.0, config=cfg) is True


# ---------------------------------------------------------------------------
# Edit handling
# ---------------------------------------------------------------------------


def test_move_timestamp_recomputes_neighbours(cfg: CoachAutoClassifyConfig) -> None:
    # Shot 2 sits at 0.30 split from shot 1, and shot 3 at 0.30 split from shot 2.
    shots = [_shot(1, 1500), _shot(2, 1800), _shot(3, 2100)]
    classify_intervals_in_dicts(shots, cfg)
    assert [s["interval_class"] for s in shots] == ["first_shot", "split", "split"]

    # Audit moves shot 2 to ms 2900 -> gap_2_from_1 = 1.40 (transition),
    # and shot 3 to ms 5100 -> gap_3_from_2 = 2.20 (movement).
    shots[1]["ms_after_beep"] = 2900
    shots[2]["ms_after_beep"] = 5100
    classify_intervals_in_dicts(shots, cfg)
    assert [s["interval_class"] for s in shots] == [
        "first_shot",
        "transition",
        "movement",
    ]


def test_move_timestamp_preserves_manual(cfg: CoachAutoClassifyConfig) -> None:
    shots = [
        _shot(1, 1500),
        _shot(2, 1800, interval_class="reload", interval_class_source="manual"),
        _shot(3, 2100),
    ]
    classify_intervals_in_dicts(shots, cfg)
    # Now move shot 1 later; shot 2 is manual so it stays "reload"; shot 3
    # gets recomputed against shot 2's new timestamp (unchanged here).
    shots[0]["ms_after_beep"] = 1700
    classify_intervals_in_dicts(shots, cfg)
    assert shots[1]["interval_class"] == "reload"
    assert shots[1]["interval_class_source"] == "manual"
    assert shots[2]["interval_class"] == "split"


def test_delete_shot_recomputes_trailing(cfg: CoachAutoClassifyConfig) -> None:
    shots = [_shot(1, 1500), _shot(2, 2200), _shot(3, 3000)]
    classify_intervals_in_dicts(shots, cfg)
    # Delete shot 2; shot 3's interval is now (3000 - 1500) = 1.50 -> transition.
    del shots[1]
    classify_intervals_in_dicts(shots, cfg)
    assert [s["interval_class"] for s in shots] == ["first_shot", "transition"]


def test_insert_shot_classifies_new_and_neighbours(cfg: CoachAutoClassifyConfig) -> None:
    shots = [_shot(1, 1500), _shot(2, 4000)]  # gap 2.5 -> movement
    classify_intervals_in_dicts(shots, cfg)
    assert shots[1]["interval_class"] == "movement"
    # User inserts a missed shot at ms 2200; reorder by shot_number.
    inserted = _shot(99, 2800)  # caller assigns proper shot_number later
    shots.insert(1, inserted)
    classify_intervals_in_dicts(shots, cfg)
    # Sort key uses ms_after_beep so the order is 1500/2800/4000.
    classified = sorted(shots, key=lambda s: s["ms_after_beep"])
    assert classified[0]["interval_class"] == "first_shot"
    assert classified[1]["interval_class"] == "transition"  # 1.30 s gap
    assert classified[2]["interval_class"] == "transition"  # 1.20 s gap


def test_bulk_redetect_drops_annotations(cfg: CoachAutoClassifyConfig) -> None:
    # Caller controls bulk re-detect; the function only sees the new list.
    # Old manual annotations on dropped shots are gone because they were
    # attached to those dicts, which the caller replaced.
    new_shots = [_shot(1, 1500), _shot(2, 1800)]
    classify_intervals_in_dicts(new_shots, cfg)
    assert new_shots[0]["interval_class"] == "first_shot"
    assert new_shots[1]["interval_class"] == "split"
    # No ghost manual data carried over -- nothing to assert beyond that
    # the new shots got auto classifications cleanly.
    for s in new_shots:
        assert s["interval_class_source"] == "auto"


# ---------------------------------------------------------------------------
# Pydantic Shot path mirrors the dict path
# ---------------------------------------------------------------------------


def _model_shot(n: int, t: float, **extra: Any) -> Shot:
    base: dict[str, Any] = {
        "shot_number": n,
        "time_absolute": t,
        "time_from_beep": t,
        "split": 0.0,
        "peak_amplitude": 0.5,
        "confidence": 0.9,
    }
    base.update(extra)
    return Shot(**base)


def test_classify_models_matches_dicts(cfg: CoachAutoClassifyConfig) -> None:
    models = [
        _model_shot(1, 1.5),
        _model_shot(2, 1.8),  # 0.30 split
        _model_shot(3, 3.3),  # 1.50 transition
    ]
    out = classify_intervals_in_models(models, cfg)
    assert [s.interval_class for s in out] == ["first_shot", "split", "transition"]
    assert all(s.interval_class_source == "auto" for s in out)
    # Inputs not mutated.
    assert all(s.interval_class is None for s in models)


def test_classify_models_preserves_manual(cfg: CoachAutoClassifyConfig) -> None:
    models = [
        _model_shot(1, 1.5),
        _model_shot(2, 5.0, interval_class="reload", interval_class_source="manual"),
    ]
    out = classify_intervals_in_models(models, cfg)
    assert out[1].interval_class == "reload"
    assert out[1].interval_class_source == "manual"


# ---------------------------------------------------------------------------
# read_coach_fields surfaces auto-written class+source pair
# ---------------------------------------------------------------------------


def test_auto_written_fields_round_trip(cfg: CoachAutoClassifyConfig) -> None:
    shots = [_shot(1, 1500), _shot(2, 1800)]
    classify_intervals_in_dicts(shots, cfg)
    fields = read_coach_fields(shots[1])
    assert fields == {"interval_class": "split", "interval_class_source": "auto"}


# ---------------------------------------------------------------------------
# statistic_splits: which intervals feed best/avg/worst (issue #772)
# ---------------------------------------------------------------------------


@dataclass
class _Gap:
    split: float
    interval_class: str | None = None


def test_statistic_splits_counts_only_split_classed_intervals() -> None:
    shots = [
        _Gap(1.5, "first_shot"),
        _Gap(0.2, "split"),
        _Gap(2.6, "reload"),
        _Gap(0.3, "split"),
        _Gap(0.8, "transition"),
        _Gap(1.9, "movement"),
    ]
    assert statistic_splits(shots) == [0.2, 0.3]


def test_statistic_splits_unclassified_falls_back_to_draw_and_threshold() -> None:
    # No classification anywhere: the auto-classifier's split rule applies -
    # index 0 is the draw, anything above split_max_s (1.0s) is not a
    # split. The 1.0 boundary itself is inclusive, exactly as in
    # _classify_gap, so classifying the stage never moves the figures
    # (issue #773).
    shots = [_Gap(1.5), _Gap(0.2), _Gap(2.6), _Gap(1.0), _Gap(0.3), _Gap(1.2)]
    assert statistic_splits(shots) == [0.2, 1.0, 0.3]


def test_statistic_splits_partial_classification_trusts_the_classes() -> None:
    # One classified shot makes the stage classified: unclassed intervals
    # are not splits, however small their gap.
    shots = [_Gap(1.5), _Gap(0.2, "split"), _Gap(0.25)]
    assert statistic_splits(shots) == [0.2]


def test_statistic_splits_without_split_intervals_yields_nothing() -> None:
    shots = [_Gap(1.5, "first_shot"), _Gap(2.6, "reload"), _Gap(1.2, "transition")]
    assert statistic_splits(shots) == []
    assert statistic_splits([]) == []


# ---------------------------------------------------------------------------
# heal_unclassified: the single definition of "this doc needs a backfill"
# (issue #780). Four surfaces used to carry their own copy of the guard.
# ---------------------------------------------------------------------------


def test_heal_unclassified_backfills_a_legacy_doc() -> None:
    shots = [_shot(1, 1500), _shot(2, 1800)]
    assert heal_unclassified(shots) is True
    assert [s["interval_class"] for s in shots] == ["first_shot", "split"]
    assert all(s["interval_class_source"] == "auto" for s in shots)


def test_heal_unclassified_is_a_no_op_on_a_classified_doc() -> None:
    shots = [_shot(1, 1500), _shot(2, 1800)]
    heal_unclassified(shots)
    before = [dict(s) for s in shots]
    assert heal_unclassified(shots) is False
    assert shots == before


def test_heal_unclassified_takes_a_config() -> None:
    # 0.30 s gap, but split_max_s is below it: the caller's config wins.
    shots = [_shot(1, 1500), _shot(2, 1800)]
    assert heal_unclassified(shots, CoachAutoClassifyConfig(split_max_s=0.2)) is True
    assert shots[1]["interval_class"] == "transition"


def test_heal_unclassified_skips_a_doc_whose_only_gap_is_a_cleared_manual() -> None:
    # ``interval_class`` unset with ``interval_class_source == "manual"``
    # is the "explicitly cleared, do not reclassify" marker. It is the one
    # state where the ``!= manual`` clause changes anything: without it the
    # pass runs and rewrites the *other* shots' stale auto classes. Only a
    # hand-edited or imported doc reaches this shape (write_coach_fields
    # sets both fields or neither), but all four surfaces must agree on it.
    shots = [
        _shot(1, 1500, interval_class="movement", interval_class_source="auto"),  # stale on purpose
        _shot(2, 1800, interval_class_source="manual"),
    ]
    assert heal_unclassified(shots) is False
    assert shots[0]["interval_class"] == "movement"
    assert shots[1].get("interval_class") is None


def test_heal_unclassified_runs_for_others_but_spares_the_cleared_manual() -> None:
    shots = [_shot(1, 1500), _shot(2, 1800, interval_class_source="manual")]
    assert heal_unclassified(shots) is True
    assert shots[0]["interval_class"] == "first_shot"
    assert shots[1].get("interval_class") is None


def test_heal_unclassified_ignores_shots_without_ms_after_beep() -> None:
    # No gap to classify, so nothing to heal -- and nothing written.
    shots = [{"shot_number": 1}, {"shot_number": 2}]
    assert heal_unclassified(shots) is False
    assert shots == [{"shot_number": 1}, {"shot_number": 2}]


@pytest.mark.parametrize("raw", [None, {}, "shots", 3, [None, "nope", 5]])
def test_heal_unclassified_tolerates_a_malformed_shots_value(raw: Any) -> None:
    # Every caller hands over ``audit["shots"]`` straight off a JSON doc.
    assert heal_unclassified(raw) is False


def test_heal_unclassified_classifies_around_non_dict_entries() -> None:
    shots: list[Any] = [_shot(1, 1500), "junk", _shot(2, 1800)]
    assert heal_unclassified(shots) is True
    assert [shots[0]["interval_class"], shots[2]["interval_class"]] == ["first_shot", "split"]


def test_auto_classify_config_reads_the_env_yaml(tmp_path, monkeypatch) -> None:
    """``SPLITSMITH_CONFIG`` is the one way to tune the thresholds without a
    code change; unset, the shipped defaults apply."""
    from splitsmith.coach import auto_classify_config, split_stat_split_max
    from splitsmith.runtime import ENV_CONFIG_FILE

    monkeypatch.delenv(ENV_CONFIG_FILE, raising=False)
    assert auto_classify_config().split_max_s == 1.0
    assert auto_classify_config().transition_max_s == 2.0
    cfg = tmp_path / "splitsmith.yaml"
    cfg.write_text("coach_auto_classify:\n  split_max_s: 0.7\n  transition_max_s: 1.4\n", encoding="utf-8")
    monkeypatch.setenv(ENV_CONFIG_FILE, str(cfg))
    assert auto_classify_config().split_max_s == 0.7
    assert split_stat_split_max() == 0.7
    shots = [_Gap(1.5), _Gap(0.7), _Gap(0.8)]
    assert statistic_splits(shots) == [0.7]


# ---------------------------------------------------------------------------
# Reload regions hint the auto-classifier (spec 2026-10-08)
# ---------------------------------------------------------------------------


def _reload(start: float, end: float) -> StageEvent:
    return StageEvent(id="evt-1", kind="reload", start=start, end=end, source="manual")


def test_long_gap_overlapping_a_reload_region_classes_reload(cfg: CoachAutoClassifyConfig) -> None:
    shots = [_shot(1, 1000), _shot(2, 3800)]  # 2.8 s gap -> movement by the thresholds
    classify_intervals_in_dicts(shots, cfg, events=[_reload(1.9, 3.2)])
    assert shots[1]["interval_class"] == "reload"
    assert shots[1]["interval_class_source"] == "auto"


def test_long_gap_without_a_reload_region_stays_movement(cfg: CoachAutoClassifyConfig) -> None:
    shots = [_shot(1, 1000), _shot(2, 3800)]
    classify_intervals_in_dicts(shots, cfg, events=[_reload(4.0, 5.0)])  # elsewhere
    assert shots[1]["interval_class"] == "movement"


def test_split_inside_a_reload_region_stays_split(cfg: CoachAutoClassifyConfig) -> None:
    # Review focus 1: a region spanning a shot must not relabel its splits.
    shots = [_shot(1, 1000), _shot(2, 1300), _shot(3, 1600)]
    classify_intervals_in_dicts(shots, cfg, events=[_reload(0.9, 1.7)])
    assert [s["interval_class"] for s in shots] == ["first_shot", "split", "split"]


def test_transition_inside_a_reload_region_stays_transition(cfg: CoachAutoClassifyConfig) -> None:
    shots = [_shot(1, 1000), _shot(2, 2500)]  # 1.5 s -> transition
    classify_intervals_in_dicts(shots, cfg, events=[_reload(1.2, 2.3)])
    assert shots[1]["interval_class"] == "transition"


def test_manual_class_wins_over_the_region_hint(cfg: CoachAutoClassifyConfig) -> None:
    shots = [_shot(1, 1000), _shot(2, 3800, interval_class="activation", interval_class_source="manual")]
    classify_intervals_in_dicts(shots, cfg, events=[_reload(1.9, 3.2)])
    assert shots[1]["interval_class"] == "activation"


def test_models_path_takes_the_same_hint(cfg: CoachAutoClassifyConfig) -> None:
    shots = [_model_shot(1, 1.0), _model_shot(2, 3.8)]
    out = classify_intervals_in_models(shots, cfg, events=[_reload(1.9, 3.2)])
    assert out[1].interval_class == "reload"
    assert out[1].interval_class_source == "auto"


def test_heal_passes_events_through(cfg: CoachAutoClassifyConfig) -> None:
    shots = [_shot(1, 1000), _shot(2, 3800)]
    assert heal_unclassified(shots, cfg, events=[_reload(1.9, 3.2)]) is True
    assert shots[1]["interval_class"] == "reload"


def test_gap_overlaps_reload_counts_confirmed_regions_only() -> None:
    from splitsmith.coach import gap_overlaps_reload

    auto = StageEvent(id="evt-1", kind="reload", start=1.5, end=3.5, source="auto")
    manual = StageEvent(id="evt-2", kind="reload", start=1.5, end=3.5, source="manual")
    movement = StageEvent(id="evt-3", kind="movement", start=1.5, end=3.5, source="manual")
    assert gap_overlaps_reload(1.0, 4.0, [auto]) is False
    assert gap_overlaps_reload(1.0, 4.0, [movement]) is False
    assert gap_overlaps_reload(1.0, 4.0, [manual]) is True
    assert gap_overlaps_reload(1.0, 4.0, [auto, manual]) is True
    assert gap_overlaps_reload(3.5, 4.0, [manual]) is False  # touching is not overlapping


# ---------------------------------------------------------------------------
# Make-ups: a mark beside the class
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class _Interval:
    split: float
    interval_class: str | None
    makeup: bool = False


def test_a_makeup_is_no_split_statistic_classified_or_not() -> None:
    classified = [_Interval(1.2, "first_shot"), _Interval(0.2, "split"), _Interval(0.6, "split", makeup=True)]
    assert statistic_splits(classified) == [0.2]
    unclassified = [_Interval(1.2, None), _Interval(0.2, None), _Interval(0.6, None, makeup=True)]
    assert statistic_splits(unclassified) == [0.2]


def test_reclassifying_keeps_the_makeup_mark() -> None:
    shots = [{"ms_after_beep": 1000}, {"ms_after_beep": 1600, "makeup": True}]
    classify_intervals_in_dicts(shots, CoachAutoClassifyConfig())
    assert shots[1]["interval_class"] == "split"
    assert shots[1]["makeup"] is True


# Three pairs, and a shot standing alone 0.5 s after the second pair.
_PAIRS = [1.5, 1.7, 2.6, 2.8, 3.3, 4.2, 4.4]


def test_likely_makeups_finds_the_shot_that_stands_alone() -> None:
    assert likely_makeups(_PAIRS, expected_rounds=6, config=CoachAutoClassifyConfig()) == {4}


@pytest.mark.parametrize(("expected", "marked"), [(None, 0), (0, 0), (7, 0), (8, 0), (6, 1)])
def test_likely_makeups_says_nothing_without_a_surplus(expected: int | None, marked: int) -> None:
    config = CoachAutoClassifyConfig()
    assert likely_makeups(_PAIRS, expected_rounds=expected, marked=marked, config=config) == set()


def test_likely_makeups_never_exceeds_the_surplus_and_takes_the_closest() -> None:
    times = [1.5, 1.7, 2.6, 2.8, 3.5, 4.4, 4.6, 5.1, 6.0, 6.2]
    assert likely_makeups(times, expected_rounds=9, config=CoachAutoClassifyConfig()) == {7}
