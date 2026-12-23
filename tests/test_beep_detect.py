"""Fixture-based tests for beep_detect."""

import json
from pathlib import Path

import numpy as np
import pytest

from splitsmith.beep.calibration import DEFAULT_TOLERANCE_MS
from splitsmith.beep.detect import BeepNotFoundError, detect_beep, load_audio
from splitsmith.config import BeepDetectConfig, BeepRankerConfig


def _load_fixture(fixtures_dir: Path, stem: str) -> tuple[np.ndarray, int, dict]:
    audio, sr = load_audio(fixtures_dir / f"{stem}.wav")
    truth = json.loads((fixtures_dir / f"{stem}.json").read_text(encoding="utf-8"))
    return audio, sr, truth


def test_detect_beep_on_real_recording(fixtures_dir: Path) -> None:
    audio, sr, truth = _load_fixture(fixtures_dir, "beep-test")
    result = detect_beep(audio, sr, BeepDetectConfig())
    tol_s = truth["tolerance_ms"] / 1000.0
    assert result.time == pytest.approx(truth["beep_time"], abs=tol_s), (
        f"detected {result.time:.4f}s, ground truth {truth['beep_time']:.4f}s "
        f"(tolerance {truth['tolerance_ms']} ms)"
    )
    # The Tallmilan timer beep is ~400 ms long; detected duration should be in that ballpark.
    assert 200.0 <= result.duration_ms <= 600.0
    assert result.peak_amplitude > 0.0


def test_detect_beep_raises_on_silence() -> None:
    sr = 48000
    audio = np.zeros(sr * 2, dtype=np.float32)
    with pytest.raises(BeepNotFoundError):
        detect_beep(audio, sr, BeepDetectConfig())


def test_detect_beep_raises_on_no_sustained_tone() -> None:
    sr = 48000
    rng = np.random.default_rng(0)
    audio = (rng.standard_normal(sr * 3) * 0.01).astype(np.float32)
    # Add a very short (10 ms) 3 kHz tone -- shorter than min_duration_ms (150 ms).
    t = np.arange(int(sr * 0.010)) / sr
    audio[sr : sr + t.size] += 0.5 * np.sin(2 * np.pi * 3000 * t).astype(np.float32)
    with pytest.raises(BeepNotFoundError):
        detect_beep(audio, sr, BeepDetectConfig())


def test_detect_beep_synthetic_clean_tone() -> None:
    """Synthetic 300 ms / 3 kHz tone in a quiet 3 s buffer; leading edge should land
    within a few ms of the insertion point."""
    sr = 48000
    rng = np.random.default_rng(42)
    audio = (rng.standard_normal(sr * 3) * 0.001).astype(np.float32)  # very low noise
    insert_at = int(sr * 1.0)
    duration = int(sr * 0.300)
    t = np.arange(duration) / sr
    tone = 0.6 * np.sin(2 * np.pi * 3000 * t).astype(np.float32)
    audio[insert_at : insert_at + duration] += tone

    result = detect_beep(audio, sr, BeepDetectConfig())
    assert result.time == pytest.approx(insert_at / sr, abs=0.015)
    assert 250.0 <= result.duration_ms <= 350.0


def test_detect_beep_returns_ranked_candidates() -> None:
    """Two synthetic beeps in one buffer; candidates should be sorted by
    silence-preference score (descending) and the winner should match
    candidates[0]."""
    sr = 48000
    rng = np.random.default_rng(7)
    audio = (rng.standard_normal(sr * 6) * 0.001).astype(np.float32)

    def _stamp(at_s: float, amp: float, dur_s: float = 0.300) -> None:
        n = int(sr * dur_s)
        t = np.arange(n) / sr
        audio[int(sr * at_s) : int(sr * at_s) + n] += amp * np.sin(2 * np.pi * 3000 * t).astype(np.float32)

    _stamp(1.0, 0.6)  # the "real" beep -- preceded by ~1 s of silence
    _stamp(3.0, 0.4)  # competing transient further into the clip

    result = detect_beep(audio, sr, BeepDetectConfig())
    assert len(result.candidates) >= 2
    # Sorted by score, descending.
    scores = [c.score for c in result.candidates]
    assert scores == sorted(scores, reverse=True)
    # Winner == candidates[0].
    assert result.time == pytest.approx(result.candidates[0].time, abs=1e-9)
    assert result.peak_amplitude == pytest.approx(result.candidates[0].peak_amplitude, abs=1e-9)
    assert result.duration_ms == pytest.approx(result.candidates[0].duration_ms, abs=1e-9)


