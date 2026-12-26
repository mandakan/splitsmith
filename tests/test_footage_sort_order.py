"""The footage sort's recording order, file names and shooting order
(``footage_sort_names.py`` and ``footage_sort._order_pass``, spec
2026-10-22): clocks and scorecard times failed, the user knows the order
the shooter shot the stages."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from splitsmith import footage_sort
from splitsmith.footage_sort import CameraShooter, Override, ShooterScorecards, SortClip, propose
from splitsmith.footage_sort_names import (
    name_number,
    name_time,
    recording_rank,
    shooter_in_name,
    stage_in_name,
)

PEOPLE = [("henrik", "Henrik Berg"), ("mathias", "Mathias Axell")]
T0 = datetime(2023, 9, 9, 9, tzinfo=UTC)


def test_name_time_and_number() -> None:
    assert name_time("PXL_20230909_101522123.mp4") == "20230909101522123"
    assert name_time("VID_20230909_101522.mp4") == "20230909101522000"
    assert name_time("IMG_0412.MOV") is None
    assert name_number("IMG_0412.MOV") == (412, 0)
    assert name_number("video-2438_singular_display.mov") == (2438, 0)
    gopro = ["GX010013.MP4", "GX020012.MP4", "GX010012.MP4"]
    assert sorted(gopro, key=name_number) == ["GX010012.MP4", "GX020012.MP4", "GX010013.MP4"]  # type: ignore[arg-type]


def test_stage_in_name() -> None:
    assert stage_in_name("henrik_stage_1.MOV") == 1
    assert stage_in_name("Albin_pov_stage_11_reshoot.mov") == 11
    assert stage_in_name("Henrik_S01_B50.MOV") == 1
    assert stage_in_name("Stage 03.mp4") == 3
    assert stage_in_name("st7.mp4") == 7
    assert stage_in_name("IMG_3.MOV") is None
    assert stage_in_name("best3.mp4") is None
    assert stage_in_name("PXL_20230909_101522123.mp4") is None


def test_shooter_in_name() -> None:
    assert shooter_in_name("Henrik", PEOPLE) == "henrik"
    assert shooter_in_name("henrik berg clips", PEOPLE) == "henrik"
    assert shooter_in_name("HENRIK_clips", PEOPLE) == "henrik"
    assert shooter_in_name("Höstfinalen XI - mathias", PEOPLE) == "mathias"
    assert shooter_in_name("henrik and mathias", PEOPLE) is None
    assert shooter_in_name("jannes", PEOPLE) is None
    assert shooter_in_name("", PEOPLE) is None


def test_recording_rank_uses_one_kind_for_the_camera() -> None:
    names = ["IMG_0003.MOV", "IMG_0001.MOV", "IMG_0002.MOV"]
    assert recording_rank(names, [None] * 3, [None] * 3, clock_ok=False) == ([1, 2, 0], "name_number")
    mixed = ["IMG_0003.MOV", "clip.mov"]
    starts = [T0 + timedelta(minutes=5), T0]
    assert recording_rank(mixed, starts, [None, None], clock_ok=False) == ([1, 0], "recorded")
    assert recording_rank(mixed, [None, None], [None, None], clock_ok=False) is None


# --- the engine ---------------------------------------------------------


def _phone(n: int, *, prefix: str = "IMG_", folder: str = "phone") -> list[SortClip]:
    """A phone with no usable clock: no recorded start at all."""
    return [
        SortClip(clip_id=f"c{i}", folder=folder, filename=f"{prefix}{i:04d}.MOV") for i in range(1, n + 1)
    ]


def _henrik(order: list[int], covered: list[int] | None = None) -> ShooterScorecards:
    return ShooterScorecards(key="henrik", name="Henrik Berg", order=order, covered=covered or [])


def _by_clip(proposal: footage_sort.SortProposal) -> dict[str, tuple[str | None, int | None, str]]:
    return {p.clip_id: (p.shooter, p.stage, p.confidence) for p in proposal.clips}


def test_equal_counts_line_up_with_the_order() -> None:
    clips = _phone(3)
    key = footage_sort.camera_key(clips[0])

    out = propose(
        clips, [_henrik([3, 1, 2])], camera_shooters=[CameraShooter(camera_key=key, shooter="henrik")]
    )

    assert _by_clip(out) == {
        "c1": ("henrik", 3, "needs_you"),
        "c2": ("henrik", 1, "needs_you"),
        "c3": ("henrik", 2, "needs_you"),
    }
    reason = next(p.reason for p in out.clips if p.clip_id == "c2")
    assert (reason.order_rank, reason.order_position, reason.order_evidence) == (2, 2, "name_number")
    assert out.cameras[0].shooter == "henrik" and out.cameras[0].shooter_source == "user"


def test_an_extra_clip_leaves_its_stretch_open() -> None:
    clips = _phone(4)
    key = footage_sort.camera_key(clips[0])

    out = propose(
        clips, [_henrik([1, 2, 3])], camera_shooters=[CameraShooter(camera_key=key, shooter="henrik")]
    )

    assert all(p.shooter is None for p in out.clips)


def test_a_placed_clip_splits_the_stretches() -> None:
    clips = _phone(5)
    key = footage_sort.camera_key(clips[0])
    # c3 is a walkthrough the user skipped; c4 is placed on stage 30. Before
    # it, two clips for two open stages; after it, one for one.
    overrides = [Override(clip_id="c3", skip=True), Override(clip_id="c4", shooter="henrik", stage=30)]

    out = propose(
        clips,
        [_henrik([10, 20, 30, 40])],
        overrides=overrides,
        camera_shooters=[CameraShooter(camera_key=key, shooter="henrik")],
    )

    got = _by_clip(out)
    assert got["c1"][:2] == ("henrik", 10) and got["c2"][:2] == ("henrik", 20)
    assert got["c5"][:2] == ("henrik", 40)
    assert got["c4"] == ("henrik", 30, "high")


def test_covered_stages_are_not_open() -> None:
    clips = _phone(2)
    key = footage_sort.camera_key(clips[0])

    out = propose(
        clips,
        [_henrik([1, 2, 3], covered=[2])],
        camera_shooters=[CameraShooter(camera_key=key, shooter="henrik")],
    )

    assert [(p.shooter, p.stage) for p in out.clips] == [("henrik", 1), ("henrik", 3)]


def test_a_decided_clip_names_the_camera() -> None:
    clips = _phone(3)

    out = propose(clips, [_henrik([1, 2, 3])], overrides=[Override(clip_id="c1", shooter="henrik", stage=1)])

    assert out.cameras[0].shooter_source == "clip"
    assert [(p.stage, p.confidence) for p in out.clips] == [(1, "high"), (2, "needs_you"), (3, "needs_you")]


def test_the_folder_names_the_camera_and_two_names_name_nobody() -> None:
    mathias = ShooterScorecards(key="mathias", name="Mathias Axell", order=[1, 2])
    out = propose(_phone(2, folder="Henrik"), [_henrik([2, 1]), mathias])
    assert out.cameras[0].shooter_source == "folder"
    assert [p.stage for p in out.clips] == [2, 1]

    both = propose(_phone(2, folder="henrik och mathias"), [_henrik([2, 1]), mathias])
    assert both.cameras[0].shooter is None and all(p.shooter is None for p in both.clips)


def test_a_stage_in_the_file_name_places_the_clip() -> None:
    clips = [
        SortClip(clip_id="a", filename="henrik_stage_2.MOV"),
        SortClip(clip_id="b", filename="henrik_stage_5.MOV"),
    ]

    henrik = _henrik([])
    henrik.stages = [1, 2, 3, 4, 5, 6]
    out = propose(clips, [henrik])

    assert _by_clip(out) == {"a": ("henrik", 2, "medium"), "b": ("henrik", 5, "medium")}
    assert all(p.reason.stage_from_name for p in out.clips)


def test_a_named_stage_must_exist_and_still_be_missing() -> None:
    clips = [
        SortClip(clip_id="a", filename="henrik_stage_99.MOV"),
        SortClip(clip_id="b", filename="henrik_stage_3.MOV"),
        SortClip(clip_id="c", filename="henrik_stage_4.MOV"),
    ]
    henrik = _henrik([], covered=[3])
    henrik.stages = [1, 2, 3, 4]

    out = propose(clips, [henrik])

    assert _by_clip(out)["a"][:2] == (None, None)
    assert _by_clip(out)["b"][:2] == (None, None)
    assert _by_clip(out)["c"] == ("henrik", 4, "medium")


def test_without_an_order_the_clips_ask_for_one() -> None:
    clips = _phone(2)
    key = footage_sort.camera_key(clips[0])

    out = propose(clips, [_henrik([])], camera_shooters=[CameraShooter(camera_key=key, shooter="henrik")])

    assert all(p.reason.issue == "needs_order" and p.shooter is None for p in out.clips)


def test_a_camera_the_clock_places_is_untouched() -> None:
    """Scorecards line the camera up: the order pass changes nothing."""
    cards = {1: T0 + timedelta(minutes=3), 2: T0 + timedelta(minutes=33)}
    clips = [
        SortClip(clip_id="x1", folder="Henrik", filename="IMG_0001.MOV", start=T0, duration=60.0),
        SortClip(
            clip_id="x2",
            folder="Henrik",
            filename="IMG_0002.MOV",
            start=T0 + timedelta(minutes=30),
            duration=60.0,
        ),
    ]
    plain = propose(clips, [ShooterScorecards(key="henrik", name="Henrik Berg", scorecards=cards)])
    ordered = propose(
        clips, [ShooterScorecards(key="henrik", name="Henrik Berg", scorecards=cards, order=[2, 1])]
    )

    assert _by_clip(plain) == _by_clip(ordered)
    assert all(p.reason.order_rank is None for p in ordered.clips)


def test_a_trusted_camera_leaves_an_unplaced_clip_alone() -> None:
    """A clip a trusted clock places on nobody (a warm-up) stays skipped,
    even with the camera's shooter and order known."""
    cards = {1: T0 + timedelta(minutes=3), 2: T0 + timedelta(minutes=33)}
    clips = [
        SortClip(clip_id="x1", folder="Henrik", filename="IMG_0001.MOV", start=T0, duration=60.0),
        SortClip(
            clip_id="x2",
            folder="Henrik",
            filename="IMG_0002.MOV",
            start=T0 + timedelta(minutes=30),
            duration=60.0,
        ),
        SortClip(
            clip_id="warm",
            folder="Henrik",
            filename="IMG_0003.MOV",
            start=T0 + timedelta(hours=2),
            duration=60.0,
        ),
    ]
    henrik = ShooterScorecards(
        key="henrik", name="Henrik Berg", scorecards=cards, order=[1, 2, 3], stages=[1, 2, 3]
    )

    out = propose(clips, [henrik])

    warm = next(p for p in out.clips if p.clip_id == "warm")
    assert out.cameras[0].clock == "trusted"
    assert (warm.shooter, warm.stage, warm.reason.order_rank) == (None, None, None)


