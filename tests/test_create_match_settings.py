"""The remembered parent folder for new matches (``GET /api/settings/create-match``)."""

from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

from splitsmith import user_config
from tests.hosted_helpers import login


def _client() -> TestClient:
    from splitsmith.ui.server import create_app

    return TestClient(create_app())


def _create(client: TestClient, folder: Path) -> None:
    body = {
        "name": "Club night",
        "project_folder": str(folder),
        "stages": [{"stage_number": 1, "stage_name": "One"}],
        "primary_shooter": {"name": "Kim Berg"},
    }
    resp = client.post("/api/match/create-manual", json=body)
    assert resp.status_code == 200, resp.text


def test_default_when_nothing_remembered() -> None:
    got = _client().get("/api/settings/create-match").json()
    assert got["remembered"] is False
    assert got["exists"] is True
    assert got["parent_dir"] == (Path.home() / "Splitsmith").as_posix()


def test_manual_create_remembers_parent(tmp_path: Path) -> None:
    client = _client()
    _create(client, tmp_path / "m" / "one")
    got = client.get("/api/settings/create-match").json()
    assert got == {"parent_dir": (tmp_path / "m").resolve().as_posix(), "exists": True, "remembered": True}


def test_missing_remembered_folder_reports_not_exists(tmp_path: Path) -> None:
    gone = tmp_path / "gone"
    prefs = user_config.load_global_prefs()
    prefs.last_match_parent_dir = gone.as_posix()
    user_config.save_global_prefs(prefs)
    got = _client().get("/api/settings/create-match").json()
    assert got == {"parent_dir": gone.as_posix(), "exists": False, "remembered": True}
    assert not gone.exists()


def test_hosted_route_is_404(hosted_env: str, hosted_app) -> None:  # noqa: ANN001
    client, sender = hosted_app
    login(client, sender, "owner@example.com")
    assert client.get("/api/settings/create-match").status_code == 404
