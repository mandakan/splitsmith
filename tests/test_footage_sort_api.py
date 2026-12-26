"""API tests for the footage sort (``ui/footage_sort_api.py``, spec 2026-10-01).

A two-shooter match and a shared folder of real (synthetic) MP4s whose
``creation_time`` places them on each shooter's run. ffmpeg builds the
media, so these are integration tests.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import time
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import pytest

from splitsmith import match_model, raw_link
from splitsmith.match_project import MatchProject, StageEntry
from splitsmith.ui import footage_sort_api

pytestmark = pytest.mark.integration

T0 = datetime(2026, 9, 26, 11, 0, tzinfo=UTC)
# alice scores stage 1 100 s after T0, bob 400 s; stage 2 twenty minutes on.
SCORECARDS = {"alice": {1: 100, 2: 1300}, "bob": {1: 400, 2: 1600}}


@pytest.fixture(autouse=True)
def _no_auto_beep(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("SPLITSMITH_AUTO_BEEP_DISABLED", "1")


@pytest.fixture(scope="module")
def source_clip(tmp_path_factory: pytest.TempPathFactory) -> Path:
    from tests.synthetic_media import build_synthetic_video, ffmpeg_available

    if not ffmpeg_available():
        pytest.skip("ffmpeg/ffprobe not on PATH")
    return build_synthetic_video(tmp_path_factory.mktemp("media") / "source.mp4")


def _tagged(source: Path, dest: Path, recorded: datetime) -> Path:
    dest.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            shutil.which("ffmpeg") or "ffmpeg",
            "-hide_banner",
            "-loglevel",
            "error",
            "-nostdin",
            "-y",
            "-i",
            str(source),
            "-c",
            "copy",
            "-metadata",
            f"creation_time={recorded.strftime('%Y-%m-%dT%H:%M:%S.000000Z')}",
            str(dest),
        ],
        check=True,
    )
    return dest


def _match_app(tmp_path: Path, scorecards: dict[str, dict[int, int]] = SCORECARDS):  # type: ignore[no-untyped-def]
    from fastapi.testclient import TestClient

    from splitsmith.ui.server import create_app

    root = tmp_path / "match"
    match = match_model.Match.init(root, name="Sort Test")
    match.stages = [match_model.MatchStageDefinition(stage_number=n, stage_name=f"S{n}") for n in (1, 2)]
    match.save(root)
    for slug, by_stage in scorecards.items():
        match.add_shooter(root, match_model.Shooter(slug=slug, name=slug.title()))
        sroot = match_model.Match.shooter_root(root, slug)
        project = MatchProject.init(sroot, name="Sort Test")
        project.stages = [
            StageEntry(
                stage_number=n,
                stage_name=f"S{n}",
                time_seconds=20.0,
                scorecard_updated_at=T0 + timedelta(seconds=s),
            )
            for n, s in by_stage.items()
        ]
        project.save(sroot)
    app = create_app()
    client = TestClient(app)
    assert client.post("/api/me/recent-projects/bind", json={"path": str(root.resolve())}).status_code == 200
    (mid,) = app.state.splitsmith_state.matches.known_ids()
    return app, client, root, f"/api/matches/{mid}"


def _scan(client, base: str, folder: Path | None) -> dict:  # type: ignore[no-untyped-def]
    body = {"source_dir": str(folder)} if folder is not None else {"unassigned": True}
    resp = client.post(f"{base}/match/footage-sort/scan", json=body)
    assert resp.status_code == 200, resp.text
    scan_id = resp.json()["scan_id"]
    deadline = time.monotonic() + 30
    while time.monotonic() < deadline:
        view = client.get(f"{base}/match/footage-sort/{scan_id}").json()
        if view["status"] != "scanning":
            return view
        time.sleep(0.1)
    raise AssertionError("scan did not finish")


def _shared_folder(tmp_path: Path, source: Path) -> Path:
    """Carol's phone filmed alice then bob on stage 1, plus a photo."""
    shared = tmp_path / "shared"
    _tagged(source, shared / "from-carol" / "IMG_0001.MOV", T0)
    _tagged(source, shared / "from-carol" / "IMG_0002.MOV", T0 + timedelta(seconds=300))
    (shared / "from-carol" / "IMG_0003.HEIC").write_bytes(b"photo")
    return shared


def test_scan_proposes_each_clip_and_import_assigns_it(tmp_path: Path, source_clip: Path) -> None:
    _, client, root, base = _match_app(tmp_path)
    shared = _shared_folder(tmp_path, source_clip)

    view = _scan(client, base, shared)

    assert view["status"] == "ready"
    assert view["skipped_files"] == 1
    assert view["stages"] == [
        {"stage_number": 1, "stage_name": "S1"},
        {"stage_number": 2, "stage_name": "S2"},
    ]
    proposed = {
        c["filename"]: (c["proposal"]["shooter"], c["proposal"]["stage"], c["checked"]) for c in view["clips"]
    }
    assert proposed == {"IMG_0001.MOV": ("alice", 1, True), "IMG_0002.MOV": ("bob", 1, True)}
    assert all(c["thumbnail"] for c in view["clips"])
    thumb = client.get(f"{base}/match/footage-sort/{view['scan_id']}/thumbs/0.jpg")
    assert thumb.status_code == 200 and thumb.headers["content-type"] == "image/jpeg"

    played = client.get(
        f"{base}/match/footage-sort/{view['scan_id']}/clips/0/video", headers={"Range": "bytes=0-99"}
    )
    assert played.status_code == 206 and len(played.content) == 100

    imported = client.post(
        f"{base}/match/footage-sort/{view['scan_id']}/import", json={"link_mode": "symlink"}
    )

    assert imported.status_code == 200, imported.text
    assert {(i["shooter"], i["stage"], i["role"]) for i in imported.json()["imported"]} == {
        ("alice", 1, "primary"),
        ("bob", 1, "primary"),
    }
    for slug, name in (("alice", "IMG_0001.MOV"), ("bob", "IMG_0002.MOV")):
        project = MatchProject.load(match_model.Match.shooter_root(root, slug))
        assert [Path(v.path).name for v in project.stage(1).videos] == [name]
    assert Path(imported.json()["report"]).exists()