def test_detect_beep_top_n_zero_returns_only_winner() -> None:
    sr = 48000
    rng = np.random.default_rng(11)
    audio = (rng.standard_normal(sr * 3) * 0.001).astype(np.float32)
    n = int(sr * 0.300)
    t = np.arange(n) / sr
    audio[sr : sr + n] += 0.6 * np.sin(2 * np.pi * 3000 * t).astype(np.float32)

    cfg = BeepDetectConfig(top_n_candidates=0)
    result = detect_beep(audio, sr, cfg)
    assert len(result.candidates) == 1


def test_detect_beep_rejects_2d_input() -> None:
    sr = 48000
    audio = np.zeros((sr, 2), dtype=np.float32)
    with pytest.raises(ValueError, match="1-D"):
        detect_beep(audio, sr, BeepDetectConfig())


def test_detect_beep_rejects_empty() -> None:
    with pytest.raises(ValueError, match="empty"):
        detect_beep(np.array([], dtype=np.float32), 48000, BeepDetectConfig())


def test_detect_beep_recovers_faint_beep_below_legacy_threshold() -> None:
    """Faint tone (peak ~0.03 in [-1, 1]) should still be detected.

    The legacy detector required an absolute envelope peak of 0.04 + a
    fraction of global peak; a real iPhone beep at peak 0.025 fell below
    both and silently failed. The noise-floor-relative cutoff in
    ``BeepDetectConfig`` lets the candidate qualify on SNR, not absolute
    loudness.
    """
    sr = 48000
    rng = np.random.default_rng(13)
    audio = (rng.standard_normal(sr * 6) * 0.001).astype(np.float32)
    insert_at = int(sr * 3.0)
    duration = int(sr * 0.350)
    t = np.arange(duration) / sr
    # Ramp envelope so the beep onset is visibly faint, peak 0.03.
    ramp = np.minimum(np.linspace(0.0, 1.0, duration), 1.0)
    tone = 0.03 * ramp * np.sin(2 * np.pi * 2700 * t).astype(np.float32)
    audio[insert_at : insert_at + duration] += tone

    result = detect_beep(audio, sr, BeepDetectConfig())
    assert result.time == pytest.approx(insert_at / sr, abs=0.030)
    assert result.peak_amplitude < 0.04, "test must exercise the sub-legacy-threshold path"


def test_detect_beep_demotes_short_transient_in_favor_of_sustained_tone() -> None:
    """A 150 ms shot-shaped transient should not outrank a 350 ms tone.

    Real-world failure mode: stage shots have brief quiet pre-windows
    (between mag swaps) and bandpass envelope > 0.05, so silence-
    preference can crown them over the actual beep. The duration prior
    + tonal scoring is what keeps the real beep on top.
    """
    sr = 48000
    rng = np.random.default_rng(31)
    audio = (rng.standard_normal(sr * 8) * 0.001).astype(np.float32)

    # Pure tone (the "beep") at t=2 s, 350 ms, modest amplitude.
    beep_at = int(sr * 2.0)
    beep_dur = int(sr * 0.350)
    bt = np.arange(beep_dur) / sr
    audio[beep_at : beep_at + beep_dur] += 0.08 * np.sin(2 * np.pi * 2700 * bt).astype(np.float32)

    # Broadband short transient (the "shot") at t=5 s, 150 ms, slightly
    # louder than the beep -- preceded by 1.5 s of total silence so its
    # silence-preference score blows up under the legacy detector.
    shot_at = int(sr * 5.0)
    shot_dur = int(sr * 0.150)
    audio[shot_at : shot_at + shot_dur] += (rng.standard_normal(shot_dur) * 0.10).astype(np.float32)

    result = detect_beep(audio, sr, BeepDetectConfig())
    # Top-1 must be the real beep, not the shot.
    assert result.time == pytest.approx(beep_at / sr, abs=0.030)


