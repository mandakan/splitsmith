"""The export plan: where everything sits in a match video before it is
rendered, held against what a render of the same body writes."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from splitsmith import mp4_render, music
from splitsmith.render_timeline import read_timeline
from tests.ui._helpers import _seed_match_export_project, _stub_match_export_probe, _wait_for_job

from .test_mp4_render import _FakeRasterizer, _writes_output

PLAN = "/api/shooters/me/export/plan"
PLAIN = {"output_format": "mp4", "include_overlay": False, "look_sounds": False}


@pytest.fixture
def project(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> tuple[Any, Path]:
    client, root = _seed_match_export_project(tmp_path, stage_numbers=[1, 2, 4])
    _stub_match_export_probe(monkeypatch)
    return client, root / "shooters" / "me" / "exports"


@pytest.mark.parametrize(
    "shape",
    [
        {},
        {"head_pad_seconds": 1.0, "tail_pad_seconds": 2.0},
        {
            "title_page": True,
            "title_kind": "slate",
            "summary_hold_seconds": 4.0,
            "match_summary": True,
            "closing_card": True,
        },
        {"closing_card": True, "closing_card_variant": "end-screen"},
        {"transition_kind": "fade", "transition_duration_seconds": 1.0, "title_kind": "slate"},
        # Longer than the pads: a cut, in both.
        {"transition_kind": "fade", "transition_duration_seconds": 1.0, "tail_pad_seconds": 0.2},
    ],
    ids=["stages", "pads", "every-card", "end-screen", "transitions", "transition-refused"],
)
def test_the_plan_is_what_the_render_writes(
    project: tuple[Any, Path], monkeypatch: pytest.MonkeyPatch, shape: dict[str, Any]
) -> None:
    client, exports = project
    body = {"stage_numbers": [1, 4, 2], **PLAIN, **shape}
    planned = client.post(PLAN, json=body)
    assert planned.status_code == 200, planned.text
    plan = planned.json()

    real = mp4_render.render_mp4
    monkeypatch.setattr("splitsmith.ui.exports_api.require_renderer", lambda: None)
    monkeypatch.setattr(
        mp4_render,
        "render_mp4",
        lambda comp, **kw: real(
            comp, **{**kw, "rasterizer": _FakeRasterizer(), "runner": _writes_output([])}
        ),
    )
    job = client.post("/api/shooters/me/export/match", json=body)
    assert job.status_code == 200, job.text
    assert _wait_for_job(client, job.json()["id"])["status"] == "succeeded"
    (sidecar,) = exports.glob("*-timeline.json")
    written = read_timeline(sidecar)

    def spans(rows: list[tuple[Any, ...]]) -> list[tuple[Any, ...]]:
        return [tuple(round(v, 6) if isinstance(v, float) else v for v in row) for row in rows]

    keys = ("kind", "stage_number", "start", "end", "beep", "action_end")
    assert spans([tuple(i[k] for k in keys) for i in plan["items"]]) == spans(
        [tuple(getattr(e, k) for k in keys) for e in written]
    )
    assert plan["seconds"] == pytest.approx(max(e.end for e in written))
    assert [i["stage_number"] for i in plan["items"] if i["kind"] == "stage"] == [1, 4, 2]


def test_a_stage_not_cut_yet_is_reckoned_from_its_time(project: tuple[Any, Path]) -> None:
    client, exports = project
    whole = client.post(PLAN, json={"stage_numbers": [1, 2], **PLAIN}).json()
    assert [i["estimated"] for i in whole["items"]] == [False, False]
    (exports / "stage2_stage-2_trimmed.mp4").unlink()
    plan = client.post(PLAN, json={"stage_numbers": [1, 2], **PLAIN}).json()
    first, second = plan["items"]
    assert (first["estimated"], second["estimated"]) == (False, True)
    # 5 s before the beep; the last shot 0.5 s after it, then the tail pad.
    assert second["beep"] - second["start"] == 5.0
    assert second["action_end"] - second["beep"] == 0.5
    assert second["end"] - second["action_end"] == 5.0


def test_a_stage_without_shots_or_time_still_has_a_place(project: tuple[Any, Path]) -> None:
    client, exports = project
    audit = exports.parent / "audit" / "stage2.json"
    audit.write_text(
        json.dumps({**json.loads(audit.read_text(encoding="utf-8")), "shots": []}), encoding="utf-8"
    )
    (exports / "stage2_stage-2_trimmed.mp4").unlink()
    (stage,) = client.post(PLAN, json={"stage_numbers": [2], **PLAIN}).json()["items"]
    assert stage["action_end"] is None and stage["end"] > stage["beep"]


def test_the_plan_refuses_what_it_cannot_place(project: tuple[Any, Path]) -> None:
    client, _exports = project
    assert client.post(PLAN, json={"stage_numbers": [1]}).status_code == 400
    assert client.post(PLAN, json={"stage_numbers": [], **PLAIN}).status_code == 400
    assert client.post(PLAN, json={"stage_numbers": [3], **PLAIN}).status_code == 400


def test_the_plan_places_the_song(
    project: tuple[Any, Path], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    client, _exports = project
    monkeypatch.setenv("SPLITSMITH_HOME", str(tmp_path / "home"))
    track = music.Track(id="song-0123456789ab", label="Song", seconds=300, lufs=-10)
    folder = music.tracks_dir()
    folder.mkdir(parents=True)
    (folder / f"{track.id}.flac").write_bytes(b"x")
    (folder / f"{track.id}.json").write_text(track.model_dump_json(), encoding="utf-8")

    def planned(anchor: dict[str, Any] | None) -> dict[str, Any]:
        bed = {"track": track.id, **({"anchor": anchor} if anchor else {})}
        r = client.post(PLAN, json={"stage_numbers": [1, 4], **PLAIN, "music": bed})
        assert r.status_code == 200, r.text
        return r.json()

    assert client.post(PLAN, json={"stage_numbers": [1], **PLAIN}).json()["music"] is None
    plan = planned({"song_at": 48, "to": "beep", "stage_number": 4})
    beep = plan["items"][1]["beep"]
    placed = plan["music"]
    assert placed["song_start"] + beep - placed["start"] == pytest.approx(48)
    assert placed["note"] is None
    assert placed["levels"][0] == [placed["start"], 0] and placed["levels"][-1] == [placed["end"], 0]
    # The song is down at the beep, up between the stages.
    assert min(g for t, g in placed["levels"] if 0 < t < plan["seconds"]) < 0.5
    gone = planned({"song_at": 48, "to": "beep", "stage_number": 2})
    assert "Stage 2 is not in the video" in gone["music"]["note"] and gone["music"]["song_start"] == 48
    missing = {"stage_numbers": [1], **PLAIN, "music": {"track": "gone-0123456789ab"}}
    assert client.post(PLAN, json=missing).status_code == 400
