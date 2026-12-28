"""Your own music's routes, and how a match export asks for it."""

from __future__ import annotations

import io
import wave
from pathlib import Path
from typing import Any

import numpy as np
import pytest

from splitsmith import music
from splitsmith.audio_dress import DressError, DressResult


@pytest.fixture
def home(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.setenv("SPLITSMITH_HOME", str(tmp_path / "home"))
    return tmp_path


@pytest.fixture
def client(home: Path):
    from .ui._helpers import _match_create_app, _MatchClient

    return _MatchClient(_match_create_app(project_root=home / "match", project_name="Music"))


def _song() -> bytes:
    out = io.BytesIO()
    with wave.open(out, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(48000)
        w.writeframes((np.sin(np.arange(96000) / 20) * 8000).astype(np.int16).tobytes())
    return out.getvalue()


def _kept(home: Path) -> music.Track:
    """A track on disk, without ffmpeg."""
    track = music.Track(id="song-0123456789ab", label="Song", seconds=60, lufs=-10)
    folder = music.tracks_dir()
    folder.mkdir(parents=True)
    (folder / f"{track.id}.flac").write_bytes(b"0123456789")
    (folder / f"{track.id}.json").write_text(track.model_dump_json(), encoding="utf-8")
    return track


@pytest.mark.integration
def test_a_song_is_added_listed_played_and_deleted(client) -> None:
    r = client.post("/api/music", files={"file": ("Night Drive.wav", _song(), "audio/wav")})
    assert r.status_code == 201, r.text
    track = r.json()
    assert track["label"] == "Night Drive"
    assert client.get("/api/music").json() == {"tracks": [track]}
    url = f"/api/music/{track['id']}/audio"
    played = client.get(url, headers={"Range": "bytes=0-3"})
    assert played.status_code == 206 and played.content == b"fLaC"
    part = f"/api/music/{track['id']}/part"
    with wave.open(io.BytesIO(client.get(part, params={"start": 0.5, "seconds": 1}).content)) as heard:
        assert (heard.getframerate(), heard.getnframes()) == (48000, 48000)
    whole = client.get(part, params={"start": 0, "seconds": 60}).content
    # Two parts join where they are cut: 0.5 s in is the same samples.
    assert client.get(part, params={"start": 0.5, "seconds": 60}).content[44:] == whole[44 + 24000 * 4 :]
    assert client.get(part, params={"start": 9, "seconds": 1}).status_code == 416
    assert client.get(part, params={"start": "inf", "seconds": 1}).status_code == 422
    peaks = client.get(f"/api/music/{track['id']}/peaks", params={"bins": 64})
    assert peaks.status_code == 200, peaks.text
    assert len(peaks.json()["peaks"]) == 64 and peaks.json()["duration"] == pytest.approx(2, abs=0.05)
    assert client.get("/api/music").json() == {"tracks": [track]}, "the kept peaks are no track"
    assert client.delete(f"/api/music/{track['id']}").status_code == 204
    assert client.get("/api/music").json() == {"tracks": []}
    assert client.get(url).status_code == 404
    assert client.get(f"/api/music/{track['id']}/peaks").status_code == 404
    assert list(music.tracks_dir().iterdir()) == []


@pytest.mark.integration
def test_a_file_that_is_no_song_says_so(client, monkeypatch: pytest.MonkeyPatch) -> None:
    r = client.post("/api/music", files={"file": ("x.mp3", b"nope", "audio/mpeg")})
    assert r.status_code == 422 and r.json()["detail"] == "That file could not be read as music."
    monkeypatch.setattr(music, "MAX_BYTES", 10)
    assert client.post("/api/music", files={"file": ("x.wav", _song(), "audio/wav")}).status_code == 413


def test_music_is_desktop_only() -> None:
    from splitsmith.ui import route_scope
    from splitsmith.ui.music_api import router

    mine = {(m, r.path) for r in router.routes for m in r.methods}  # type: ignore[attr-defined]
    assert mine and mine <= route_scope.LOCAL_ONLY_ROUTES


def test_hosted_refuses_music_on_an_export(monkeypatch: pytest.MonkeyPatch) -> None:
    from fastapi import HTTPException

    from splitsmith.ui import exports_api

    monkeypatch.setattr(exports_api, "_hosted_mode_active", lambda: True)
    req = exports_api.MatchExportRequest(stage_numbers=[1], music={"track": "song-0123456789ab"})
    with pytest.raises(HTTPException) as exc:
        exports_api.check_match_export(object(), "me", req)
    assert exc.value.status_code == 400 and "desktop app" in exc.value.detail


def test_an_export_naming_a_track_that_is_gone_never_starts(home: Path) -> None:
    from .ui._helpers import _seed_match_export_project

    http, _root = _seed_match_export_project(home)
    body = {"stage_numbers": [1], "output_format": "mp4", "music": {"track": "song-0123456789ab"}}
    r = http.post("/api/shooters/me/export/match", json=body)
    assert r.status_code == 400 and "no longer here" in r.json()["detail"]


def _export(home: Path, monkeypatch: pytest.MonkeyPatch, mix: Any, **extra: Any) -> tuple[dict, list]:
    """A YouTube-bound match export with the render stubbed and ``mix`` for
    the music pass: the finished job, and the uploads queued after it."""
    from splitsmith import mp4_render
    from splitsmith.ui import match_exports

    from .ui._helpers import _seed_match_export_project, _stub_match_export_probe, _wait_for_job

    http, _root = _seed_match_export_project(home)
    _stub_match_export_probe(monkeypatch)

    def render(comp: Any, *, output_path: Path, **kwargs: Any) -> mp4_render.Mp4RenderResult:
        output_path.write_bytes(b"mp4")
        return mp4_render.Mp4RenderResult(
            output_path=output_path, duration_seconds=10.0, degradations=(), timeline=()
        )

    monkeypatch.setattr(match_exports.mp4_render, "render_mp4", render)
    monkeypatch.setattr(match_exports, "mix_music_in_place", mix)
    jobs = http.app.state.splitsmith_state.jobs
    queued: list = []
    submit = jobs.submit

    async def spy(*args: Any, **kwargs: Any) -> Any:
        if kwargs.get("kind") == "youtube_upload":
            queued.append(kwargs["args"])
            return None
        return await submit(*args, **kwargs)

    monkeypatch.setattr(jobs, "submit", spy)
    body = {"stage_numbers": [1], "include_overlay": False, "output_format": "mp4",
            "youtube_sidecar": True, "youtube_upload": True, **extra}  # fmt: skip
    r = http.post("/api/shooters/me/export/match", json=body)
    assert r.status_code == 200, r.text
    return _wait_for_job(http, r.json()["id"]), queued


def test_an_export_mixes_the_chosen_track_then_uploads(home: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    track = _kept(home)
    beds: list = []

    def mix(export: Path, bed: music.MusicBed, **kwargs: Any) -> DressResult:
        beds.append(bed)
        return DressResult(path=export)

    asked = {"track": track.id, "start_at": 12.5, "during_stages": "silent"}
    job, queued = _export(home, monkeypatch, mix, music=asked)
    assert job["status"] == "succeeded", job
    assert beds == [music.MusicBed(**asked)] and len(queued) == 1


@pytest.mark.parametrize("error", [DressError("ffmpeg failed: no room"), ZeroDivisionError("oops")])
def test_a_video_that_lost_its_music_is_kept_and_never_uploaded(
    home: Path, monkeypatch: pytest.MonkeyPatch, error: Exception
) -> None:
    track = _kept(home)

    def boom(*args: Any, **kwargs: Any) -> None:
        raise error

    job, queued = _export(home, monkeypatch, boom, music={"track": track.id})
    assert job["status"] == "succeeded", job
    said = job["result"]["anomalies"]
    assert any(a.startswith("Music left out: ") and str(error) in a for a in said)
    assert "Not uploaded to YouTube, because the music is missing." in said
    assert queued == []
