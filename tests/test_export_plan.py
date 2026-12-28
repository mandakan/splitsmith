"""The export plan: where everything sits in a match video before it is
rendered, held against what a render of the same body writes."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from splitsmith import mp4_render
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
