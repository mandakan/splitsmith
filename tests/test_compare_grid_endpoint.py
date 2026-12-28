"""``POST /api/match/compare-export`` -- match-scoped compare-grid MP4 export.

Local-mode only (Task 5, phase 0). The endpoint validates up front (empty
selection, unknown audio shooter, no trims anywhere) so the SPA never
queues a render that would just produce a grid of black tiles, then
queues through the existing job registry -- a full-match 4K re-encode
runs for minutes, so the response is a ``Job`` snapshot the SPA polls.

No real ffmpeg here: ``project_loader.load_shooter_from_match`` is
exercised for real against seeded projects on disk (that's the part
worth testing without a stub), but ``fcpxml_gen.probe_video`` is
stubbed (no real trim files exist) and ``mp4_grid.render_grid_mp4`` is
stubbed for the "trims exist" fixtures so the worker thread never
shells out to ffmpeg.
"""

from __future__ import annotations

import json
import threading
import time
from pathlib import Path
from typing import Any

import pytest

from splitsmith.compare import mp4_grid as mp4_grid_mod
from splitsmith.compare import project_loader as pl_mod
from splitsmith.export_naming import stage_file_base
from splitsmith.fcpxml_gen import VideoMetadata
from splitsmith.match_model import Match, MatchStageDefinition, Shooter
from splitsmith.match_project import MatchProject, StageEntry, StageVideo
from splitsmith.ui import exports_api as exports_api_mod
from splitsmith.ui import match_api as match_api_mod
from splitsmith.ui import server as server_mod
from tests.ui._helpers import _match_create_app, _MatchClient


def _fake_probe(_path: Path) -> VideoMetadata:
    return VideoMetadata(
        width=1920,
        height=1080,
        duration_seconds=30.0,
        frame_rate_num=30,
        frame_rate_den=1,
    )


def _seed_shooter(match_root: Path, *, slug: str, name: str, stage_numbers: list[int]) -> None:
    """Register a shooter with a beeped primary on every stage in
    ``stage_numbers``. Mirrors ``tests/test_trims_to_compare_e2e.py``'s
    ``_seed_shooter`` -- no trim files are written here; callers that
    want them on disk call ``_write_trims`` separately.
    """
    match = Match.load(match_root)
    match.add_shooter(match_root, Shooter(slug=slug, name=name))
    shooter_root = Match.shooter_root(match_root, slug)
    project = MatchProject.init(shooter_root, name=match.name)
    for number in stage_numbers:
        stage_name = next(s.stage_name for s in match.stages if s.stage_number == number)
        project.stages.append(
            StageEntry(
                stage_number=number,
                stage_name=stage_name,
                time_seconds=10.0 + number,
                videos=[StageVideo(path=Path(f"raw/{slug}{number}.mov"), role="primary", beep_time=5.0)],
            )
        )
    project.save(shooter_root)


def _write_trims(match_root: Path, *, slug: str, stage_numbers: list[int]) -> None:
    """Drop a stub lossless trim where the loader expects one, for every
    stage in ``stage_numbers``. Mirrors ``test_compare_merged_match.py``'s
    ``_seed_legacy_project`` trim-stubbing.
    """
    shooter_root = Match.shooter_root(match_root, slug)
    project = MatchProject.load(shooter_root)
    exports = project.exports_path(shooter_root)
    exports.mkdir(parents=True, exist_ok=True)
    for number in stage_numbers:
        stage = next(s for s in project.stages if s.stage_number == number)
        (exports / f"{stage_file_base(number, stage.stage_name)}_trimmed.mp4").write_bytes(b"")


def _seed_match(tmp_path: Path, *, shooters: list[str], stage_numbers: list[int]) -> Path:
    match_root = tmp_path / "match"
    match = Match.init(match_root, name="Compare Match")
    match.stages = [MatchStageDefinition(stage_number=n, stage_name=f"Stage {n}") for n in stage_numbers]
    match.save(match_root)
    for slug in shooters:
        _seed_shooter(match_root, slug=slug, name=slug.capitalize(), stage_numbers=stage_numbers)
    return match_root


def _fake_render_grid_mp4(shooters: Any, *, audio_label: str, output_path: Path, **kwargs: Any) -> Any:
    """Stand-in for ``mp4_grid.render_grid_mp4``: writes a stub file and
    reports every stage that made it into ``shooters`` as succeeded, so
    the worker's result payload can be asserted without real ffmpeg.
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_bytes(b"stub")
    stage_numbers = sorted({n for s in shooters for n in s.stages_by_number})
    stages = tuple(
        mp4_grid_mod.StageOutcome(stage_number=n, stage_name=f"Stage {n}", ok=True) for n in stage_numbers
    )
    return mp4_grid_mod.GridRenderResult(output_path=output_path, stages=stages)


@pytest.fixture
def match_client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> _MatchClient:
    """A match with one shooter ('mathias') who has a beep on stage 1
    but no exported trim -- the "nothing to render" state.
    """
    monkeypatch.setattr(pl_mod.fcpxml_gen, "probe_video", _fake_probe)
    match_root = _seed_match(tmp_path, shooters=["mathias"], stage_numbers=[1])
    app = _match_create_app(project_root=match_root, project_name="Compare Match")
    return _MatchClient(app)


@pytest.fixture
def match_client_with_trims(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> _MatchClient:
    """Two shooters, two stages, both trimmed on every stage. ffmpeg is
    stubbed via ``mp4_grid.render_grid_mp4`` so the queued job finishes
    fast and deterministically without shelling out.
    """
    monkeypatch.setattr(pl_mod.fcpxml_gen, "probe_video", _fake_probe)
    monkeypatch.setattr(mp4_grid_mod, "render_grid_mp4", _fake_render_grid_mp4)
    match_root = _seed_match(tmp_path, shooters=["mathias", "anna"], stage_numbers=[1, 2])
    for slug in ("mathias", "anna"):
        _write_trims(match_root, slug=slug, stage_numbers=[1, 2])
    app = _match_create_app(project_root=match_root, project_name="Compare Match")
    return _MatchClient(app)


def _wait_for_job(client: _MatchClient, job_id: str, *, timeout: float = 5.0) -> dict:
    deadline = time.time() + timeout
    while time.time() < deadline:
        resp = client.get(f"/api/me/jobs/{job_id}")
        assert resp.status_code == 200
        body = resp.json()
        if body["status"] in ("succeeded", "failed", "cancelled"):
            return body
        time.sleep(0.02)
    raise AssertionError(f"job {job_id} did not finish within {timeout}s")


# --- validation --------------------------------------------------------------


def test_rejects_empty_stage_selection(match_client: _MatchClient) -> None:
    response = match_client.post(
        "/api/match/compare-export",
        json={"stage_numbers": [], "audio_from": "mathias"},
    )
    assert response.status_code == 400
    assert "stage_numbers" in response.json()["detail"]


def test_rejects_unknown_audio_shooter(match_client: _MatchClient) -> None:
    response = match_client.post(
        "/api/match/compare-export",
        json={"stage_numbers": [1], "audio_from": "nobody"},
    )
    assert response.status_code == 400
    assert "nobody" in response.json()["detail"]


def test_reports_missing_trims_rather_than_rendering_filler_for_everyone(
    match_client: _MatchClient,
) -> None:
    # No shooter has an exported trim in this fixture match.
    response = match_client.post(
        "/api/match/compare-export",
        json={"stage_numbers": [1], "audio_from": "mathias"},
    )
    assert response.status_code == 400
    detail = response.json()["detail"]
    assert "trim" in detail.lower()


def test_no_trims_refusal_names_shooters_stages_and_the_in_app_action(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Every selected stage lacks a trim: the 400 says who is missing which
    stage and where in the app to export them (the Export page's Quick
    trims preset) and offers the CLI on a local install; hosted, where
    the job cuts from the footage, it names what that needs (#1681)."""
    monkeypatch.setattr(pl_mod.fcpxml_gen, "probe_video", _fake_probe)
    match_root = _seed_match(tmp_path, shooters=["mathias", "anna"], stage_numbers=[1, 2, 3])
    client = _MatchClient(_match_create_app(project_root=match_root, project_name="Compare Match"))

    response = client.post(
        "/api/match/compare-export",
        json={"stage_numbers": [1, 2], "audio_from": "mathias"},
    )
    assert response.status_code == 400
    detail = response.json()["detail"]
    assert "Missing: Anna (stages 1, 2); Mathias (stages 1, 2)." in detail
    assert "Quick trims" in detail and "Export trims" in detail
    assert 'run "splitsmith match trims"' in detail

    monkeypatch.setattr(match_api_mod, "_hosted_mode_active", lambda: True)
    hosted = client.post("/api/match/compare-export", json={"stage_numbers": [1], "audio_from": "mathias"})
    assert hosted.status_code == 400
    hosted_detail = hosted.json()["detail"]
    assert "Missing: Anna (stage 1); Mathias (stage 1)." in hosted_detail
    # Hosted needs no export: the job cuts from the footage, so the
    # refusal names what that needs instead (#1681).
    assert "confirmed beep" in hosted_detail and "footage" in hosted_detail
    assert "Quick trims" not in hosted_detail
    assert "splitsmith match" not in hosted_detail


