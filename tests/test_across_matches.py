"""Where one shooter's time goes across their checked matches."""

from __future__ import annotations

import asyncio
import json
from datetime import UTC, date, datetime
from pathlib import Path
from types import SimpleNamespace

import pytest

from splitsmith.across_matches import CheckedMatch, CheckedStage, shooter_time
from splitsmith.config import AcrossMatchesConfig, CoachAutoClassifyConfig
from splitsmith.match_project import MatchProject
from splitsmith.ui import checked_matches, shooter_roster

from .ui._helpers import _seed_match_export_project

COACH = CoachAutoClassifyConfig()
CONFIG = AcrossMatchesConfig()


def _doc(draw: float, *gaps: float, **marks: dict) -> dict:
    """A stage: the draw, then each gap. ``marks`` sets fields by shot (``s3``)."""
    at, shots = 0.0, []
    for number, gap in enumerate((draw, *gaps), start=1):
        at += gap
        shots.append({"shot_number": number, "ms_after_beep": at * 1000, **marks.get(f"s{number}", {})})
    return {"shots": shots}


def _match(name: str, day: int | None, *stages: CheckedStage, updated: int = 1) -> CheckedMatch:
    return CheckedMatch(
        match_id=name,
        match_name=name,
        match_date=date(2026, 6, day) if day else None,
        updated_at=datetime(2026, 7, updated, tzinfo=UTC),
        slug="me",
        shooter_name="Me",
        stages=list(stages),
    )


def _stage(doc: dict, number: int = 1, standard: bool = True) -> CheckedStage:
    return CheckedStage(stage_number=number, stage_name=f"S{number}", standard_start=standard, doc=doc)


def _time(*matches: CheckedMatch):
    return shooter_time(matches, coach=COACH, config=CONFIG)


def _split(result):
    return next(c for c in result.classes if c.interval_class == "split")


def test_seconds_lost_are_what_slower_intervals_took_beyond_the_best_quarter() -> None:
    result = _time(_match("a", 1, _stage(_doc(1.5, *[0.20] * 6, 0.30, 0.25))))
    split = _split(result)
    assert (split.count, split.good_s) == (8, pytest.approx(0.20))
    assert split.lost_s == pytest.approx(0.15)
    assert split.lost_per_stage_s == pytest.approx(0.15)
    assert [round(s.seconds, 2) for s in split.slowest[:2]] == [0.30, 0.25]
    assert split.slowest[0].shot_number == 8
    assert split.slowest[0].at_s == pytest.approx(1.5 + 6 * 0.20 + 0.30)


def test_types_are_ordered_by_seconds_lost_and_too_few_intervals_give_none() -> None:
    gaps = [0.20, 0.20, 0.20, 0.25] * 2 + [1.2, 1.2, 1.2, 1.6] * 2 + [3.0] * 3
    result = _time(_match("a", 1, _stage(_doc(1.5, *gaps))))
    assert [c.interval_class for c in result.classes] == [
        "transition",
        "split",
    ], "three movements are too few"
    assert result.classes[0].lost_s > result.classes[1].lost_s


def test_a_make_up_is_left_out_and_the_next_gap_still_starts_at_it() -> None:
    doc = _doc(1.5, *[0.20] * 8, 0.40, 0.21, s10={"makeup": True})
    split = _split(_time(_match("a", 1, _stage(doc))))
    assert split.count == 9
    assert split.slowest[0].seconds == pytest.approx(0.21)


def test_a_table_start_is_not_a_draw() -> None:
    stages = [_stage(_doc(1.5), n) for n in range(1, 9)]
    both = _time(_match("a", 1, *stages, _stage(_doc(6.0), 9, standard=False)))
    draw = both.classes[0]
    assert (draw.interval_class, draw.count, draw.lost_s) == ("first_shot", 8, pytest.approx(0))
    assert both.stage_count == 9