def test_detect_beep_handles_truncated_pre_window_without_blowup() -> None:
    """Candidates near t=0 must not get a degenerate silence score.

    Without the ``min_pre_window_s`` clamp, a transient that fires
    at t=0.02 s gets ``peak / 0`` -- effectively infinity -- and beats
    the actual beep. The detector's neutral-fallback rule is what
    prevents this.
    """
    sr = 48000
    rng = np.random.default_rng(57)
    audio = (rng.standard_normal(sr * 6) * 0.001).astype(np.float32)

    # Edge transient at t=0.02 s, 250 ms tone
    edge_at = int(sr * 0.02)
    edge_dur = int(sr * 0.250)
    et = np.arange(edge_dur) / sr
    audio[edge_at : edge_at + edge_dur] += 0.04 * np.sin(2 * np.pi * 2700 * et).astype(np.float32)

    # Real beep at t=3 s, 400 ms tone (longer + louder = should win)
    beep_at = int(sr * 3.0)
    beep_dur = int(sr * 0.400)
    bt = np.arange(beep_dur) / sr
    audio[beep_at : beep_at + beep_dur] += 0.06 * np.sin(2 * np.pi * 2700 * bt).astype(np.float32)

    result = detect_beep(audio, sr, BeepDetectConfig())
    assert result.time == pytest.approx(beep_at / sr, abs=0.030)


def test_detect_beep_emits_silence_and_tonal_diagnostic_scores() -> None:
    """Layer-3 (HITL / confidence) needs the underlying score components."""
    sr = 48000
    rng = np.random.default_rng(101)
    audio = (rng.standard_normal(sr * 4) * 0.001).astype(np.float32)
    n = int(sr * 0.350)
    t = np.arange(n) / sr
    audio[sr : sr + n] += 0.1 * np.sin(2 * np.pi * 2700 * t).astype(np.float32)

    result = detect_beep(audio, sr, BeepDetectConfig())
    assert result.candidates
    winner = result.candidates[0]
    assert winner.silence_score > 0.0
    assert 0.0 <= winner.tonal_score <= 1.0
    # Pure tone should land near tonal_score 1.0 (energy concentrated in
    # the IPSC band).
    assert winner.tonal_score > 0.8


def test_candidate_confidence_high_for_perfect_winner() -> None:
    """Pure-tone winner with no contender should land in the auto-trust band.

    Anchors the calibration evidence: if this drops below 0.7 a layer-2
    detector tweak skewed the formula and the HITL gate (#219) needs
    re-tuning.
    """
    from splitsmith.beep.detect import candidate_confidence

    conf = candidate_confidence(
        silence_score=20.0,
        tonal_score=1.0,
        duration_ms=400.0,
        score=10.0,
        runner_up_score=0.0,
    )
    assert conf >= 0.95


def test_candidate_confidence_drops_when_runner_up_ties() -> None:
    """A near-tie with the runner-up demotes the winner into HITL territory."""
    from splitsmith.beep.detect import candidate_confidence

    conf = candidate_confidence(
        silence_score=20.0,
        tonal_score=1.0,
        duration_ms=400.0,
        score=10.0,
        runner_up_score=10.0,  # tie -> margin = 0
    )
    # Margin tilt should still leave some quality signal but well below
    # the auto-trust threshold (#219 default 0.6).
    assert 0.5 <= conf <= 0.65


def test_candidate_confidence_low_for_short_broadband_transient() -> None:
    """Gunshot-shaped runs should land below the HITL threshold."""
    from splitsmith.beep.detect import candidate_confidence

    conf = candidate_confidence(
        silence_score=2.0,
        tonal_score=0.4,
        duration_ms=160.0,
        score=1.0,
        runner_up_score=0.5,
    )
    assert conf < 0.4


def test_candidate_confidence_clamps_to_unit_interval() -> None:
    from splitsmith.beep.detect import candidate_confidence

    # Absurdly high silence + perfect tonal + ideal duration shouldn't
    # exceed 1.0; negative inputs shouldn't go below 0.0.
    high = candidate_confidence(
        silence_score=10_000.0,
        tonal_score=1.0,
        duration_ms=10_000.0,
        score=1.0,
        runner_up_score=0.0,
    )
    low = candidate_confidence(
        silence_score=-5.0,
        tonal_score=-0.5,
        duration_ms=10.0,
        score=0.0,
        runner_up_score=0.0,
    )
    assert 0.0 <= high <= 1.0
    assert low == 0.0


