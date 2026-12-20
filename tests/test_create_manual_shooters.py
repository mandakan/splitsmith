"""``POST /api/match/create-manual`` with several shooters and imported results."""

from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

from splitsmith import match_model
from splitsmith.match_project import MatchProject

STAGES = [{"stage_number": n, "stage_name": f"S{n}", "expected_rounds": 12} for n in (1, 2, 3)]


def _client() -> TestClient:
    from splitsmith.ui.server import create_app

    return TestClient(create_app())


def _body(folder: Path, **kw: object) -> dict[str, object]:
    return {"name": "Winter Cup", "project_folder": str(folder), "stages": STAGES, **kw}


def _projects(root: Path) -> dict[str, MatchProject]:
    match = match_model.Match.load(root)
    out = {}
    for slug in match.shooters:
        project = MatchProject.load(match_model.Match.shooter_root(root, slug))
        out[project.competitor_name] = project
    return out


def _result(n: int, time: float | None, points: float, hf: float, pct: float) -> dict[str, object]:
    return {
        "stage_number": n,
        "time_seconds": time,
        "stage_points": points,
        "hit_factor": hf,
        "stage_pct": pct,
    }


def test_two_shooters_with_results(tmp_path: Path) -> None:
    root = tmp_path / "wc"
    shooters = [
        {
            "name": "Kim Berg",
            "division": "Open Minor",
            "power_factor": "minor",
            "results": [_result(1, 10.70, 56, 5.2336, 100.0), _result(3, 2.74, 28, 10.219, 100.0)],
        },
        {
            "name": "Alex Lind",
            "division": "Open Major",
            "power_factor": "major",
            "results": [_result(1, 14.42, 57, 3.9528, 75.53)],
        },
    ]
    resp = _client().post("/api/match/create-manual", json=_body(root, shooters=shooters))
    assert resp.status_code == 200, resp.text
    projects = _projects(root)
    kim, alex = projects["Kim Berg"], projects["Alex Lind"]
    assert (kim.competitor_division, kim.power_factor) == ("Open Minor", "minor")
    assert (alex.competitor_division, alex.power_factor) == ("Open Major", "major")
    one = kim.stage(1)
    assert (one.time_seconds, one.time_seconds_manual) == (10.70, True)
    assert one.scorecard is not None
    assert (one.scorecard.stage_points, one.scorecard.hit_factor, one.scorecard.stage_pct) == (
        56,
        5.2336,
        100.0,
    )
    assert sorted(one.scorecard.manual) == ["hit_factor", "stage_pct", "stage_points"]
    assert kim.stage(2).time_seconds == 0.0 and kim.stage(2).scorecard is None
    assert kim.stage(3).time_seconds == 2.74
    assert alex.stage(1).time_seconds == 14.42


def test_missing_time_leaves_stage_untimed(tmp_path: Path) -> None:
    root = tmp_path / "wc"
    shooters = [{"name": "Robin Ek", "results": [_result(2, None, 0, 0.0, 0.0)]}]
    assert _client().post("/api/match/create-manual", json=_body(root, shooters=shooters)).status_code == 200
    stage = _projects(root)["Robin Ek"].stage(2)
    assert (stage.time_seconds, stage.time_seconds_manual) == (0.0, False)


def test_primary_shooter_still_works(tmp_path: Path) -> None:
    root = tmp_path / "wc"
    body = _body(root, primary_shooter={"name": "Kim Berg", "division": "Production Optics"})
    assert _client().post("/api/match/create-manual", json=body).status_code == 200
    project = _projects(root)["Kim Berg"]
    assert project.competitor_division == "Production Optics"
    assert [s.stage_number for s in project.stages] == [1, 2, 3]


def test_no_shooter_is_400_and_creates_nothing(tmp_path: Path) -> None:
    root = tmp_path / "wc"
    resp = _client().post("/api/match/create-manual", json=_body(root, shooters=[{"name": "  "}]))
    assert resp.status_code == 400
    assert not root.exists()


def test_result_for_unknown_stage_is_400_and_creates_nothing(tmp_path: Path) -> None:
    root = tmp_path / "wc"
    shooters = [{"name": "Kim Berg", "results": [_result(9, 5.0, 10, 2.0, 50.0)]}]
    resp = _client().post("/api/match/create-manual", json=_body(root, shooters=shooters))
    assert resp.status_code == 400
    assert resp.json()["detail"] == "No stage 9 in this match."
    assert not root.exists()


def test_same_name_twice_gets_two_slugs(tmp_path: Path) -> None:
    root = tmp_path / "wc"
    shooters = [{"name": "Kim Berg", "division": "Open Minor"}, {"name": "Kim Berg", "division": "Optics"}]
    assert _client().post("/api/match/create-manual", json=_body(root, shooters=shooters)).status_code == 200
    match = match_model.Match.load(root)
    assert len(match.shooters) == 2
    assert len(set(match.shooters)) == 2
    assert [match.load_shooter(root, slug).name for slug in match.shooters] == ["Kim Berg", "Kim Berg"]