# --- the length of the run -------------------------------------------------


def _timed(shots: list[float], n: int = 1, folder: str = "phone") -> SortClip:
    return SortClip(clip_id=f"{folder}/{n}", folder=folder, filename=f"IMG_{n:04d}.MOV", run_shots=shots)


_TIMES = [
    ShooterScorecards(key="anna", name="Anna Berg", stages=[1, 2], times={1: 20.0, 2: 31.5}),
    ShooterScorecards(key="olle", name="Olle Lind", stages=[1, 2], times={1: 24.0, 2: 31.55}),
]


def test_a_run_as_long_as_one_stage_time_is_a_suggestion() -> None:
    # The first shot sits on nobody's time and 24.0 has a shot soon after it.
    (p,) = propose([_timed([1.5, 18.0, 20.04])], _TIMES).clips
    assert (p.shooter, p.stage, p.confidence) == ("anna", 1, "medium")
    assert p.reason.stage_time == 20.0
    assert p.reason.issue is None


def test_a_shot_in_the_middle_of_a_run_fits_no_stage() -> None:
    (p,) = propose([_timed([1.5, 20.0, 22.0, 27.0])], _TIMES).clips
    assert (p.shooter, p.confidence) == (None, "needs_you")


def test_two_equal_stage_times_say_nothing_until_the_camera_has_a_shooter() -> None:
    clip = _timed([1.5, 31.52])
    assert propose([clip], _TIMES).clips[0].shooter is None
    key = footage_sort.camera_key(clip)
    owned = propose([clip], _TIMES, camera_shooters=[CameraShooter(camera_key=key, shooter="olle")])
    assert (owned.clips[0].shooter, owned.clips[0].stage) == ("olle", 2)