def test_detect_beep_populates_confidence_on_winner_and_detection() -> None:
    """End-to-end: ``BeepDetection.confidence`` mirrors candidates[0].confidence."""
    sr = 48000
    rng = np.random.default_rng(202)
    audio = (rng.standard_normal(sr * 4) * 0.001).astype(np.float32)
    n = int(sr * 0.400)
    t = np.arange(n) / sr
    audio[sr : sr + n] += 0.15 * np.sin(2 * np.pi * 2700 * t).astype(np.float32)

    result = detect_beep(audio, sr, BeepDetectConfig())
    assert 0.0 <= result.confidence <= 1.0
    assert result.confidence == pytest.approx(result.candidates[0].confidence, abs=1e-9)
    # Synthetic clean tone with no contender -- expect auto-trust band.
    assert result.confidence >= 0.7


# Fixtures where an unsaturated silence-preference term let a mid-stage gunshot
# outrank the real beep (issue #949). Each one is a real recording whose winner
# moved from a shot 2-18 s into the stage back onto the beep once the ranking
# stopped multiplying a bounded tonal factor by an unbounded loudness one.
# These fail against the pre-#949 scoring; that is the point of them.
_SATURATION_REGRESSION_STEMS = [
    "stage-shots-bofors-bombardment-2026-stage5-s0fe3d797",
    "stage-shots-bofors-bombardment-2026-stage6-s36ed6e4e",
    "stage-shots-bofors-bombardment-2026-stage8-s0fe3d797",
    "stage-shots-bofors-bombardment-2026-stage8-s36ed6e4e",
    "stage-shots-hfo-masters-2026-stage10-s97dcec94",
    "stage-shots-hfo-masters-2026-stage12-s36ed6e4e",
    "stage-shots-vads-easter-shoot-gotta-go-fast-stage2-s0fe3d797",
    "stage-shots-vads-easter-shoot-gotta-go-fast-stage2-s36ed6e4e",
]


@pytest.mark.parametrize("ranker", ["learned", "heuristic"])
@pytest.mark.parametrize("stem", _SATURATION_REGRESSION_STEMS)
def test_loud_transient_does_not_outrank_the_beep(fixtures_dir: Path, stem: str, ranker: str) -> None:
    """A gunshot is louder than a beep; loudness must not decide the ranking."""
    audio, sr, truth = _load_fixture(fixtures_dir, stem)
    result = detect_beep(audio, sr, BeepDetectConfig(ranker=BeepRankerConfig(ranker=ranker)))
    # Promoted stage fixtures carry no ``tolerance_ms`` of their own -- the
    # calibration suite's default is what the eval harness scores them by.
    tol_s = DEFAULT_TOLERANCE_MS / 1000.0
    assert result.time == pytest.approx(truth["beep_time"], abs=tol_s), (
        f"{stem}: detected {result.time:.4f}s, ground truth {truth['beep_time']:.4f}s "
        f"(tolerance {DEFAULT_TOLERANCE_MS} ms)"
    )


def test_silence_saturation_bounds_the_ranking_term(fixtures_dir: Path) -> None:
    """The composite score must stay bounded however loud the winner is.

    Guards the mechanism rather than one fixture's outcome: pre-#949 ``score``
    was ``silence_score * ...`` and ran into the hundreds, so nothing the tonal
    or duration factors did could overcome a loud enough transient.
    """
    # The saturated product is the heuristic ranker's score (#949 replaced it
    # as the default with the learned ranker); pin it on that path.
    audio, sr, _ = _load_fixture(fixtures_dir, "stage-shots-hfo-masters-2026-stage10-s97dcec94")
    result = detect_beep(audio, sr, BeepDetectConfig(ranker=BeepRankerConfig(ranker="heuristic")))
    assert result.candidates, "expected ranked candidates"
    for c in result.candidates:
        assert 0.0 <= c.score < 1.0, f"score {c.score} outside [0, 1) -- saturation not applied"
    # A raw silence_score well above the saturation scale is what used to blow
    # the product up; confirm at least one candidate is in that regime.
    assert max(c.silence_score for c in result.candidates) > BeepDetectConfig().silence_saturation_scale


