"""The user's own music on an export (spec 2026-12-28): the tracks kept, the
curve that gives way to the shooting, and the mix, on real ffmpeg."""

from __future__ import annotations

import re
import shutil
import subprocess
from pathlib import Path

import numpy as np
import pytest

from splitsmith import music
from splitsmith.audio_dress import DressError, mix_music_in_place
from splitsmith.music import MusicBed
from splitsmith.render_timeline import TimelineEntry, timeline_path, write_timeline

needs_ffmpeg = pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="needs ffmpeg")
LOW = 10 ** (-14 / 20)


def _stage(start: float, end: float, beep: float | None, last: float | None, n: int = 0) -> TimelineEntry:
    return TimelineEntry(
        kind="stage", name=f"stage_{n:03d}", stage_index=n, start=start, end=end, beep=beep, action_end=last
    )


def _card(kind: str, start: float, end: float) -> TimelineEntry:
    return TimelineEntry(kind=kind, name=kind, stage_index=None, start=start, end=end)


def _level(points: tuple[tuple[float, float], ...], t: float) -> float:
    return float(np.interp(t, [p[0] for p in points], [p[1] for p in points]))


# -- the curve ---------------------------------------------------------------


def test_the_music_is_down_from_the_beep_to_the_last_shot() -> None:
    points = music.envelope([_card("title_page", 0, 3), _stage(3, 25, 8, 20)], "low")
    assert _level(points, 7.0) == 1.0
    assert _level(points, 7.5) == _level(points, 8.0) == _level(points, 20.0) == pytest.approx(LOW)
    assert LOW < _level(points, 21.0) < 1.0
    assert _level(points, 22.0) == 1.0


def test_silent_takes_the_music_all_the_way_out() -> None:
    assert _level(music.envelope([_stage(0, 25, 8, 20)], "silent"), 12.0) == 0.0


def test_a_stage_without_shots_is_quiet_to_its_end() -> None:
    assert music.quiet_windows([_stage(0, 25, 8, None)]) == ((7.5, 25),)


def test_two_stages_close_together_are_one_quiet_stretch() -> None:
    close = [_stage(0, 21, 5, 20), _stage(21, 40, 22.5, 35, 1)]
    assert music.quiet_windows(close) == ((4.5, 35.5),)
    apart = [_stage(0, 21, 5, 20), _stage(21, 40, 25, 35, 1)]
    assert music.quiet_windows(apart) == ((4.5, 20.5), (24.5, 35.5))


def test_the_curves_points_never_run_backwards() -> None:
    """The nearest two stages that are not joined still leave room for the
    ramp up and the ramp down."""
    gap = music.MIN_GAP_S + 2 * music.DUCK_MARGIN_S
    times = [t for t, _ in music.envelope([_stage(0, 20, 5, 15), _stage(20, 40, 15 + gap, 35, 1)], "low")]
    assert len(times) == 8 and times == sorted(times)


def test_the_music_plays_between_the_intro_and_the_outro_clip() -> None:
    spine = [_card("intro", 0, 4), _stage(4, 20, 8, 15), _card("outro", 20, 26)]
    assert music.music_span(spine) == (4, 20)
    assert music.music_span(spine[1:2]) == (0.0, 20)


# -- tracks ------------------------------------------------------------------


def _run(*args: str) -> str:
    done = subprocess.run(
        ["ffmpeg", "-y", "-hide_banner", "-nostats", *args],
        check=True, capture_output=True, text=True, encoding="utf-8",
    )  # fmt: skip
    return done.stderr


def _tone(path: Path, seconds: float, *, hz: int = 440, db: float = -20.0) -> Path:
    _run("-f", "lavfi", "-i", f"sine=frequency={hz}:duration={seconds}:sample_rate=44100",
         "-af", f"volume={db}dB", str(path))  # fmt: skip
    return path


def _add(path: Path, name: str = "Night Drive") -> music.Track:
    return music.add_track(path, name, ffmpeg_binary="ffmpeg")