def test_no_trims_refusal_points_at_audit_when_no_stage_has_a_beep() -> None:
    """A selection where no shooter has a confirmed beep has no trim to
    export yet: the refusal sends the user to Audit, not to Export."""
    bundle = pl_mod.CompareShooterBundle(label="Anna", project_root=Path("x"))
    detail = match_api_mod.no_trims_refusal([bundle], [2], hosted=True)
    assert "confirmed beep on stage 2" in detail and "Audit" in detail


def _write_audit_trim(match_root: Path, *, slug: str, stage_number: int, beep_time: float = 5.0) -> Path:
    """The stage primary's audit trim and the sidecar the trim job writes,
    recording ``beep_time`` and the stage time ``_seed_shooter`` gave it."""
    shooter_root = Match.shooter_root(match_root, slug)
    project = MatchProject.load(shooter_root)
    stage = project.stage(stage_number)
    video = stage.primary()
    assert video is not None
    trim = project.trimmed_path(shooter_root) / f"stage{stage_number}_cam_{video.video_id}_trimmed.mp4"
    trim.parent.mkdir(parents=True, exist_ok=True)
    trim.write_bytes(b"audit trim")
    params = {
        "beep_time": beep_time,
        "stage_time_seconds": stage.time_seconds,
        "pre_buffer_seconds": project.trim_pre_buffer_seconds,
        "post_buffer_seconds": project.trim_post_buffer_seconds,
    }
    trim.with_name(f"{trim.stem}.params.json").write_text(json.dumps(params), encoding="utf-8")
    return trim