def test_the_run_length_never_moves_what_the_user_or_the_clock_decided() -> None:
    clip = _timed([1.5, 20.0])
    said = propose([clip], _TIMES, overrides=[Override(clip_id=clip.clip_id, shooter="olle", stage=1)])
    assert (said.clips[0].shooter, said.clips[0].decided_by) == ("olle", "user")
    at = datetime(2026, 9, 26, 11, 0, tzinfo=UTC)
    squad = [_TIMES[0], _TIMES[1].model_copy(update={"scorecards": {1: at + timedelta(seconds=90)}})]
    (p,) = propose([clip.model_copy(update={"start": at, "duration": 60.0})], squad).clips
    assert (p.shooter, p.stage, p.reason.stage_time) == ("olle", 1, None)


def test_two_cameras_of_one_length_share_the_run_and_one_camera_twice_conflicts() -> None:
    two = propose([_timed([20.0]), _timed([20.02], folder="other")], _TIMES)
    assert [(p.confidence, p.reason.run_size) for p in two.clips] == [("medium", 2), ("medium", 2)]
    twice = propose([_timed([20.0]), _timed([20.02], n=2)], _TIMES)
    assert {p.reason.issue for p in twice.clips} == {"conflict"}


def test_between_two_runs_scored_together_the_length_chooses() -> None:
    at = datetime(2026, 9, 26, 11, 0, tzinfo=UTC)
    squad = [
        s.model_copy(update={"scorecards": {1: at + timedelta(seconds=92 + 5 * i)}})
        for i, s in enumerate(_TIMES)
    ]
    squad[0].scorecards[2] = at + timedelta(seconds=1290)
    # A clean clip on stage 2 is what makes the camera's clock trusted.
    clean = _timed([], n=2).model_copy(update={"start": at + timedelta(seconds=1200), "duration": 60.0})
    clip = _timed([1.5, 24.0]).model_copy(update={"start": at, "duration": 60.0})
    unheard = clip.model_copy(update={"run_shots": []})
    assert propose([unheard, clean], squad).clips[0].reason.issue == "ambiguous"
    p = propose([clip, clean], squad).clips[0]
    assert (p.shooter, p.stage, p.confidence, p.reason.rival) == ("olle", 1, "medium", None)