@pytest.fixture
def home(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.setenv("SPLITSMITH_HOME", str(tmp_path / "home"))
    return tmp_path


@pytest.mark.integration
@needs_ffmpeg
def test_a_song_is_kept_once_and_can_be_removed(home: Path) -> None:
    song = _tone(home / "song.mp3", 3)
    track = _add(song)
    assert re.fullmatch(r"night-drive-[0-9a-f]{12}", track.id)
    assert track.label == "Night Drive" and track.seconds == pytest.approx(3, abs=0.1)
    assert -50 < track.lufs < -20
    # STREAMINFO's largest block: Safari refuses one over 4096 at 48 kHz.
    head = music.track_path(track.id).read_bytes()[:12]
    assert head[:4] == b"fLaC" and int.from_bytes(head[10:12], "big") <= 4096
    assert _add(song, "Another name") == track, "the same bytes are the same track"
    assert music.list_tracks() == [track]
    music.remove_track(track.id)
    assert music.list_tracks() == [] and list(music.tracks_dir().iterdir()) == []


@pytest.mark.integration
@needs_ffmpeg
def test_what_is_not_music_is_refused_and_leaves_nothing(home: Path) -> None:
    text = home / "notes.mp3"
    text.write_text("not a song", encoding="utf-8")
    silence = home / "silence.wav"
    _run("-f", "lavfi", "-t", "2", "-i", "anullsrc=r=48000:cl=stereo", str(silence))
    with pytest.raises(music.MusicError, match="could not be read"):
        _add(text)
    with pytest.raises(music.MusicError, match="silent"):
        _add(silence)
    assert list(music.tracks_dir().iterdir()) == []


@pytest.mark.integration
@needs_ffmpeg
def test_a_playlist_opens_no_other_file(home: Path) -> None:
    """A "song" that is a playlist of an address must not be fetched."""
    listed = home / "song.m3u8"
    listed.write_text(
        "#EXTM3U\n#EXT-X-TARGETDURATION:3\n#EXTINF:3,\nhttp://127.0.0.1:9/a.ts\n#EXT-X-ENDLIST\n",
        encoding="utf-8",
    )
    with pytest.raises(music.MusicError):
        _add(listed)


@pytest.mark.integration
@needs_ffmpeg
def test_the_same_song_added_twice_at_once_is_one_track(home: Path) -> None:
    from concurrent.futures import ThreadPoolExecutor

    song = _tone(home / "song.wav", 60)
    with ThreadPoolExecutor(4) as pool:
        added = list(pool.map(lambda _: _add(song), range(4)))
    assert music.list_tracks() == [added[0]] and all(t == added[0] for t in added)
    assert len(list(music.tracks_dir().iterdir())) == 2, "no partial left behind"


@pytest.mark.parametrize("bad", ["../../etc/passwd", "x", "a-0123456789ab.flac", "a-0123456789ab\n"])
def test_an_id_that_is_no_track_names_nothing(home: Path, bad: str) -> None:
    with pytest.raises(music.MusicError):
        music.track_path(bad)


# -- the mix -----------------------------------------------------------------


def _pcm(path: Path, hz: int) -> np.ndarray:
    """The level of one tone over time, 0.1 s a step, in dB."""
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", "48000", "-f", "f32le", "-"],
        check=True, capture_output=True,
    ).stdout  # fmt: skip
    pcm = np.frombuffer(raw, dtype=np.float32)
    step = 4800
    pcm = pcm[: len(pcm) // step * step].reshape(-1, step)
    wave = np.exp(-2j * np.pi * hz * np.arange(step) / 48000)
    return 20 * np.log10(np.abs(pcm @ wave) * 2 / step + 1e-9)


def _export(folder: Path, *, clicks: bool = True) -> Path:
    """A 20 s export: a card to 4 s, a stage with its beep at 8 s and its
    last shot at 13 s, full-scale clicks for shots."""
    out = folder / "m.mp4"
    shots = "if(between(t,8,13.01)*lt(mod(t,0.5),0.004),0.99*sin(2*PI*3000*t),0)" if clicks else "0"
    _run("-f", "lavfi", "-i", "color=black:s=160x90:r=30:d=20",
         "-f", "lavfi", "-i", f"aevalsrc='{shots}|{shots}':s=48000:d=20",
         "-c:v", "libx264", "-preset", "ultrafast", "-c:a", "aac", "-shortest", str(out))  # fmt: skip
    write_timeline(timeline_path(out), (_card("title_page", 0, 4), _stage(4, 20, 8, 13)))
    return out


def _video_digest(path: Path) -> str:
    return subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(path), "-map", "0:v", "-c", "copy", "-f", "md5", "-"],
        check=True, capture_output=True, text=True, encoding="utf-8",
    ).stdout  # fmt: skip


@pytest.mark.integration
@needs_ffmpeg
def test_the_mix_ducks_loops_and_holds_its_ceiling(home: Path) -> None:
    track = _add(_tone(home / "song.wav", 6))
    export = _export(home)
    before = _video_digest(export)
    commands: list[list[str]] = []
    dry = home / "dry.mov"

    def keep(cmd: list[str], **kwargs) -> subprocess.CompletedProcess:
        # The last command writes the mix: the same one, before the encoder.
        if "aac" in cmd:
            commands.append(cmd)
            subprocess.run([*("pcm_s24le" if a == "aac" else a for a in cmd[:-1]), str(dry)], **kwargs)
        return subprocess.run(cmd, **kwargs)

    mix_music_in_place(export, MusicBed(track=track.id, start_at=2.0), runner=keep)
    assert len(commands) == 1

    tone = _pcm(export, 440)
    full = tone[60]
    assert tone[110] - full == pytest.approx(-14, abs=1.0), "between the beep and the last shot"
    assert tone[77] - full == pytest.approx(-14, abs=1.0), "already down before the beep"
    assert tone[160] - full == pytest.approx(0, abs=1.0), "back up, and past the song's own end"
    assert tone[198] < full - 10, "fading out"
    limited = music.measure_file(dry, ffmpeg_binary="ffmpeg")
    assert limited.true_peak <= -1.3, "full-scale shots stay under the ceiling"
    # AAC moves the peaks a little, by how much is the encoder's: ffmpeg 6.1
    # adds 0.9 dB here and 9 adds none. The ceiling is there to leave room.
    heard = music.measure_file(export, ffmpeg_binary="ffmpeg")
    assert heard.true_peak < 0.0, "and the file does not clip"
    assert _video_digest(export) == before, "the picture is copied"
    assert [p.name for p in home.glob(".*music*")] == []