def test_a_stage_with_only_a_current_audit_trim_renders_from_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Nobody exported trims, but the stage was trimmed in Audit for the
    current beep: the grid renders from the audit trim instead of
    refusing (#1681), and the tile says where it came from."""
    rendered: list[Any] = []

    def _spy(shooters: Any, **kwargs: Any) -> Any:
        rendered.append(shooters)
        return _fake_render_grid_mp4(shooters, **kwargs)

    monkeypatch.setattr(pl_mod.fcpxml_gen, "probe_video", _fake_probe)
    monkeypatch.setattr(mp4_grid_mod, "render_grid_mp4", _spy)
    match_root = _seed_match(tmp_path, shooters=["mathias", "anna"], stage_numbers=[1])
    _write_trims(match_root, slug="anna", stage_numbers=[1])
    audit = _write_audit_trim(match_root, slug="mathias", stage_number=1)
    client = _MatchClient(_match_create_app(project_root=match_root, project_name="Compare Match"))

    response = client.post("/api/match/compare-export", json={"stage_numbers": [1], "audio_from": "mathias"})
    assert response.status_code == 200, response.text
    job = _wait_for_job(client, response.json()["id"])
    assert job["status"] == "succeeded", job
    (shooters,) = rendered
    by_label = {bundle.label: bundle for bundle in shooters}
    assert by_label["Mathias"].stages_by_number[1].trim_path == audit
    assert by_label["Mathias"].stages_by_number[1].trim_source == "audit"
    assert by_label["Anna"].stages_by_number[1].trim_source == "export"
    assert job["result"]["missing_trims"] == []


def test_a_stale_audit_trim_is_still_refused(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """The audit trim was cut for an earlier beep: it is not the stage the
    user confirmed, so the refusal still fires and says what would do."""
    monkeypatch.setattr(pl_mod.fcpxml_gen, "probe_video", _fake_probe)
    match_root = _seed_match(tmp_path, shooters=["mathias"], stage_numbers=[1])
    _write_audit_trim(match_root, slug="mathias", stage_number=1, beep_time=4.0)
    client = _MatchClient(_match_create_app(project_root=match_root, project_name="Compare Match"))

    response = client.post("/api/match/compare-export", json={"stage_numbers": [1], "audio_from": "mathias"})
    assert response.status_code == 400
    detail = response.json()["detail"]
    assert "Missing: Mathias (stage 1)." in detail
    assert "audit trim" in detail


def test_rejects_an_unresolvable_camera_selector(match_client: _MatchClient) -> None:
    """A ``cameras`` override that matches no mount or role anywhere in
    the shooter's project is a typo -- it must 400 with an actionable
    message, not bubble up as an unhandled 500.
    """
    response = match_client.post(
        "/api/match/compare-export",
        json={"stage_numbers": [1], "audio_from": "mathias", "cameras": {"mathias": "drone"}},
    )
    assert response.status_code == 400
    assert "drone" in response.json()["detail"]


def test_rejects_when_audio_source_has_no_trim_on_any_selected_stage(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """anna has a trim on stage 1; mathias -- the chosen audio source --
    only has one on stage 2. Selecting just stage 1 must 400: rendering
    would produce a grid with anna's picture and no audio at all, a
    many-minute render away from a doomed request the SPA should have
    caught at submit time.
    """
    monkeypatch.setattr(pl_mod.fcpxml_gen, "probe_video", _fake_probe)
    match_root = _seed_match(tmp_path, shooters=["mathias", "anna"], stage_numbers=[1, 2])
    _write_trims(match_root, slug="anna", stage_numbers=[1])
    _write_trims(match_root, slug="mathias", stage_numbers=[2])
    app = _match_create_app(project_root=match_root, project_name="Compare Match")
    client = _MatchClient(app)

    response = client.post(
        "/api/match/compare-export",
        json={"stage_numbers": [1], "audio_from": "mathias"},
    )
    assert response.status_code == 400
    detail = response.json()["detail"]
    assert "mathias" in detail.lower()
    assert "trim" in detail.lower()


def test_audio_source_missing_only_some_selected_stages_is_still_allowed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """mathias (the audio source) has a trim on stage 1 but not stage 2;
    anna has trims on both. Selecting both stages must still queue --
    stage 2 simply renders mathias as filler, which is normal. Only a
    *total* absence of trims on the selection is fatal for the audio
    source, not a partial one.
    """
    monkeypatch.setattr(pl_mod.fcpxml_gen, "probe_video", _fake_probe)
    monkeypatch.setattr(mp4_grid_mod, "render_grid_mp4", _fake_render_grid_mp4)
    match_root = _seed_match(tmp_path, shooters=["mathias", "anna"], stage_numbers=[1, 2])
    _write_trims(match_root, slug="mathias", stage_numbers=[1])
    _write_trims(match_root, slug="anna", stage_numbers=[1, 2])
    app = _match_create_app(project_root=match_root, project_name="Compare Match")
    client = _MatchClient(app)

    response = client.post(
        "/api/match/compare-export",
        json={"stage_numbers": [1, 2], "audio_from": "mathias"},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["kind"] == "compare-grid"
    assert body["status"] in ("pending", "running")


# --- queueing -----------------------------------------------------------------


def test_queues_a_job_when_trims_exist(match_client_with_trims: _MatchClient) -> None:
    response = match_client_with_trims.post(
        "/api/match/compare-export",
        json={"stage_numbers": [1], "audio_from": "mathias"},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["kind"] == "compare-grid"
    assert body["status"] in ("pending", "running")


def test_job_result_reports_output_path_and_stage_counts_on_success(
    match_client_with_trims: _MatchClient,
) -> None:
    """The result payload names the output file and the per-stage counts
    the SPA needs to render a "N of M stages" summary -- not just a bare
    success flag.
    """
    response = match_client_with_trims.post(
        "/api/match/compare-export",
        json={"stage_numbers": [1, 2], "audio_from": "mathias"},
    )
    assert response.status_code == 200
    job = _wait_for_job(match_client_with_trims, response.json()["id"])
    assert job["status"] == "succeeded", job
    result = job["result"]
    assert Path(result["output_path"]).exists()
    assert result["stages_total"] == 2
    assert result["stages_rendered"] == 2
    assert result["failed"] == []


def test_only_selected_stages_are_rendered(match_client_with_trims: _MatchClient) -> None:
    """Both fixture stages are trimmed, but the request selects only
    stage 1 -- the render must not pick up stage 2 just because a trim
    exists for it on disk.
    """
    response = match_client_with_trims.post(
        "/api/match/compare-export",
        json={"stage_numbers": [1], "audio_from": "mathias"},
    )
    assert response.status_code == 200
    job = _wait_for_job(match_client_with_trims, response.json()["id"])
    assert job["status"] == "succeeded", job
    assert job["result"]["stages_total"] == 1


def test_a_selected_stage_nobody_can_render_is_reported_not_silently_dropped(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Both shooters have trims on stages 1 and 2 but not 3, and the
    request asks for all three. ``build_stage_plans`` derives its stage
    list from the shooters' trims, so stage 3 produces no plan at all --
    and the result used to count itself against the plans, reporting
    "2 of 2" for a three-stage request. The user asked for three, got
    two, and nothing said so.
    """
    monkeypatch.setattr(pl_mod.fcpxml_gen, "probe_video", _fake_probe)
    monkeypatch.setattr(mp4_grid_mod, "render_grid_mp4", _fake_render_grid_mp4)
    match_root = _seed_match(tmp_path, shooters=["mathias", "anna"], stage_numbers=[1, 2, 3])
    for slug in ("mathias", "anna"):
        _write_trims(match_root, slug=slug, stage_numbers=[1, 2])
    app = _match_create_app(project_root=match_root, project_name="Compare Match")
    client = _MatchClient(app)

    response = client.post(
        "/api/match/compare-export",
        json={"stage_numbers": [1, 2, 3], "audio_from": "mathias"},
    )
    assert response.status_code == 200
    job = _wait_for_job(client, response.json()["id"])
    assert job["status"] == "succeeded", job
    result = job["result"]

    # Counted against what was asked for, not against what got planned.
    assert result["stages_total"] == 3
    assert result["stages_rendered"] == 2
    assert result["skipped_stages"] == [3]
    # And the shooter/stage pairs that caused it are named, with the path
    # the loader looked for -- the same data ``compare export`` prints.
    missing = result["missing_trims"]
    assert {(m["shooter"], m["stage_number"]) for m in missing} == {("Mathias", 3), ("Anna", 3)}
    assert all(m["expected_path"].endswith(".mp4") for m in missing)


def test_missing_trims_are_reported_for_stages_that_still_render(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """anna has no trim on stage 2, so stage 2 renders with her cell
    black. That is legitimate output, but the user has to be told which
    cell went black and why -- otherwise a mis-selected camera looks
    exactly like a shooter who skipped the stage (#618).
    """
    monkeypatch.setattr(pl_mod.fcpxml_gen, "probe_video", _fake_probe)
    monkeypatch.setattr(mp4_grid_mod, "render_grid_mp4", _fake_render_grid_mp4)
    match_root = _seed_match(tmp_path, shooters=["mathias", "anna"], stage_numbers=[1, 2])
    _write_trims(match_root, slug="mathias", stage_numbers=[1, 2])
    _write_trims(match_root, slug="anna", stage_numbers=[1])
    app = _match_create_app(project_root=match_root, project_name="Compare Match")
    client = _MatchClient(app)

    response = client.post(
        "/api/match/compare-export",
        json={"stage_numbers": [1, 2], "audio_from": "mathias"},
    )
    assert response.status_code == 200
    job = _wait_for_job(client, response.json()["id"])
    assert job["status"] == "succeeded", job
    result = job["result"]

    assert result["stages_total"] == 2
    assert result["stages_rendered"] == 2
    assert result["skipped_stages"] == []
    assert [(m["shooter"], m["stage_number"]) for m in result["missing_trims"]] == [("Anna", 2)]


def test_missing_trims_outside_the_selection_are_not_reported(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """``missing_trims`` on the bundle covers the whole project, not the
    selection. Reporting stage 2's gap when the user only asked for
    stage 1 is noise about footage this render never touched.
    """
    monkeypatch.setattr(pl_mod.fcpxml_gen, "probe_video", _fake_probe)
    monkeypatch.setattr(mp4_grid_mod, "render_grid_mp4", _fake_render_grid_mp4)
    match_root = _seed_match(tmp_path, shooters=["mathias", "anna"], stage_numbers=[1, 2])
    _write_trims(match_root, slug="mathias", stage_numbers=[1])
    _write_trims(match_root, slug="anna", stage_numbers=[1])
    app = _match_create_app(project_root=match_root, project_name="Compare Match")
    client = _MatchClient(app)

    response = client.post(
        "/api/match/compare-export",
        json={"stage_numbers": [1], "audio_from": "mathias"},
    )
    assert response.status_code == 200
    job = _wait_for_job(client, response.json()["id"])
    assert job["status"] == "succeeded", job
    assert job["result"]["missing_trims"] == []
    assert job["result"]["stages_total"] == 1


def test_partial_stage_failure_is_a_reported_success_not_a_job_failure(
    match_client_with_trims: _MatchClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    """``render_grid_mp4`` isolates per-stage ffmpeg failures rather than
    failing the whole run; the job must carry that partial result
    through rather than collapsing it into a bare job failure.
    """

    def _one_stage_fails(shooters: Any, *, audio_label: str, output_path: Path, **kwargs: Any) -> Any:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_bytes(b"stub")
        return mp4_grid_mod.GridRenderResult(
            output_path=output_path,
            stages=(
                mp4_grid_mod.StageOutcome(stage_number=1, stage_name="Stage 1", ok=True),
                mp4_grid_mod.StageOutcome(
                    stage_number=2, stage_name="Stage 2", ok=False, error="ffmpeg exit 1"
                ),
            ),
        )

    monkeypatch.setattr(mp4_grid_mod, "render_grid_mp4", _one_stage_fails)

    response = match_client_with_trims.post(
        "/api/match/compare-export",
        json={"stage_numbers": [1, 2], "audio_from": "mathias"},
    )
    assert response.status_code == 200
    job = _wait_for_job(match_client_with_trims, response.json()["id"])
    assert job["status"] == "succeeded", job
    result = job["result"]
    assert result["stages_total"] == 2
    assert result["stages_rendered"] == 1
    assert result["failed"] == [{"stage_number": 2, "stage_name": "Stage 2", "error": "ffmpeg exit 1"}]
    # The failed stage's part says so; the grid still finishes (spec 2026-10-25).
    full = match_client_with_trims.get(f"/api/me/jobs/{job['id']}").json()
    assert {p["key"]: p["status"] for p in full["parts"]} == {
        "plan": "done",
        "stage-1": "done",
        "stage-2": "failed",
        "stitch": "done",
    }


# --- what actually reaches the renderer ---------------------------------------
#
# ``render_grid_mp4`` is stubbed in every test above, so nothing here saw
# its keyword arguments. Both of these mutations survived the whole file
# green: dropping ``canvas=`` (the page's "1080p -- faster" option then
# silently renders 4K), and passing the slug instead of the display label
# (which ``build_stage_plans`` would reject at render time, minutes in).


def _capturing_render(captured: dict[str, Any]):
    def _render(shooters: Any, **kwargs: Any) -> Any:
        captured["shooters"] = shooters
        captured.update(kwargs)
        output_path = kwargs["output_path"]
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_bytes(b"stub")
        stage_numbers = sorted({n for s in shooters for n in s.stages_by_number})
        return mp4_grid_mod.GridRenderResult(
            output_path=output_path,
            stages=tuple(
                mp4_grid_mod.StageOutcome(stage_number=n, stage_name=f"Stage {n}", ok=True)
                for n in stage_numbers
            ),
        )

    return _render


def test_the_requested_canvas_reaches_the_renderer(
    match_client_with_trims: _MatchClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    captured: dict[str, Any] = {}
    monkeypatch.setattr(mp4_grid_mod, "render_grid_mp4", _capturing_render(captured))

    response = match_client_with_trims.post(
        "/api/match/compare-export",
        json={
            "stage_numbers": [1],
            "audio_from": "mathias",
            "canvas_width": 1920,
            "canvas_height": 1080,
        },
    )
    assert response.status_code == 200
    job = _wait_for_job(match_client_with_trims, response.json()["id"])
    assert job["status"] == "succeeded", job

    assert captured["canvas"] == mp4_grid_mod.GridCanvas(width=1920, height=1080)
    # The rate is never taken from the request -- it derives from the
    # footage inside the engine, so the canvas must arrive unpinned.
    assert not captured["canvas"].is_frame_rate_pinned


def test_the_default_canvas_is_4k(
    match_client_with_trims: _MatchClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    captured: dict[str, Any] = {}
    monkeypatch.setattr(mp4_grid_mod, "render_grid_mp4", _capturing_render(captured))

    response = match_client_with_trims.post(
        "/api/match/compare-export",
        json={"stage_numbers": [1], "audio_from": "mathias"},
    )
    assert response.status_code == 200
    _wait_for_job(match_client_with_trims, response.json()["id"])

    assert captured["canvas"].width == mp4_grid_mod.DEFAULT_CANVAS_WIDTH
    assert captured["canvas"].height == mp4_grid_mod.DEFAULT_CANVAS_HEIGHT


def test_the_renderer_gets_the_display_label_not_the_slug(
    match_client_with_trims: _MatchClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    # The request names a shooter by slug; the bundles are labelled by
    # display name. Handing the slug straight through means no tile
    # matches the audio label and the render dies -- but only after the
    # request has been accepted and the job has started.
    captured: dict[str, Any] = {}
    monkeypatch.setattr(mp4_grid_mod, "render_grid_mp4", _capturing_render(captured))

    response = match_client_with_trims.post(
        "/api/match/compare-export",
        json={"stage_numbers": [1], "audio_from": "mathias"},
    )
    assert response.status_code == 200
    _wait_for_job(match_client_with_trims, response.json()["id"])

    assert captured["audio_label"] == "Mathias"
    assert {s.label for s in captured["shooters"]} == {"Mathias", "Anna"}


def test_the_renderer_gets_a_scratch_dir_the_worker_owns(
    match_client_with_trims: _MatchClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Without an owned work_dir the engine keeps its per-stage segments
    # forever, by design -- gigabytes of 4K temps per match.
    captured: dict[str, Any] = {}
    monkeypatch.setattr(mp4_grid_mod, "render_grid_mp4", _capturing_render(captured))

    response = match_client_with_trims.post(
        "/api/match/compare-export",
        json={"stage_numbers": [1], "audio_from": "mathias"},
    )
    assert response.status_code == 200
    _wait_for_job(match_client_with_trims, response.json()["id"])

    work_dir = captured["work_dir"]
    assert work_dir.name.startswith(".compare-grid-work-")
    assert not work_dir.exists()  # removed once the render returned
    assert callable(captured["progress"])


# --- progress -----------------------------------------------------------------


class _RecordingHandle:
    """Just enough :class:`JobHandle` for the progress runner."""

    def __init__(self) -> None:
        self.updates: list[tuple[float | None, str | None]] = []

    def update(self, *, progress: float | None = None, message: str | None = None) -> None:
        self.updates.append((progress, message))

    def has_part(self, key: str) -> bool:
        return False


def _plan(number: int) -> mp4_grid_mod.GridStagePlan:
    return mp4_grid_mod.GridStagePlan(
        stage_number=number,
        stage_name=f"Stage {number}",
        tiles=(),
        duration_seconds=10.0,
        audio_label="Mathias",
        rows=1,
        cols=1,
    )


def test_the_progress_hook_reports_each_stage_then_the_stitch() -> None:
    """A stage reused from the segment cache never reaches ffmpeg, so
    counting runner calls (what this replaced) would have skipped it."""
    handle = _RecordingHandle()
    plans = tuple(_plan(n) for n in (1, 2, 3, 4))
    report = server_mod._compare_grid_progress(handle)
    for i, plan in enumerate(plans):
        status = "reused" if i == 1 else "encoding"
        report(mp4_grid_mod.GridRenderStep(index=i, total=4, plan=plan, status=status))
    report(mp4_grid_mod.GridRenderStep(index=4, total=4, plan=None, status="stitching"))

    assert [round(p or 0, 3) for p, _ in handle.updates] == [0.05, 0.275, 0.5, 0.725, 0.95]
    assert handle.updates[1][1] == "Reusing stage 2 (Stage 2) -- 2 of 4..."
    assert handle.updates[2][1] == "Rendering stage 3 (Stage 3) -- 3 of 4..."
    assert handle.updates[-1][1] == "Stitching 4 stage(s)..."


def test_the_job_snapshot_advances_while_the_render_runs(
    match_client_with_trims: _MatchClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The defect this exists for: the worker used to call ``update``
    at 0.02, 0.05 and then 1.0, so a multi-minute encode showed 5% from
    submit to finish and a working render was indistinguishable from a
    hung one.
    """
    reached = threading.Event()
    release = threading.Event()

    def _slow_render(shooters: Any, **kwargs: Any) -> Any:
        assert "segment_cache" in kwargs
        progress = kwargs["progress"]
        for i in range(2):  # two stages encoded
            progress(mp4_grid_mod.GridRenderStep(index=i, total=2, plan=_plan(i + 1), status="encoding"))
        reached.set()
        assert release.wait(10)
        output_path = kwargs["output_path"]
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_bytes(b"stub")
        return mp4_grid_mod.GridRenderResult(
            output_path=output_path,
            stages=(
                mp4_grid_mod.StageOutcome(stage_number=1, stage_name="Stage 1", ok=True),
                mp4_grid_mod.StageOutcome(stage_number=2, stage_name="Stage 2", ok=True),
            ),
        )

    monkeypatch.setattr(mp4_grid_mod, "render_grid_mp4", _slow_render)

    response = match_client_with_trims.post(
        "/api/match/compare-export",
        json={"stage_numbers": [1, 2], "audio_from": "mathias"},
    )
    assert response.status_code == 200
    job_id = response.json()["id"]
    assert reached.wait(10), "the render never reported progress"
    snapshot = match_client_with_trims.get(f"/api/me/jobs/{job_id}").json()
    release.set()

    assert snapshot["status"] == "running"
    assert snapshot["progress"] == pytest.approx(0.5)
    assert "2 of 2" in snapshot["message"]
    assert _wait_for_job(match_client_with_trims, job_id)["status"] == "succeeded"


# --- output name --------------------------------------------------------------


@pytest.mark.parametrize("name", ["../../escape", "sub/dir", "..", ".hidden", ""])
def test_an_output_name_that_is_not_a_plain_stem_is_rejected(
    match_client_with_trims: _MatchClient, name: str
) -> None:
    # exports / f"{name}.mp4" with "../../x" writes outside the match.
    response = match_client_with_trims.post(
        "/api/match/compare-export",
        json={"stage_numbers": [1], "audio_from": "mathias", "output_name": name},
    )
    assert response.status_code == 400
    assert "output_name" in response.json()["detail"]


def test_an_ordinary_output_name_still_lands_in_the_match_exports_dir(
    match_client_with_trims: _MatchClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    captured: dict[str, Any] = {}
    monkeypatch.setattr(mp4_grid_mod, "render_grid_mp4", _capturing_render(captured))

    response = match_client_with_trims.post(
        "/api/match/compare-export",
        json={"stage_numbers": [1], "audio_from": "mathias", "output_name": "bromma_grid-2026.v2"},
    )
    assert response.status_code == 200
    job = _wait_for_job(match_client_with_trims, response.json()["id"])
    assert job["status"] == "succeeded", job
    assert captured["output_path"].name == "bromma_grid-2026.v2.mp4"
    assert captured["output_path"].parent.name == "exports"


# --- generated cards (issue #973) --------------------------------------------


def test_card_fields_default_off_and_reach_the_renderer(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The endpoint forwards the card knobs to ``render_grid_mp4``: a
    ``MatchTitle`` from the match's name and date plus the free-text
    line, the stage-card style and durations. Omitted, every one is off
    and the render is the one it always was."""
    from datetime import date

    from splitsmith import match_model

    captured: list[dict[str, Any]] = []

    def fake_render(shooters: Any, *, audio_label: str, output_path: Path, **kwargs: Any) -> Any:
        captured.append(kwargs)
        return _fake_render_grid_mp4(shooters, audio_label=audio_label, output_path=output_path)

    monkeypatch.setattr(pl_mod.fcpxml_gen, "probe_video", _fake_probe)
    monkeypatch.setattr(mp4_grid_mod, "render_grid_mp4", fake_render)
    match_root = _seed_match(tmp_path, shooters=["mathias"], stage_numbers=[1, 2])
    _write_trims(match_root, slug="mathias", stage_numbers=[1, 2])
    match = match_model.Match.load(match_root)
    match.match_date = date(2026, 5, 1)
    match.save(match_root)
    client = _MatchClient(_match_create_app(project_root=match_root, project_name="Compare Match"))

    response = client.post("/api/match/compare-export", json={"stage_numbers": [1], "audio_from": "mathias"})
    assert response.status_code == 200
    assert _wait_for_job(client, response.json()["id"])["status"] == "succeeded"
    plain = captured[-1]
    assert plain["title_page"] is None and plain["closing"] is None
    assert plain["stage_titles"] == "none"

    response = client.post(
        "/api/match/compare-export",
        json={
            "stage_numbers": [1],
            "audio_from": "mathias",
            "title_page": True,
            "title_info": "Level II",
            "title_page_duration_seconds": 4.0,
            "closing_card": True,
            "stage_titles": "slate",
            "title_duration_seconds": 2.0,
            "card_variant": "rise",
            "transition_kind": "fade",
            "transition_duration_seconds": 1.0,
        },
    )
    assert response.status_code == 200
    assert _wait_for_job(client, response.json()["id"])["status"] == "succeeded"
    carded = captured[-1]
    assert carded["card_variant"] == "rise"
    # #1244: the grid draws transitions too, one per pair of selected stages:
    # none for one stage, one for two.
    assert carded["transitions"] == ()
    response = client.post(
        "/api/match/compare-export",
        json={
            "stage_numbers": [1, 2],
            "audio_from": "mathias",
            "transition_kind": "fade",
            "transition_duration_seconds": 1.0,
        },
    )
    assert response.status_code == 200
    assert _wait_for_job(client, response.json()["id"])["status"] == "succeeded"
    faded = captured[-1]
    assert [(t.from_stage_index, t.kind, t.duration_seconds) for t in faded["transitions"]] == [
        (0, "fade", 1.0)
    ]
    refused = client.post(
        "/api/match/compare-export",
        json={
            "stage_numbers": [1, 2],
            "audio_from": "mathias",
            "transition_kind": "fade",
            "transition_duration_seconds": 0,
        },
    )
    assert refused.status_code == 422
    # #1243: every shooter with a project gets a resolved identity, keyed by label.
    assert set(carded["identities"]) == {"Mathias"}
    assert carded["identities"]["Mathias"].accent is None, "no identity set, no accent (ruling)"
    assert carded["title_page"].variant == "rise" and carded["closing"].variant == "rise"
    assert carded["title_page"].text == match.name
    assert carded["title_page"].info == ("2026-05-01", "Level II")
    assert carded["title_page"].duration_seconds == 4.0
    assert carded["closing"].text == match.name
    assert carded["stage_titles"] == "slate"
    assert carded["title_duration_seconds"] == 2.0


def test_unknown_stage_title_kind_is_422(match_client_with_trims: _MatchClient) -> None:
    response = match_client_with_trims.post(
        "/api/match/compare-export",
        json={"stage_numbers": [1], "audio_from": "mathias", "stage_titles": "banner"},
    )
    assert response.status_code == 422


# --- overlay + summary hold (issue #705) ------------------------------------


def _overlay_capturing_render(captured: list[dict[str, Any]], *, degradations: tuple[Any, ...] = ()):
    def fake_render(shooters: Any, *, audio_label: str, output_path: Path, **kwargs: Any) -> Any:
        captured.append(kwargs)
        result = _fake_render_grid_mp4(shooters, audio_label=audio_label, output_path=output_path)
        if kwargs.get("on_notice") is not None:
            for degradation in degradations:
                kwargs["on_notice"](degradation.detail)
        return mp4_grid_mod.GridRenderResult(
            output_path=result.output_path, stages=result.stages, degradations=degradations
        )

    return fake_render


def test_overlay_and_hold_default_off_and_reach_the_renderer(
    match_client_with_trims: _MatchClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    captured: list[dict[str, Any]] = []
    monkeypatch.setattr(mp4_grid_mod, "render_grid_mp4", _overlay_capturing_render(captured))

    response = match_client_with_trims.post(
        "/api/match/compare-export", json={"stage_numbers": [1], "audio_from": "mathias"}
    )
    assert response.status_code == 200
    job = _wait_for_job(match_client_with_trims, response.json()["id"])
    assert job["status"] == "succeeded", job
    plain = captured[-1]
    assert plain["overlay"] is False
    assert plain["summary_hold_seconds"] == 0.0
    assert job["result"]["degradations"] == []

    response = match_client_with_trims.post(
        "/api/match/compare-export",
        json={
            "stage_numbers": [1],
            "audio_from": "mathias",
            "overlay": True,
            "overlay_theme": "clean",
            "summary_hold_seconds": 2.5,
        },
    )
    assert response.status_code == 200
    assert _wait_for_job(match_client_with_trims, response.json()["id"])["status"] == "succeeded"
    on = captured[-1]
    assert on["overlay"] is True
    assert on["overlay_theme"] == "clean"
    assert on["summary_hold_seconds"] == 2.5
    # The engine's notice channel is wired, so a degradation is said as
    # it is decided rather than only found in the result.
    assert callable(on["on_notice"])


def test_degradations_reach_the_job_result(
    match_client_with_trims: _MatchClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A browserless host keeps rendering; the viewer learns the summary
    was skipped from the result, not from a shorter video."""
    degraded = (
        mp4_grid_mod.OverlayDegradation(
            summary="stage summaries omitted: no usable Chromium",
            detail="Chromium could not be launched: boom. Run `playwright install`.",
        ),
    )
    captured: list[dict[str, Any]] = []
    monkeypatch.setattr(
        mp4_grid_mod, "render_grid_mp4", _overlay_capturing_render(captured, degradations=degraded)
    )
    response = match_client_with_trims.post(
        "/api/match/compare-export",
        json={"stage_numbers": [1], "audio_from": "mathias", "overlay": True, "summary_hold_seconds": 2},
    )
    assert response.status_code == 200
    job = _wait_for_job(match_client_with_trims, response.json()["id"])
    assert job["status"] == "succeeded", job
    assert job["result"]["degradations"] == [
        {
            "summary": "stage summaries omitted: no usable Chromium",
            "detail": "Chromium could not be launched: boom. Run `playwright install`.",
        }
    ]


def test_hold_without_overlay_is_refused_before_queueing(match_client_with_trims: _MatchClient) -> None:
    """The engine refuses this shape (a hold on a clean grid is a blurred
    still with nothing on it); the endpoint says so as a 400 with the
    flag to add, rather than a failed job."""
    response = match_client_with_trims.post(
        "/api/match/compare-export",
        json={"stage_numbers": [1], "audio_from": "mathias", "summary_hold_seconds": 3},
    )
    assert response.status_code == 400
    assert "overlay" in response.json()["detail"]


def test_negative_hold_and_unknown_theme_are_422(match_client_with_trims: _MatchClient) -> None:
    for body in (
        {"stage_numbers": [1], "audio_from": "mathias", "overlay": True, "summary_hold_seconds": -1},
        {"stage_numbers": [1], "audio_from": "mathias", "overlay": True, "overlay_theme": "neon"},
    ):
        response = match_client_with_trims.post("/api/match/compare-export", json=body)
        assert response.status_code == 422, body


# --- match-scoped download (issue #755) --------------------------------------


def test_match_export_download_serves_confines_and_404s(match_client_with_trims: _MatchClient) -> None:
    """Local mode: a rendered grid is served straight off ``<match>/exports``;
    a path outside it is a 400 and an unknown name a 404."""
    response = match_client_with_trims.post(
        "/api/match/compare-export",
        json={"stage_numbers": [1], "audio_from": "mathias", "output_name": "my-grid"},
    )
    assert response.status_code == 200
    job = _wait_for_job(match_client_with_trims, response.json()["id"])
    assert job["status"] == "succeeded", job
    assert job["result"]["output_name"] == "my-grid.mp4"

    download = match_client_with_trims.get("/api/match/exports/file/my-grid.mp4")
    assert download.status_code == 200
    assert download.content == b"stub"
    assert download.headers["content-type"].startswith("video/mp4")
    assert match_client_with_trims.get("/api/match/exports/file/../match.json").status_code in (400, 404)
    assert match_client_with_trims.get("/api/match/exports/file/nope.mp4").status_code == 404


# --- YouTube: the sidecar and the chained upload ------------------------------


def test_grid_writes_the_youtube_sidecar_and_queues_the_upload(
    match_client_with_trims: _MatchClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The grid gets one shooter's YouTube path: a sidecar with a chapter
    per stage beside the render, then the same ``youtube_upload`` job,
    pointed at the match-level file."""
    from splitsmith import youtube_sidecar

    def _render_with_chapters(shooters: Any, *, audio_label: str, output_path: Path, **kwargs: Any) -> Any:
        base = _fake_render_grid_mp4(shooters, audio_label=audio_label, output_path=output_path, **kwargs)
        return mp4_grid_mod.GridRenderResult(
            output_path=base.output_path,
            stages=base.stages,
            chapters=(
                youtube_sidecar.Chapter(start_seconds=0.0, title="Stage 1"),
                youtube_sidecar.Chapter(start_seconds=42.0, title="Stage 2"),
            ),
        )

    monkeypatch.setattr(mp4_grid_mod, "render_grid_mp4", _render_with_chapters)
    monkeypatch.setattr(
        youtube_sidecar, "write_thumbnail", lambda _video, _at, out, **_kw: out.write_bytes(b"jpg")
    )
    uploads: list[dict[str, Any]] = []
    state = match_client_with_trims.app.state.splitsmith_state
    state.jobs.bodies.register("youtube_upload", lambda handle, **kwargs: uploads.append(kwargs))

    response = match_client_with_trims.post(
        "/api/match/compare-export",
        json={
            "stage_numbers": [1, 2],
            "audio_from": "mathias",
            "output_name": "squad",
            "youtube_sidecar": True,
            "description_lead": "Every stage, side by side.",
            "youtube_upload": True,
            "youtube_privacy": "private",
        },
    )
    assert response.status_code == 200, response.text
    job = _wait_for_job(match_client_with_trims, response.json()["id"])
    assert job["status"] == "succeeded", job
    output = Path(job["result"]["output_path"])

    sidecar = youtube_sidecar.load_sidecar(youtube_sidecar.sidecar_path_for(output))
    assert sidecar.title == "Compare Match - squad grid"
    assert "0:00 Stage 1\n0:42 Stage 2" in sidecar.description
    assert sidecar.description.startswith("Every stage, side by side.")
    assert sidecar.thumbnail_path == "squad-thumbnail.jpg"
    assert output.with_name("squad-youtube.txt").exists()

    deadline = time.time() + 5
    while not uploads and time.time() < deadline:
        time.sleep(0.02)
    assert len(uploads) == 1
    upload = uploads[0]
    assert upload["slug"] is None and upload["match_scope"] is True
    assert upload["filename"] == "squad.mp4"
    assert upload["privacy"] == "private"
    assert Path(upload["match_root"]) / "exports" / "squad.mp4" == output


def test_grid_upload_without_a_sidecar_is_refused(match_client_with_trims: _MatchClient) -> None:
    response = match_client_with_trims.post(
        "/api/match/compare-export",
        json={"stage_numbers": [1], "audio_from": "mathias", "youtube_upload": True},
    )
    assert response.status_code == 422


def test_the_inset_look_reaches_the_renderer_and_the_selector_the_loader(
    match_client_with_trims: _MatchClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    captured: dict[str, Any] = {}
    monkeypatch.setattr(mp4_grid_mod, "render_grid_mp4", _capturing_render(captured))
    seen: dict[str, Any] = {}
    real_load = server_mod._load_compare_bundles

    def _load(*args: Any, **kwargs: Any) -> Any:
        seen.setdefault("inset", kwargs.get("inset"))
        return real_load(*args, **kwargs)

    monkeypatch.setattr(server_mod, "_load_compare_bundles", _load)
    response = match_client_with_trims.post(
        "/api/match/compare-export",
        json={
            "stage_numbers": [1],
            "audio_from": "mathias",
            "inset_camera": "head",
            "inset_corner": "top-left",
            "inset_size": "small",
        },
    )
    assert response.status_code == 200, response.text
    job = _wait_for_job(match_client_with_trims, response.json()["id"])
    assert job["status"] == "succeeded", job
    assert captured["inset"] == mp4_grid_mod.GridInset(corner="top-left", scale=0.22)
    assert seen["inset"] == "head"


def test_the_title_page_lists_each_shooters_division_unless_turned_off(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """On by default: one "Name · Division" line per tile under the date,
    from each shooter's stored division. ``title_division: false`` leaves
    the card as it was."""
    from splitsmith.match_project import MatchProject

    captured: list[dict[str, Any]] = []

    def fake_render(shooters: Any, *, audio_label: str, output_path: Path, **kwargs: Any) -> Any:
        captured.append(kwargs)
        return _fake_render_grid_mp4(shooters, audio_label=audio_label, output_path=output_path)

    monkeypatch.setattr(pl_mod.fcpxml_gen, "probe_video", _fake_probe)
    monkeypatch.setattr(mp4_grid_mod, "render_grid_mp4", fake_render)
    match_root = _seed_match(tmp_path, shooters=["mathias", "magnus"], stage_numbers=[1])
    for slug, division in (("mathias", "Production Optics"), ("magnus", "Classic Major")):
        _write_trims(match_root, slug=slug, stage_numbers=[1])
        shooter_root = match_root / "shooters" / slug
        project = MatchProject.load(shooter_root)
        project.competitor_division = division
        project.save(shooter_root)
    client = _MatchClient(_match_create_app(project_root=match_root, project_name="Compare Match"))

    body = {"stage_numbers": [1], "audio_from": "mathias", "title_page": True}
    for extra in ({}, {"title_division": False}):
        response = client.post("/api/match/compare-export", json={**body, **extra})
        assert response.status_code == 200
        assert _wait_for_job(client, response.json()["id"])["status"] == "succeeded"
    with_division, without = captured[-2], captured[-1]
    assert with_division["title_page"].info == ("Magnus · Classic Major", "Mathias · Production Optics")
    assert without["title_page"].info == ()


def test_per_slot_variants_reach_the_grid_cards(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Slice 6 (#1246): the title page and the closing card take their own
    variants; the slates take the stage card's, else the knob."""
    captured: list[dict[str, Any]] = []

    def fake_render(shooters, *, audio_label, output_path, **kwargs):  # type: ignore[no-untyped-def]
        captured.append(kwargs)
        return _fake_render_grid_mp4(shooters, audio_label=audio_label, output_path=output_path)

    monkeypatch.setattr(pl_mod.fcpxml_gen, "probe_video", _fake_probe)
    monkeypatch.setattr(mp4_grid_mod, "render_grid_mp4", fake_render)
    match_root = _seed_match(tmp_path, shooters=["mathias"], stage_numbers=[1, 2])
    _write_trims(match_root, slug="mathias", stage_numbers=[1, 2])
    client = _MatchClient(_match_create_app(project_root=match_root, project_name="Compare Match"))
    response = client.post(
        "/api/match/compare-export",
        json={
            "stage_numbers": [1, 2],
            "audio_from": "mathias",
            "title_page": True,
            "closing_card": True,
            "stage_titles": "slate",
            "card_variant": "rise",
            "title_page_variant": "default",
            "stage_card_variant": "default",
        },
    )
    assert response.status_code == 200, response.text
    assert _wait_for_job(client, response.json()["id"])["status"] == "succeeded"
    carded = captured[-1]
    assert carded["title_page"].variant == "default"
    assert carded["closing"].variant == "rise", "no closing_card_variant: the knob"
    assert carded["card_variant"] == "default", "the slates take the stage card's variant"
    refused = client.post(
        "/api/match/compare-export",
        json={"stage_numbers": [1], "audio_from": "mathias", "overlay_theme": "nope"},
    )
    assert refused.status_code == 422 and "splitsmith" in refused.text


def test_the_grid_closing_card_says_made_with_splitsmith_unless_off(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    captured: list[dict[str, Any]] = []

    def fake_render(shooters: Any, *, audio_label: str, output_path: Path, **kwargs: Any) -> Any:
        captured.append(kwargs)
        return _fake_render_grid_mp4(shooters, audio_label=audio_label, output_path=output_path)

    monkeypatch.setattr(pl_mod.fcpxml_gen, "probe_video", _fake_probe)
    monkeypatch.setattr(mp4_grid_mod, "render_grid_mp4", fake_render)
    match_root = _seed_match(tmp_path, shooters=["mathias"], stage_numbers=[1])
    _write_trims(match_root, slug="mathias", stage_numbers=[1])
    client = _MatchClient(_match_create_app(project_root=match_root, project_name="Compare Match"))
    body = {"stage_numbers": [1], "audio_from": "mathias", "closing_card": True}
    for extra in ({}, {"made_with": False}):
        response = client.post("/api/match/compare-export", json={**body, **extra})
        assert response.status_code == 200
        assert _wait_for_job(client, response.json()["id"])["status"] == "succeeded"
    assert [c["closing"].credit for c in captured[-2:]] == [True, False]


def test_a_local_grid_queues_no_stage_jobs(match_client_with_trims: _MatchClient, monkeypatch) -> None:
    """#1691's stage jobs are for a hosted worker's memory; a local render
    keeps rendering every stage in one process, with the local cache."""
    calls: list[dict] = []

    def recording(shooters, *, audio_label, output_path, **kwargs):  # type: ignore[no-untyped-def]
        calls.append(kwargs)
        return _fake_render_grid_mp4(shooters, audio_label=audio_label, output_path=output_path, **kwargs)

    monkeypatch.setattr(mp4_grid_mod, "render_grid_mp4", recording)
    resp = match_client_with_trims.post(
        "/api/match/compare-export", json={"stage_numbers": [1, 2], "audio_from": "mathias"}
    )
    assert resp.status_code == 200, resp.text
    assert _wait_for_job(match_client_with_trims, resp.json()["id"])["status"] == "succeeded"
    (call,) = calls
    assert call.get("only_stage") is None
    assert call["tile_access"] is None and call["tile_identities"] is None
    jobs = match_client_with_trims.get("/api/me/jobs").json()
    assert not [j for j in jobs if j["kind"] == "compare-grid-stage"]


def test_a_local_grid_publishes_a_part_per_stage(match_client_with_trims: _MatchClient) -> None:
    """Locally one process renders the grid: its parts are the plan, a
    part per stage, then the stitch (spec 2026-10-25)."""
    response = match_client_with_trims.post(
        "/api/match/compare-export",
        json={"stage_numbers": [1, 2], "audio_from": "mathias"},
    )
    job = _wait_for_job(match_client_with_trims, response.json()["id"])
    assert job["status"] == "succeeded", job
    full = match_client_with_trims.get(f"/api/me/jobs/{job['id']}").json()
    assert [(p["key"], p["kind"], p["status"]) for p in full["parts"]] == [
        ("plan", "load", "done"),
        ("stage-1", "grid_stage", "done"),
        ("stage-2", "grid_stage", "done"),
        ("stitch", "stitch", "done"),
    ]
    assert full["parts"][1]["profile"] == "2160-basic"
    assert full["parts"][1]["footage_s"] > 0


# --- music (spec 2026-12-28, A6) ----------------------------------------------

_SONG = {"track": "night-drive-0123456789ab"}


def _grid_with_music(client: _MatchClient, **extra: Any) -> Any:
    return client.post(
        "/api/match/compare-export",
        json={"stage_numbers": [1, 2], "audio_from": "mathias", "music": _SONG, **extra},
    )


def test_music_reaches_the_mix_with_every_track_named(
    match_client_with_trims: _MatchClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    mixed: list[tuple[Path, Any, dict[str, Any]]] = []
    monkeypatch.setattr(exports_api_mod, "load_track", lambda _id: None)
    monkeypatch.setattr(
        server_mod, "mix_music_in_place", lambda grid, bed, **kw: mixed.append((grid, bed, kw))
    )
    response = _grid_with_music(match_client_with_trims)
    assert response.status_code == 200, response.text
    job = _wait_for_job(match_client_with_trims, response.json()["id"])
    assert job["status"] == "succeeded", job
    ((grid, bed, kwargs),) = mixed
    assert str(grid) == job["result"]["output_path"] and bed.track == _SONG["track"]
    names = [a.removeprefix("handler_name=") for a in kwargs["track_args"] if a.startswith("handler_name=")]
    assert names[0] == "Mix" and len(names) == 3
    assert job["result"]["degradations"] == []


def test_a_grid_that_loses_its_music_is_kept_and_not_uploaded(
    match_client_with_trims: _MatchClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    from splitsmith import youtube_sidecar
    from splitsmith.audio_dress import DressError

    def fails(*_args: Any, **_kwargs: Any) -> None:
        raise DressError("ffmpeg failed: no such filter")

    monkeypatch.setattr(exports_api_mod, "load_track", lambda _id: None)
    monkeypatch.setattr(server_mod, "mix_music_in_place", fails)
    monkeypatch.setattr(
        youtube_sidecar, "write_thumbnail", lambda _video, _at, out, **_kw: out.write_bytes(b"jpg")
    )
    uploads: list[dict[str, Any]] = []
    state = match_client_with_trims.app.state.splitsmith_state
    state.jobs.bodies.register("youtube_upload", lambda handle, **kwargs: uploads.append(kwargs))
    response = _grid_with_music(match_client_with_trims, youtube_sidecar=True, youtube_upload=True)
    job = _wait_for_job(match_client_with_trims, response.json()["id"])
    assert job["status"] == "succeeded" and Path(job["result"]["output_path"]).exists()
    assert [d["summary"] for d in job["result"]["degradations"]] == [
        "Music left out: ffmpeg failed: no such filter",
        "Not uploaded to YouTube, because the music is missing.",
    ]
    jobs = match_client_with_trims.get("/api/me/jobs").json()
    assert uploads == [] and "youtube_upload" not in str(jobs)


def test_music_is_refused_for_a_track_that_is_gone_and_hosted(
    match_client_with_trims: _MatchClient, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setenv("SPLITSMITH_HOME", str(tmp_path / "home"))
    gone = _grid_with_music(match_client_with_trims)
    assert gone.status_code == 400 and "no longer here" in gone.json()["detail"]
    monkeypatch.setattr(exports_api_mod, "_hosted_mode_active", lambda: True)
    hosted = _grid_with_music(match_client_with_trims)
    assert hosted.status_code == 400 and "desktop app only" in hosted.json()["detail"]