def test_user_decisions_change_what_is_imported(tmp_path: Path, source_clip: Path) -> None:
    _, client, root, base = _match_app(tmp_path)
    view = _scan(client, base, _shared_folder(tmp_path, source_clip))
    second = next(c["clip_id"] for c in view["clips"] if c["filename"] == "IMG_0002.MOV")

    decided = client.put(
        f"{base}/match/footage-sort/{view['scan_id']}/decisions",
        json={"overrides": [{"clip_id": second, "shooter": "alice", "stage": 2}], "checked": {}},
    ).json()

    clip = next(c for c in decided["clips"] if c["clip_id"] == second)
    assert (clip["proposal"]["shooter"], clip["proposal"]["stage"], clip["proposal"]["decided_by"]) == (
        "alice",
        2,
        "user",
    )
    resp = client.post(f"{base}/match/footage-sort/{view['scan_id']}/import", json={})
    assert {(i["shooter"], i["stage"]) for i in resp.json()["imported"]} == {("alice", 1), ("alice", 2)}
    bob = MatchProject.load(match_model.Match.shooter_root(root, "bob"))
    assert bob.stage(1).videos == []


def test_a_rescan_does_not_import_a_clip_twice(tmp_path: Path, source_clip: Path) -> None:
    _, client, _, base = _match_app(tmp_path)
    shared = _shared_folder(tmp_path, source_clip)
    first = _scan(client, base, shared)
    client.post(f"{base}/match/footage-sort/{first['scan_id']}/import", json={})

    again = _scan(client, base, shared)

    assert {c["imported_by"] for c in again["clips"]} == {"alice", "bob"}
    assert not any(c["checked"] for c in again["clips"])
    resp = client.post(f"{base}/match/footage-sort/{again['scan_id']}/import", json={})
    assert resp.json()["imported"] == []