def test_matches_are_in_date_order_with_a_floor_under_each_median() -> None:
    result = _time(
        _match("late", 20, _stage(_doc(1.5, 0.2, 0.2, 0.3))),
        _match("undated", None, _stage(_doc(1.4, 0.2)), updated=1),
        _match("early", 2, _stage(_doc(1.6, 0.25, 0.25, 0.25))),
        _match("unchecked", 1),
    )
    assert [m.match_name for m in result.matches] == ["early", "late", "undated"]
    assert [m.split_s for m in result.matches] == [pytest.approx(0.25), pytest.approx(0.2), None]
    assert result.matches[0].draw_s is None, "one draw is not a median"


def test_the_stored_doc_is_not_changed() -> None:
    doc = _doc(1.5, 0.2, 0.2)
    before = json.dumps(doc)
    _time(_match("a", 1, _stage(doc)))
    assert json.dumps(doc) == before


def _seed(tmp_path: Path, saved: set[int]) -> tuple:
    client, root = _seed_match_export_project(tmp_path, stage_count=2)
    shooter_root = root / "shooters" / "me"
    project = MatchProject.load(shooter_root)
    project.selected_shooter_id = 7
    project.competitor_name = "Anna"
    project.save(shooter_root)
    for n in (1, 2):
        path = shooter_root / "audit" / f"stage{n}.json"
        doc = json.loads(path.read_text(encoding="utf-8")) | _doc(1.5, *[0.2] * 8)
        if n in saved:
            doc["audit_events"] = [{"kind": "save"}]
        path.write_text(json.dumps(doc), encoding="utf-8")
    return client, root, shooter_root


def test_the_route_reads_checked_stages_only(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    client, root, _ = _seed(tmp_path, saved={1})
    monkeypatch.setattr(shooter_roster, "local_roots", lambda: [root])
    body = client.get("/api/me/time", params={"shooter_id": 7}).json()
    assert (body["shooter_id"], body["name"], body["you"], body["stage_count"]) == (7, "Anna", False, 1)
    assert [m["stage_count"] for m in body["matches"]] == [1]
    other = client.get("/api/me/time", params={"shooter_id": 8}).json()
    assert (other["name"], other["matches"], other["classes"]) == (None, [], [])


def test_the_route_says_when_you_are_not_set(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    client, root, _ = _seed(tmp_path, saved={1})
    monkeypatch.setattr(shooter_roster, "local_roots", lambda: [root])
    client.delete("/api/me/scoreboard-identity")
    assert client.get("/api/me/time").json()["shooter_id"] is None


def test_a_copy_of_a_match_counts_once(tmp_path: Path) -> None:
    import shutil

    _, root, _ = _seed(tmp_path, saved={1, 2})
    copy = tmp_path / "copy"
    shutil.copytree(root, copy)
    assert len(checked_matches.local_matches([root, copy], 7)) == 1


def test_hosted_reads_every_match_in_one_query(tmp_path: Path) -> None:
    _, _, shooter_root = _seed(tmp_path, saved={1, 2})
    project = MatchProject.load(shooter_root)
    docs = SimpleNamespace(
        match=None,
        projects={"me": project.model_dump(mode="json")},
        audits={"me": project.audit_docs_from_disk(shooter_root)},
    )
    calls: list[list[str]] = []

    class _Matches:
        async def list(self):
            return [SimpleNamespace(match_id=m, name=m.upper()) for m in ("a", "b")]

    class _State:
        async def load_docs_for_matches(self, ids):
            calls.append(ids)
            return dict.fromkeys(ids, docs)

    found = asyncio.run(checked_matches.hosted_matches(_Matches(), _State(), 7))
    assert calls == [["a", "b"]]
    assert [(m.match_name, len(m.stages)) for m in found] == [("A", 2), ("B", 2)]
    assert asyncio.run(checked_matches.hosted_matches(None, None, 7)) == []