@pytest.mark.integration
@needs_ffmpeg
def test_silent_leaves_only_the_shooting(home: Path) -> None:
    track = _add(_tone(home / "song.wav", 30))
    export = _export(home)
    mix_music_in_place(export, MusicBed(track=track.id, during_stages="silent"))
    tone = _pcm(export, 440)
    assert tone[60] - tone[112] > 40


@pytest.mark.integration
@needs_ffmpeg
def test_every_song_comes_in_at_one_level_and_volume_moves_it(home: Path) -> None:
    levels = []
    quiet = _add(_tone(home / "quiet.wav", 30, db=-30), "Quiet")
    loud = _add(_tone(home / "loud.wav", 30, db=0), "Loud")
    for bed in (MusicBed(track=quiet.id), MusicBed(track=loud.id), MusicBed(track=loud.id, volume_db=-6)):
        export = _export(home)
        mix_music_in_place(export, bed)
        tone = _pcm(export, 440)
        clicks = _pcm(export, 3000)
        levels.append(tone[60] - clicks[100])
    assert levels[0] == pytest.approx(levels[1], abs=1.0)
    assert levels[1] - levels[2] == pytest.approx(6, abs=1.5)


@pytest.mark.integration
@needs_ffmpeg
def test_a_mix_that_fails_leaves_the_render(home: Path) -> None:
    export = _export(home)
    whole = export.read_bytes()
    with pytest.raises(DressError, match="no longer here"):
        mix_music_in_place(export, MusicBed(track="gone-0123456789ab"))
    assert export.read_bytes() == whole


@pytest.mark.integration
@needs_ffmpeg
def test_a_long_matchs_curve_is_one_ffmpeg_reads(home: Path) -> None:
    """40 stages: the expression parses, and says what the points say."""
    spine = [_stage(i * 20.0, i * 20.0 + 20, i * 20.0 + 5, i * 20.0 + 12, i) for i in range(40)]
    points = music.envelope(spine, "low")
    curve = music.volume_expression(points)
    assert len(curve) < 12_000, "Windows takes 32 000 characters in all"
    out = home / "curve.wav"
    _run("-f", "lavfi", "-i", "sine=frequency=440:duration=800:sample_rate=48000",
         "-af", f"asetnsamples=n=256:p=0,volume='{curve}':eval=frame", str(out))  # fmt: skip
    tone = _pcm(out, 440)
    for t in (2.0, 8.0, 15.0, 388.0, 395.0, 788.0, 798.0):
        assert tone[int(t * 10)] - tone[20] == pytest.approx(20 * np.log10(_level(points, t + 0.05)), abs=0.3)


@pytest.mark.integration
@needs_ffmpeg
def test_the_looks_sounds_play_in_the_same_pass_and_its_music_gives_way(home: Path) -> None:
    import json

    look = home / "loud"
    (look / "sounds").mkdir(parents=True)
    _tone(look / "sounds" / "hit.wav", 1, hz=1000, db=0)
    _tone(look / "sounds" / "theme.wav", 1, hz=2000, db=0)
    cues = [{"on": "title_page", "play": "hit.wav", "at": 1.0}, {"on": "title_page", "bed": "theme.wav"}]
    (look / "look.json").write_text(json.dumps({"sounds": {"cues": cues}}), encoding="utf-8")
    track = _add(_tone(home / "song.wav", 30))
    export = _export(home)
    result = mix_music_in_place(export, MusicBed(track=track.id), look_root=look)
    assert result.notes == ()
    assert _pcm(export, 1000)[15] > -40
    assert _pcm(export, 2000)[30] < -60


@pytest.mark.integration
@needs_ffmpeg
def test_a_look_sound_that_is_no_sound_never_costs_the_music(home: Path) -> None:
    import json

    look = home / "broken"
    (look / "sounds").mkdir(parents=True)
    (look / "sounds" / "bad.wav").write_text("not audio", encoding="utf-8")
    cues = [{"on": "title_page", "play": "bad.wav"}]
    (look / "look.json").write_text(json.dumps({"sounds": {"cues": cues}}), encoding="utf-8")
    track = _add(_tone(home / "song.wav", 30))
    export = _export(home)
    result = mix_music_in_place(export, MusicBed(track=track.id), look_root=look)
    assert result.notes == ("Look sounds left out: one of them could not be read",)
    assert _pcm(export, 440)[60] > -40