def test_hosted_mode_has_no_footage_sort(
    tmp_path: Path, source_clip: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from splitsmith.ui import server

    _, client, _, base = _match_app(tmp_path)
    monkeypatch.setenv(server.SPLITSMITH_MODE_ENV, "hosted")

    resp = client.post(f"{base}/match/footage-sort/scan", json={"source_dir": str(tmp_path)})

    assert resp.status_code == 404


def test_an_anchor_prechecks_the_rest_of_its_camera(tmp_path: Path, source_clip: Path) -> None:
    """A head cam 10 minutes fast: needs an anchor; naming one clip places
    and pre-checks the other."""
    _, client, _, base = _match_app(tmp_path)
    shared = tmp_path / "shared"
    fast = timedelta(minutes=10)
    _tagged(source_clip, shared / "head" / "VID_20260926_110000_00_001.mp4", T0 + fast)
    _tagged(
        source_clip, shared / "head" / "VID_20260926_113000_00_002.mp4", T0 + timedelta(seconds=1200) + fast
    )
    view = _scan(client, base, shared)
    assert {c["proposal"]["confidence"] for c in view["clips"]} == {"needs_you"}
    first, second = sorted(c["clip_id"] for c in view["clips"])

    decided = client.put(
        f"{base}/match/footage-sort/{view['scan_id']}/decisions",
        json={"anchors": [{"clip_id": first, "shooter": "alice", "stage": 1}], "checked": {first: True}},
    ).json()

    rest = next(c for c in decided["clips"] if c["clip_id"] == second)
    assert (rest["proposal"]["shooter"], rest["proposal"]["stage"], rest["proposal"]["confidence"]) == (
        "alice",
        2,
        "medium",
    )
    assert rest["checked"] is True


def test_footage_added_to_the_wrong_shooter_is_sorted_and_moved(tmp_path: Path, source_clip: Path) -> None:
    """The real sequence (2026-10-02): alice processed her own head cam,
    then added a club mate's folder with the per-shooter Add footage while
    she was the active shooter, so everything landed in her unassigned list.
    Sorting the parent folder places each clip: hers onto her stage beside
    her head cam, bob's moved to bob. Her own assigned clip stays put."""
    _, client, root, base = _match_app(tmp_path)
    shared = _shared_folder(tmp_path, source_clip)
    _tagged(source_clip, shared / "head" / "VID_20260926_110010_00_001.mp4", T0 + timedelta(seconds=10))
    first = client.post(
        f"{base}/shooters/alice/videos/scan",
        json={"source_dir": str(shared / "head"), "auto_assign_primary": True},
    )
    assert first.json()["auto_assigned"] == {"1": "raw/VID_20260926_110010_00_001.mp4"}
    client.post(
        f"{base}/shooters/alice/videos/scan",
        json={"source_dir": str(shared / "from-carol"), "auto_assign_primary": False},
    )

    view = _scan(client, base, shared)

    by_name = {c["filename"]: c for c in view["clips"]}
    assert by_name["VID_20260926_110010_00_001.mp4"]["imported_by"] == "alice"
    assert not by_name["VID_20260926_110010_00_001.mp4"]["checked"]
    for name, shooter in (("IMG_0001.MOV", "alice"), ("IMG_0002.MOV", "bob")):
        clip = by_name[name]
        assert (clip["unassigned_in"], clip["proposal"]["shooter"], clip["checked"]) == (
            "alice",
            shooter,
            True,
        )

    resp = client.post(f"{base}/match/footage-sort/{view['scan_id']}/import", json={})

    assert resp.status_code == 200, resp.text
    assert resp.json()["not_imported"] == {"head/VID_20260926_110010_00_001.mp4": "not checked"}
    alice = MatchProject.load(match_model.Match.shooter_root(root, "alice"))
    bob = MatchProject.load(match_model.Match.shooter_root(root, "bob"))
    assert [(Path(v.path).name, v.role) for v in alice.stage(1).videos] == [
        ("VID_20260926_110010_00_001.mp4", "primary"),
        ("IMG_0001.MOV", "secondary"),
    ]
    assert [(Path(v.path).name, v.role) for v in bob.stage(1).videos] == [("IMG_0002.MOV", "primary")]
    assert alice.unassigned_videos == []
    bobs_entry = match_model.Match.shooter_root(root, "bob") / "raw" / "IMG_0002.MOV"
    assert raw_link.target(bobs_entry).resolve() == (shared / "from-carol" / "IMG_0002.MOV").resolve()  # type: ignore[union-attr]


def test_per_shooter_import_leaves_a_squad_mates_run_unassigned(tmp_path: Path, source_clip: Path) -> None:
    """Bob shoots right before alice. A clip of bob's run starts inside
    alice's scorecard window, so the per-shooter import as alice used to
    make it her primary (Albin's glasses on Mathias's stages, Höstfinalen
    2026). With both shooters' scorecards it stays unassigned; alice's own
    clip, on her next stage, is still placed."""
    _, client, root, base = _match_app(
        tmp_path, scorecards={"alice": {1: 600, 2: 2000}, "bob": {1: 300, 2: 1700}}
    )
    shared = tmp_path / "shared"
    _tagged(source_clip, shared / "from-carol" / "IMG_0001.MOV", T0 + timedelta(seconds=200))
    _tagged(source_clip, shared / "head" / "VID_20260926_113150_00_001.mp4", T0 + timedelta(seconds=1910))

    bobs = client.post(
        f"{base}/shooters/alice/videos/scan",
        json={"source_dir": str(shared / "from-carol"), "auto_assign_primary": True},
    ).json()
    hers = client.post(
        f"{base}/shooters/alice/videos/scan",
        json={"source_dir": str(shared / "head"), "auto_assign_primary": True},
    ).json()

    assert bobs["auto_assigned"] == {}
    assert hers["auto_assigned"] == {"2": "raw/VID_20260926_113150_00_001.mp4"}
    alice = MatchProject.load(match_model.Match.shooter_root(root, "alice"))
    assert [Path(v.path).name for v in alice.unassigned_videos] == ["IMG_0001.MOV"]


def test_path_keys_compare_umlauts_composed() -> None:
    """Höstfinalen 2026: the per-shooter import got the folder path typed
    (composed "ö"), the sort listed it from disk (decomposed on macOS's
    APFS, where both spellings open the same folder). The lookup key must
    not depend on the spelling. Pure: on Linux the two spellings would be
    two folders, so this checks the key, not a filesystem."""
    import unicodedata

    from splitsmith.ui.footage_sort_api import _resolved

    composed = unicodedata.normalize("NFC", "/nonexistent/Höstfinalen XI - albin/IMG_5262.MOV")
    decomposed = unicodedata.normalize("NFD", composed)

    assert composed != decomposed
    assert _resolved(composed) == _resolved(decomposed)


def test_sort_across_shooters_reads_every_unassigned_clip_without_a_folder(
    tmp_path: Path, source_clip: Path
) -> None:
    """The Footage page's "Sort across shooters" sorts exactly the videos
    unassigned in any shooter's project, wherever they came from, with no
    folder to pick (2026-10-02: a second picker sent the user back into the
    per-shooter import), and import places them."""
    _, client, root, base = _match_app(tmp_path)
    shared = _shared_folder(tmp_path, source_clip)
    _tagged(source_clip, shared / "elsewhere" / "IMG_0099.MOV", T0 + timedelta(hours=3))
    client.post(
        f"{base}/shooters/alice/videos/scan",
        json={
            "source_paths": [str(shared / "from-carol" / n) for n in ("IMG_0001.MOV", "IMG_0002.MOV")],
            "auto_assign_primary": False,
        },
    )

    view = _scan(client, base, None)

    assert view["status"] == "ready"
    assert sorted(c["filename"] for c in view["clips"]) == ["IMG_0001.MOV", "IMG_0002.MOV"]
    assert {c["proposal"]["shooter"] for c in view["clips"]} == {"alice", "bob"}
    client.post(f"{base}/match/footage-sort/{view['scan_id']}/import", json={})
    bob = MatchProject.load(match_model.Match.shooter_root(root, "bob"))
    assert [Path(v.path).name for v in bob.stage(1).videos] == ["IMG_0002.MOV"]


def test_sort_across_shooters_with_nothing_unassigned_says_so(tmp_path: Path, source_clip: Path) -> None:
    _, client, _, base = _match_app(tmp_path)

    resp = client.post(f"{base}/match/footage-sort/scan", json={"unassigned": True})

    assert resp.status_code == 409


def test_scrub_strips_follow_the_scan(tmp_path: Path, source_clip: Path) -> None:
    """The review opens as soon as the clips are read; the hover-scrub
    strips are built after, and the view reports them as they land."""
    from PIL import Image

    _, client, _, base = _match_app(tmp_path)
    view = _scan(client, base, _shared_folder(tmp_path, source_clip))

    deadline = time.monotonic() + 60
    while view["strips_pending"] and time.monotonic() < deadline:
        time.sleep(0.2)
        view = client.get(f"{base}/match/footage-sort/{view['scan_id']}").json()

    assert view["strips_pending"] == 0
    assert all(c["strip"] for c in view["clips"])
    strip = client.get(f"{base}/match/footage-sort/{view['scan_id']}/thumbs/0/strip.jpg")
    assert strip.status_code == 200
    out = tmp_path / "strip.jpg"
    out.write_bytes(strip.content)
    with Image.open(out) as img:
        assert img.size == (1600, 90)


def test_import_one_shooter_and_keep_reviewing(tmp_path: Path, source_clip: Path) -> None:
    """The per-shooter Import: only that shooter's checked clips go in, the
    review stays open with the rest, and each batch keeps its report."""
    _, client, root, base = _match_app(tmp_path)
    view = _scan(client, base, _shared_folder(tmp_path, source_clip))

    first = client.post(f"{base}/match/footage-sort/{view['scan_id']}/import", json={"shooters": ["bob"]})

    assert first.status_code == 200, first.text
    assert [(i["shooter"], i["stage"]) for i in first.json()["imported"]] == [("bob", 1)]
    alice_clip = next(c["clip_id"] for c in view["clips"] if c["filename"] == "IMG_0001.MOV")
    assert first.json()["not_imported"][alice_clip] == "another shooter's import"
    after = client.get(f"{base}/match/footage-sort/{view['scan_id']}").json()
    assert after["status"] == "ready"
    by_name = {c["filename"]: c for c in after["clips"]}
    assert by_name["IMG_0002.MOV"]["imported_by"] == "bob"
    assert by_name["IMG_0001.MOV"]["checked"] is True
    alice = MatchProject.load(match_model.Match.shooter_root(root, "alice"))
    assert alice.stage(1).videos == []

    second = client.post(f"{base}/match/footage-sort/{view['scan_id']}/import", json={})

    assert [(i["shooter"], i["stage"]) for i in second.json()["imported"]] == [("alice", 1)]
    assert Path(first.json()["report"]).name.endswith("-report.json")
    assert Path(second.json()["report"]).name.endswith("-report-2.json")
    assert client.get(f"{base}/match/footage-sort/{view['scan_id']}").json()["status"] == "imported"


def test_sort_picked_files(tmp_path: Path, source_clip: Path) -> None:
    """The picker's file mode: sort exactly the picked videos."""
    _, client, _, base = _match_app(tmp_path)
    shared = _shared_folder(tmp_path, source_clip)
    picked = [str(shared / "from-carol" / "IMG_0002.MOV"), str(shared / "from-carol" / "IMG_0003.HEIC")]

    resp = client.post(f"{base}/match/footage-sort/scan", json={"source_paths": picked})
    assert resp.status_code == 200, resp.text
    scan_id = resp.json()["scan_id"]
    deadline = time.monotonic() + 30
    while client.get(f"{base}/match/footage-sort/{scan_id}").json()["status"] == "scanning":
        assert time.monotonic() < deadline
        time.sleep(0.1)
    view = client.get(f"{base}/match/footage-sort/{scan_id}").json()

    assert [c["filename"] for c in view["clips"]] == ["IMG_0002.MOV"]
    assert view["clips"][0]["proposal"]["shooter"] == "bob"


def test_open_sorts_are_listed_until_placed_or_discarded(tmp_path: Path, source_clip: Path) -> None:
    """Footage offers to continue a sort; one fully imported or discarded
    is no longer offered, and a discarded one keeps its record."""
    _, client, root, base = _match_app(tmp_path)
    shared = _shared_folder(tmp_path, source_clip)
    first = _scan(client, base, shared)
    second = _scan(client, base, shared / "from-carol")

    listed = client.get(f"{base}/match/footage-sort").json()
    assert [s["scan_id"] for s in listed] == [second["scan_id"], first["scan_id"]]
    assert {s["to_review"] for s in listed} == {2}

    client.post(f"{base}/match/footage-sort/{first['scan_id']}/import", json={"shooters": ["bob"]})
    after_partial = {s["scan_id"]: s["to_review"] for s in client.get(f"{base}/match/footage-sort").json()}
    assert after_partial == {first["scan_id"]: 1, second["scan_id"]: 1}

    assert client.delete(f"{base}/match/footage-sort/{second['scan_id']}").status_code == 200
    client.post(f"{base}/match/footage-sort/{first['scan_id']}/import", json={})

    assert client.get(f"{base}/match/footage-sort").json() == []
    assert client.get(f"{base}/match/footage-sort/{second['scan_id']}").json()["status"] == "discarded"


def test_a_full_import_leaves_the_sort_open_while_clips_need_the_user(
    tmp_path: Path, source_clip: Path
) -> None:
    """Importing everything checked while a camera still waits for its
    anchor keeps the sort open, offered on Footage with what is left; a
    clip of nobody (skipped) does not keep it open."""
    _, client, _, base = _match_app(tmp_path)
    shared = _shared_folder(tmp_path, source_clip)
    fast = timedelta(minutes=10)
    _tagged(source_clip, shared / "head" / "VID_20260926_110000_00_001.mp4", T0 + fast)
    _tagged(
        source_clip, shared / "head" / "VID_20260926_113000_00_002.mp4", T0 + timedelta(seconds=1200) + fast
    )
    _tagged(source_clip, shared / "from-carol" / "IMG_0009.MOV", T0 + timedelta(seconds=2400))
    view = _scan(client, base, shared)
    by_name = {c["filename"]: c for c in view["clips"]}
    assert by_name["IMG_0009.MOV"]["proposal"]["confidence"] == "skipped"
    head = [c for c in view["clips"] if c["filename"].startswith("VID_")]
    assert {c["proposal"]["confidence"] for c in head} == {"needs_you"}

    done = client.post(f"{base}/match/footage-sort/{view['scan_id']}/import", json={}).json()

    assert len(done["imported"]) == 2
    assert done["remaining"] == 2
    assert client.get(f"{base}/match/footage-sort/{view['scan_id']}").json()["status"] == "ready"
    (open_sort,) = client.get(f"{base}/match/footage-sort").json()
    assert (open_sort["scan_id"], open_sort["to_review"]) == (view["scan_id"], 2)

    first, second = sorted(c["clip_id"] for c in head)
    client.put(
        f"{base}/match/footage-sort/{view['scan_id']}/decisions",
        json={"anchors": [{"clip_id": first, "shooter": "alice", "stage": 1}], "checked": {first: True}},
    )
    last = client.post(f"{base}/match/footage-sort/{view['scan_id']}/import", json={}).json()

    assert (len(last["imported"]), last["remaining"]) == (2, 0)
    assert client.get(f"{base}/match/footage-sort/{view['scan_id']}").json()["status"] == "imported"
    assert client.get(f"{base}/match/footage-sort").json() == []


def test_a_stage_with_a_primary_shows_new_clips_as_secondary(tmp_path: Path, source_clip: Path) -> None:
    """Alice's head cam is already her stage 1 primary. A phone clip of the
    same run in a sort is shown as secondary, which is what the import will
    make it; bob's clip, on a stage without one, is still the primary."""
    _, client, root, base = _match_app(tmp_path)
    shared = _shared_folder(tmp_path, source_clip)
    _tagged(source_clip, shared / "head" / "VID_20260926_110010_00_001.mp4", T0 + timedelta(seconds=10))
    client.post(
        f"{base}/shooters/alice/videos/scan",
        json={"source_dir": str(shared / "head"), "auto_assign_primary": True},
    )

    view = _scan(client, base, shared / "from-carol")

    roles = {c["filename"]: c["proposal"]["role"] for c in view["clips"]}
    assert roles == {"IMG_0001.MOV": "secondary", "IMG_0002.MOV": "primary"}
    client.post(f"{base}/match/footage-sort/{view['scan_id']}/import", json={})
    alice = MatchProject.load(match_model.Match.shooter_root(root, "alice"))
    assert [(Path(v.path).name, v.role) for v in alice.stage(1).videos] == [
        ("VID_20260926_110010_00_001.mp4", "primary"),
        ("IMG_0001.MOV", "secondary"),
    ]


# --- the same clip from a second path (#1124, part 2) ----------------------------


def _copy_elsewhere(tmp_path: Path, clip: Path, name: str) -> Path:
    """A byte-identical copy under another folder and name (a phone export
    of a clip that also arrived from the file server)."""
    dest = tmp_path / "second-source" / name
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(clip, dest)
    return dest


def test_the_same_clip_from_another_path_reads_as_already_imported(tmp_path: Path, source_clip: Path) -> None:
    _, client, root, base = _match_app(tmp_path)
    shared = _shared_folder(tmp_path, source_clip)
    first = _scan(client, base, shared)
    client.post(f"{base}/match/footage-sort/{first['scan_id']}/import", json={})
    copy = _copy_elsewhere(tmp_path, shared / "from-carol" / "IMG_0001.MOV", "alice-stage1.mov")

    again = _scan(client, base, copy.parent)

    [clip] = again["clips"]
    assert clip["imported_by"] == "alice"
    assert clip["checked"] is False
    resp = client.post(f"{base}/match/footage-sort/{again['scan_id']}/import", json={})
    assert resp.json()["imported"] == []
    alice = MatchProject.load(match_model.Match.shooter_root(root, "alice"))
    assert len(alice.all_videos()) == 1


def test_a_clip_registered_before_fingerprints_is_still_recognised(tmp_path: Path, source_clip: Path) -> None:
    """Videos imported by an older version carry no fingerprint; the scan
    backfills them from their reachable sources first."""
    _, client, root, base = _match_app(tmp_path)
    shared = _shared_folder(tmp_path, source_clip)
    first = _scan(client, base, shared)
    client.post(f"{base}/match/footage-sort/{first['scan_id']}/import", json={})
    alice_root = match_model.Match.shooter_root(root, "alice")
    alice = MatchProject.load(alice_root)
    for video in alice.all_videos():
        video.fingerprint = None
    alice.save(alice_root)
    copy = _copy_elsewhere(tmp_path, shared / "from-carol" / "IMG_0001.MOV", "alice-stage1.mov")

    again = _scan(client, base, copy.parent)

    assert [c["imported_by"] for c in again["clips"]] == ["alice"]
    assert MatchProject.load(alice_root).all_videos()[0].fingerprint is not None


def test_the_per_shooter_scan_skips_a_clip_another_shooter_has(tmp_path: Path, source_clip: Path) -> None:
    _, client, root, base = _match_app(tmp_path)
    shared = _shared_folder(tmp_path, source_clip)
    first = _scan(client, base, shared)
    client.post(f"{base}/match/footage-sort/{first['scan_id']}/import", json={})
    copy = _copy_elsewhere(tmp_path, shared / "from-carol" / "IMG_0001.MOV", "alice-stage1.mov")

    resp = client.post(f"{base}/shooters/bob/videos/scan", json={"source_paths": [str(copy)]})

    assert resp.status_code == 200, resp.text
    assert resp.json()["registered"] == []
    assert resp.json()["skipped"] == ["alice-stage1.mov: already imported for Alice"]
    bob = MatchProject.load(match_model.Match.shooter_root(root, "bob"))
    assert [Path(v.path).name for v in bob.all_videos()] == ["IMG_0002.MOV"]


def test_the_per_shooter_scan_says_where_an_unassigned_original_is(tmp_path: Path, source_clip: Path) -> None:
    """The original sits in another shooter's unassigned tray: the skip
    names the tray, because moving it from there is the fix (#1227)."""
    _, client, root, base = _match_app(tmp_path)
    shared = _shared_folder(tmp_path, source_clip)
    client.post(
        f"{base}/shooters/alice/videos/scan",
        json={"source_dir": str(shared / "from-carol"), "auto_assign_primary": False},
    )
    copy = _copy_elsewhere(tmp_path, shared / "from-carol" / "IMG_0002.MOV", "bob-stage1.mov")

    resp = client.post(f"{base}/shooters/bob/videos/scan", json={"source_paths": [str(copy)]})

    assert resp.status_code == 200, resp.text
    assert resp.json()["registered"] == []
    assert resp.json()["skipped"] == ["bob-stage1.mov: in Alice's unassigned clips (move it from Unassigned)"]


def test_a_copy_of_a_clip_in_the_wrong_tray_moves_the_original(tmp_path: Path, source_clip: Path) -> None:
    """The per-shooter Add footage filed bob's clip under alice; the sort
    then meets a copy of it from another source. The import moves alice's
    entry to bob, as it does for the original path, rather than
    registering the copy as a second clip."""
    _, client, root, base = _match_app(tmp_path)
    shared = _shared_folder(tmp_path, source_clip)
    client.post(
        f"{base}/shooters/alice/videos/scan",
        json={"source_dir": str(shared / "from-carol"), "auto_assign_primary": False},
    )
    copy = _copy_elsewhere(tmp_path, shared / "from-carol" / "IMG_0002.MOV", "bob-stage1.mov")

    view = _scan(client, base, copy.parent)

    [clip] = view["clips"]
    assert (clip["unassigned_in"], clip["proposal"]["shooter"]) == ("alice", "bob")
    client.put(
        f"{base}/match/footage-sort/{view['scan_id']}/decisions",
        json={"checked": {clip["clip_id"]: True}},
    )
    resp = client.post(f"{base}/match/footage-sort/{view['scan_id']}/import", json={})
    assert resp.status_code == 200, resp.text
    alice = MatchProject.load(match_model.Match.shooter_root(root, "alice"))
    bob = MatchProject.load(match_model.Match.shooter_root(root, "bob"))
    assert [Path(v.path).name for v in alice.unassigned_videos] == ["IMG_0001.MOV"]
    assert [Path(v.path).name for v in bob.all_videos()] == ["IMG_0002.MOV"]


def test_the_per_shooter_scan_recognises_a_clip_registered_before_fingerprints(
    tmp_path: Path, source_clip: Path
) -> None:
    _, client, root, base = _match_app(tmp_path)
    shared = _shared_folder(tmp_path, source_clip)
    first = _scan(client, base, shared)
    client.post(f"{base}/match/footage-sort/{first['scan_id']}/import", json={})
    alice_root = match_model.Match.shooter_root(root, "alice")
    alice = MatchProject.load(alice_root)
    for video in alice.all_videos():
        video.fingerprint = None
    alice.save(alice_root)
    copy = _copy_elsewhere(tmp_path, shared / "from-carol" / "IMG_0001.MOV", "alice-stage1.mov")

    resp = client.post(f"{base}/shooters/bob/videos/scan", json={"source_paths": [str(copy)]})

    assert resp.json()["skipped"] == ["alice-stage1.mov: already imported for Alice"]


def _import_copy_to_stage_2(client: Any, base: str, view: dict, copy_name: str) -> Any:
    copy = next(c["clip_id"] for c in view["clips"] if c["filename"] == copy_name)
    client.put(
        f"{base}/match/footage-sort/{view['scan_id']}/decisions",
        json={"overrides": [{"clip_id": copy, "shooter": "alice", "stage": 2}], "checked": {copy: True}},
    )
    return client.post(f"{base}/match/footage-sort/{view['scan_id']}/import", json={}).json(), copy


def test_a_copy_beside_its_original_in_one_scan_never_moves_the_original(
    tmp_path: Path, source_clip: Path
) -> None:
    """Both arrive in the same sort; the user sends the copy to stage 2.
    The original keeps stage 1 and the copy is reported, not imported."""
    _, client, root, base = _match_app(tmp_path)
    shared = _shared_folder(tmp_path, source_clip)
    backup = shared / "backup"
    backup.mkdir()
    shutil.copyfile(shared / "from-carol" / "IMG_0001.MOV", backup / "IMG_0001 copy.MOV")
    view = _scan(client, base, shared)

    result, copy = _import_copy_to_stage_2(client, base, view, "IMG_0001 copy.MOV")

    alice = MatchProject.load(match_model.Match.shooter_root(root, "alice"))
    assert [Path(v.path).name for v in alice.stage(1).videos] == ["IMG_0001.MOV"]
    assert alice.stage(2).videos == []
    assert result["not_imported"][copy] == "already imported for alice"


def test_a_scan_from_before_fingerprints_never_moves_a_placed_clip(tmp_path: Path, source_clip: Path) -> None:
    """A review and a project written by an older version carry no
    fingerprints; the import still knows the copy by its content."""
    _, client, root, base = _match_app(tmp_path)
    shared = _shared_folder(tmp_path, source_clip)
    first = _scan(client, base, shared)
    client.post(f"{base}/match/footage-sort/{first['scan_id']}/import", json={})
    copy = _copy_elsewhere(tmp_path, shared / "from-carol" / "IMG_0001.MOV", "alice-stage1.mov")
    view = _scan(client, base, copy.parent)
    record_path = root / footage_sort_api.SORT_DIR / f"{view['scan_id']}.json"
    record = json.loads(record_path.read_text(encoding="utf-8"))
    for clip in record["clips"]:
        clip.pop("fingerprint", None)
    record_path.write_text(json.dumps(record), encoding="utf-8")
    alice_root = match_model.Match.shooter_root(root, "alice")
    alice = MatchProject.load(alice_root)
    for video in alice.all_videos():
        video.fingerprint = None
    alice.save(alice_root)

    _import_copy_to_stage_2(client, base, view, "alice-stage1.mov")

    alice = MatchProject.load(match_model.Match.shooter_root(root, "alice"))
    assert [Path(v.path).name for v in alice.stage(1).videos] == ["IMG_0001.MOV"]
    assert alice.stage(2).videos == []


def test_the_per_shooter_scan_keeps_its_own_shooters_backfill(tmp_path: Path, source_clip: Path) -> None:
    _, client, root, base = _match_app(tmp_path)
    shared = _shared_folder(tmp_path, source_clip)
    first = _scan(client, base, shared)
    client.post(f"{base}/match/footage-sort/{first['scan_id']}/import", json={})
    alice_root = match_model.Match.shooter_root(root, "alice")
    alice = MatchProject.load(alice_root)
    for video in alice.all_videos():
        video.fingerprint = None
    alice.save(alice_root)
    copy = _copy_elsewhere(tmp_path, shared / "from-carol" / "IMG_0001.MOV", "renamed.mov")

    client.post(f"{base}/shooters/alice/videos/scan", json={"source_paths": [str(copy)]})

    alice = MatchProject.load(alice_root)
    assert [Path(v.path).name for v in alice.all_videos()] == ["IMG_0001.MOV"]
    assert alice.all_videos()[0].fingerprint is not None


def test_the_fingerprint_backfill_runs_off_the_event_loop(
    tmp_path: Path, source_clip: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The backfill stats every registered source across every shooter; one
    on a dead network mount would stall the server if an async route ran
    it inline (#1227). Both async callers hand it to the threadpool."""
    import asyncio

    _, client, _root, base = _match_app(tmp_path)
    shared = _shared_folder(tmp_path, source_clip)
    first = _scan(client, base, shared)
    copy = _copy_elsewhere(tmp_path, shared / "from-carol" / "IMG_0001.MOV", "alice-stage1.mov")
    on_loop: list[bool] = []
    real = MatchProject.backfill_fingerprints

    def probe(self: MatchProject, root: Path) -> int:
        try:
            asyncio.get_running_loop()
            on_loop.append(True)
        except RuntimeError:
            on_loop.append(False)
        return real(self, root)

    monkeypatch.setattr(MatchProject, "backfill_fingerprints", probe)

    client.post(f"{base}/match/footage-sort/{first['scan_id']}/import", json={})
    assert on_loop and not any(on_loop), "import_scan backfilled on the event loop"
    on_loop.clear()
    client.post(f"{base}/shooters/bob/videos/scan", json={"source_paths": [str(copy)]})
    assert on_loop and not any(on_loop), "scan_videos backfilled on the event loop"


# --- reference footage for the compare panel (spec 2026-10-21) ----------------


def _references(view: dict) -> set[tuple[str, int, str, str]]:
    return {(r["shooter"], r["stage"], r["source"], r["stream_kind"]) for r in view["references"]}


def _wait_for_frames(client, base: str, scan_id: str) -> dict:  # type: ignore[no-untyped-def]
    deadline = time.monotonic() + 30
    while time.monotonic() < deadline:
        view = client.get(f"{base}/match/footage-sort/{scan_id}").json()
        if view["frames_pending"] == 0:
            return view
        time.sleep(0.1)
    raise AssertionError("reference frames were not built")


def test_view_lists_sort_references_for_checked_clips(tmp_path: Path, source_clip: Path) -> None:
    """Before anyone is imported the sort's own confident clips stand in
    for a shooter's stage, and unchecking one withdraws it."""
    _, client, _, base = _match_app(tmp_path)
    view = _scan(client, base, _shared_folder(tmp_path, source_clip))

    assert _references(view) == {("alice", 1, "sort", "auto"), ("bob", 1, "sort", "auto")}
    by_shooter = {r["shooter"]: r for r in view["references"]}
    assert by_shooter["alice"]["clip_id"] == "from-carol/IMG_0001.MOV"
    assert by_shooter["alice"]["frame"] is True
    assert {s["key"]: s["stages_with_footage"] for s in view["shooters"]} == {"alice": [], "bob": []}

    after = client.put(
        f"{base}/match/footage-sort/{view['scan_id']}/decisions",
        json={"anchors": [], "overrides": [], "checked": {"from-carol/IMG_0001.MOV": False}},
    ).json()

    assert _references(after) == {("bob", 1, "sort", "auto")}


def test_an_import_turns_the_reference_into_a_project_one(tmp_path: Path, source_clip: Path) -> None:
    _, client, _, base = _match_app(tmp_path)
    view = _scan(client, base, _shared_folder(tmp_path, source_clip))
    scan_id = view["scan_id"]

    client.post(f"{base}/match/footage-sort/{scan_id}/import", json={"shooters": ["alice"]})
    after = client.get(f"{base}/match/footage-sort/{scan_id}").json()

    assert _references(after) == {("alice", 1, "project", "auto"), ("bob", 1, "sort", "auto")}
    alice = next(r for r in after["references"] if r["shooter"] == "alice")
    assert alice["video_id"] and alice["video_path"].endswith("IMG_0001.MOV")
    assert next(s for s in after["shooters"] if s["key"] == "alice")["stages_with_footage"] == [1]

    built = _wait_for_frames(client, base, scan_id)

    assert next(r for r in built["references"] if r["shooter"] == "alice")["frame"] is True
    frame = client.get(f"{base}/match/footage-sort/{scan_id}/reference-frames/alice/1.jpg")
    assert frame.status_code == 200 and frame.headers["content-type"] == "image/jpeg"
    assert client.get(f"{base}/match/footage-sort/{scan_id}/reference-frames/bob/1.jpg").status_code == 404


def test_a_trimmed_stage_streams_the_trim(tmp_path: Path, source_clip: Path) -> None:
    from splitsmith.ui.audio import trimmed_video_path

    _, client, root, base = _match_app(tmp_path)
    view = _scan(client, base, _shared_folder(tmp_path, source_clip))
    client.post(f"{base}/match/footage-sort/{view['scan_id']}/import", json={"shooters": ["alice"]})
    sroot = match_model.Match.shooter_root(root, "alice")
    alice = MatchProject.load(sroot)
    primary = alice.stage(1).primary()
    assert primary is not None
    primary.beep_time = 1.0
    alice.save(sroot)
    trim = trimmed_video_path(sroot, 1, primary, project=alice)
    trim.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy(source_clip, trim)

    after = client.get(f"{base}/match/footage-sort/{view['scan_id']}").json()

    assert ("alice", 1, "project", "trim") in _references(after)


def _wait_for_scan_job(client) -> None:  # type: ignore[no-untyped-def]
    """The scan job outlives ``ready`` (it builds strips after); a frames
    job is never queued beside it, so wait it out first."""
    deadline = time.monotonic() + 30
    while time.monotonic() < deadline:
        jobs = client.get("/api/me/jobs").json()
        if not any(
            j["kind"] == footage_sort_api.JOB_KIND and j["status"] in ("pending", "running") for j in jobs
        ):
            return
        time.sleep(0.1)
    raise AssertionError("scan job did not finish")


def test_a_poll_queues_one_frames_job(tmp_path: Path, source_clip: Path) -> None:
    """A project reference without a frame queues the build from the
    view, once, so a reopened or re-trimmed scan gets its frames without
    a request ever extracting one."""
    _, client, _, base = _match_app(tmp_path)
    view = _scan(client, base, _shared_folder(tmp_path, source_clip))
    scan_id = view["scan_id"]
    _wait_for_scan_job(client)
    client.post(f"{base}/match/footage-sort/{scan_id}/import", json={"shooters": ["alice"]})

    client.get(f"{base}/match/footage-sort/{scan_id}")
    client.get(f"{base}/match/footage-sort/{scan_id}")

    jobs = [j for j in client.get("/api/me/jobs").json() if j["kind"] == footage_sort_api.FRAMES_JOB_KIND]
    assert len(jobs) == 1
    _wait_for_frames(client, base, scan_id)


def test_a_frame_that_cannot_be_built_stops_the_polling(tmp_path: Path, source_clip: Path) -> None:
    """Carol's stage 1 primary is not a video. Its frame fails once, is
    marked, and the view neither counts it as pending nor queues a frames
    job for it on every poll."""
    from splitsmith.match_project import StageVideo

    _, client, root, base = _match_app(tmp_path, {**SCORECARDS, "carol": {}})
    garbage = tmp_path / "garbage.mp4"
    garbage.write_bytes(b"not a video")
    croot = match_model.Match.shooter_root(root, "carol")
    carol = MatchProject.load(croot)
    carol.stages = [
        StageEntry(
            stage_number=1,
            stage_name="S1",
            time_seconds=20.0,
            videos=[StageVideo(path=garbage, role="primary")],
        )
    ]
    carol.save(croot)

    view = _scan(client, base, _shared_folder(tmp_path, source_clip))
    built = _wait_for_frames(client, base, view["scan_id"])

    assert ("carol", 1, "project", "auto") in _references(built)
    assert next(r for r in built["references"] if r["shooter"] == "carol")["frame"] is False
    client.get(f"{base}/match/footage-sort/{view['scan_id']}")
    jobs = [j for j in client.get("/api/me/jobs").json() if j["kind"] == footage_sort_api.FRAMES_JOB_KIND]
    assert jobs == []


def test_a_camera_shooter_is_stored_and_kept(tmp_path: Path, source_clip: Path) -> None:
    """Whose camera (spec 2026-10-22): the user's choice is stored on the
    sort, shown on the camera, and a decisions write without it keeps it."""
    _, client, _, base = _match_app(tmp_path)
    view = _scan(client, base, _shared_folder(tmp_path, source_clip))
    url = f"{base}/match/footage-sort/{view['scan_id']}/decisions"
    key = view["cameras"][0]["key"]

    chosen = client.put(
        url, json={"camera_shooters": [{"camera_key": key, "shooter": "bob"}], "checked": {}}
    ).json()
    assert chosen["camera_shooters"] == [{"camera_key": key, "shooter": "bob"}]
    assert (chosen["cameras"][0]["shooter"], chosen["cameras"][0]["shooter_source"]) == ("bob", "user")

    kept = client.put(url, json={"checked": {}}).json()
    assert kept["camera_shooters"] == [{"camera_key": key, "shooter": "bob"}]
    cleared = client.put(url, json={"camera_shooters": [], "checked": {}}).json()
    assert cleared["camera_shooters"] == []


def test_the_engine_gets_each_shooters_order(tmp_path: Path) -> None:
    project = MatchProject.init(tmp_path / "p", name="Order")
    project.stages = [
        StageEntry(
            stage_number=n,
            stage_name=f"S{n}",
            time_seconds=20.0,
            scorecard_updated_at=T0 + timedelta(minutes=m),
        )
        for n, m in ((1, 30), (2, 10), (3, 20))
    ]
    assert footage_sort_api._shot_order(project) == [2, 3, 1]
    project.stage(1).shot_order, project.stage(3).shot_order = 1, 2
    assert footage_sort_api._shot_order(project) == [1, 3]


def test_a_clip_with_no_clock_is_listened_to_and_suggested(
    tmp_path: Path, source_clip: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Only the clip the clock left open is read, its run names the stage
    whose official time it matches, and it is never pre-checked."""
    heard: list[str] = []

    def read(source: Path, clip: Any, **_: Any) -> footage_sort_api.runs.RunReading:
        heard.append(source.name)
        return footage_sort_api.runs.RunReading(beep=2.0, shots=[1.5, 26.04])

    monkeypatch.setattr(footage_sort_api.runs, "_read", read)
    _, client, root, base = _match_app(tmp_path)
    sroot = match_model.Match.shooter_root(root, "bob")
    project = MatchProject.load(sroot)
    project.stages[1].time_seconds = 26.0
    project.save(sroot)
    shared = _shared_folder(tmp_path, source_clip)
    (shared / "stick").mkdir()
    shutil.copy(source_clip, shared / "stick" / "clip.mp4")

    scan_id = _scan(client, base, shared)["scan_id"]
    deadline = time.monotonic() + 20
    while (view := client.get(f"{base}/match/footage-sort/{scan_id}").json())["runs_pending"]:
        assert time.monotonic() < deadline
        time.sleep(0.1)

    assert heard == ["clip.mp4"]
    clip = next(c for c in view["clips"] if c["filename"] == "clip.mp4")
    p = clip["proposal"]
    assert (p["shooter"], p["stage"], p["confidence"], clip["checked"]) == ("bob", 2, "medium", False)
    assert p["reason"]["stage_time"] == 26.0