def _tone_at(seconds: float, sr: int, start: float, amplitude: float, hz: float = 2800.0) -> np.ndarray:
    t = np.arange(int(seconds * sr)) / sr
    out = np.zeros_like(t, dtype=np.float32)
    on = (t >= start) & (t < start + 0.4)
    out[on] = amplitude * np.sin(2 * np.pi * hz * t[on])
    return out


def test_a_beep_that_follows_a_voice_without_a_gap_is_a_candidate() -> None:
    """#949 defect 2: hiss runs straight into the tone, so the two are one
    loud run whose rise foot is the hiss's. The tone's own line still starts
    at the tone."""
    sr = 48000
    rng = np.random.default_rng(3)
    audio = _tone_at(4.0, sr, 2.0, 0.5)
    audio[int(1.4 * sr) : int(2.0 * sr)] += 0.2 * rng.standard_normal(int(0.6 * sr)).astype(np.float32)
    audio += 0.001 * rng.standard_normal(audio.size).astype(np.float32)

    with_lines = detect_beep(audio, sr, BeepDetectConfig(top_n_candidates=50))
    assert min(abs(c.time - 2.0) for c in with_lines.candidates) < 0.015
    assert with_lines.time == pytest.approx(2.0, abs=0.015)

    runs_only = detect_beep(audio, sr, BeepDetectConfig(top_n_candidates=50, tone_candidates=False))
    assert min(abs(c.time - 2.0) for c in runs_only.candidates) > 0.1


def test_a_beep_too_quiet_for_the_cutoff_is_a_candidate() -> None:
    """#1737: steady noise sets the cutoff above the tone's level, so no run
    forms ("no beep candidate of >=150 ms above cutoff"). The tone still
    stands over its neighbouring frequencies."""
    sr = 48000
    rng = np.random.default_rng(4)
    audio = _tone_at(4.0, sr, 2.0, 0.03) + 0.02 * rng.standard_normal(4 * sr).astype(np.float32)

    with pytest.raises(BeepNotFoundError):
        detect_beep(audio, sr, BeepDetectConfig(tone_candidates=False))
    found = detect_beep(audio, sr, BeepDetectConfig())
    assert found.time == pytest.approx(2.0, abs=0.015)


def test_a_candidate_on_a_tone_carries_its_line_and_one_on_a_click_none() -> None:
    sr = 48000
    rng = np.random.default_rng(5)
    audio = _tone_at(4.0, sr, 2.0, 0.5) + 0.001 * rng.standard_normal(4 * sr).astype(np.float32)
    n = int(0.3 * sr)
    audio[int(3.0 * sr) : int(3.0 * sr) + n] += 0.5 * rng.standard_normal(n).astype(np.float32)
    by_time = {
        round(c.time): c.features
        for c in detect_beep(audio, sr, BeepDetectConfig(top_n_candidates=50)).candidates
    }
    assert by_time[2] is not None and by_time[2].tone_line == 1.0
    assert by_time[2].log_line_prominence > 3 and by_time[2].line_duration_s == pytest.approx(0.4, abs=0.1)
    assert by_time[3] is not None and by_time[3].tone_line == 0.0


def test_a_tonal_line_shorter_than_the_shortest_run_is_no_candidate() -> None:
    from splitsmith.beep import detect as beep_detect
    from splitsmith.beep.tone import ToneLine

    sr = 48000
    rng = np.random.default_rng(6)
    audio = _tone_at(4.0, sr, 2.0, 0.5) + 0.001 * rng.standard_normal(4 * sr).astype(np.float32)
    config = BeepDetectConfig()
    bands = beep_detect._bands(audio, sr, config)

    def runs(duration_s: float) -> list:
        line = ToneLine(start_s=2.0, hz=2800.0, duration_s=duration_s, prominence=50.0)
        return beep_detect._tone_line_runs(bands, sr, config, [(line, 2.0)], [])

    assert len(runs(0.30)) == 1
    assert runs(0.12) == []  # under min_duration_ms (150)
