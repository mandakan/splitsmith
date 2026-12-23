"""Every fixture the beep detector ranks right stays ranked right (#949).

The unit tests in ``test_beep_detect.py`` run synthetic tones in quiet
buffers, where the failure modes of real audio (gunshots louder than the
beep, in-band chatter merging into its run) cannot occur. This runs the
detector over the labeled calibration corpus instead and pins each
fixture that ``baseline.json`` records as correct at top-1.

Only the correct ones are pinned: the whole corpus costs ~220 CPU-seconds,
the pinned set about half. A detector change that fixes a fixture should
regenerate the baseline so the fix is pinned too::

    uv run python scripts/eval_beep_detector.py --track clip \\
        --json tests/fixtures/beep_calibration/baseline.json
"""

from __future__ import annotations

import json
import os
from pathlib import Path

import pytest

from splitsmith.beep.calibration import load_manifest
from splitsmith.beep.detect import detect_beep, load_audio
from splitsmith.config import BeepDetectConfig, BeepRankerConfig

FIXTURES_DIR = Path(__file__).resolve().parent / "fixtures"
CALIBRATION_DIR = FIXTURES_DIR / "beep_calibration"


def _clip_audio(stem: str):
    """The pinned fixture's manifest entry and clip audio. A clip whose audio
    lives in R2 (``audio.lock.json``) rather than git is skipped when it was
    not fetched. Under ``SPLITSMITH_REQUIRE_INTEGRATION=1`` (CI) that skip is a
    failure instead: a pinned case CI never fetches is a case CI never runs,
    and 205 of them went unrun that way once. A clip missing from both still
    fails."""
    entry = next(e for e in load_manifest(CALIBRATION_DIR / "manifest.yaml").fixtures if e.stem == stem)
    clip = FIXTURES_DIR / entry.clip_wav
    lock = json.loads((FIXTURES_DIR / "audio.lock.json").read_text(encoding="utf-8"))
    if not clip.exists() and clip.name in lock.get("files", lock):
        if os.environ.get("SPLITSMITH_REQUIRE_INTEGRATION") == "1":
            pytest.fail(
                f"{stem}: pinned by baseline.json but its clip is not in tests/fixtures/audio.ci.txt, "
                "so CI never runs this case; add the WAV to that list"
            )
        pytest.skip(f"{stem}: audio in R2, not fetched (scripts/fixture_audio.py fetch)")
    return entry, load_audio(clip)


def _pinned() -> list[str]:
    baseline = json.loads((CALIBRATION_DIR / "baseline.json").read_text(encoding="utf-8"))
    return sorted(r["stem"] for r in baseline["results"] if r["track"] == "clip" and r["correct_top1"])


def test_the_baseline_pins_a_meaningful_set() -> None:
    """A baseline regenerated where the clips failed to load pins nothing,
    and every case below would vanish without a failure."""
    assert len(_pinned()) >= 65


@pytest.mark.parametrize("stem", _pinned())
def test_a_fixture_ranked_right_stays_ranked_right(stem: str) -> None:
    entry, (audio, sample_rate) = _clip_audio(stem)

    detected = detect_beep(audio, sample_rate, BeepDetectConfig()).time

    error_ms = (detected - entry.ground_truth_in_clip) * 1000.0
    assert abs(error_ms) <= entry.tolerance_ms, f"{stem}: top-1 is {error_ms:+.1f} ms from the labeled beep"


def _heuristic_results() -> list[dict]:
    baseline = json.loads((CALIBRATION_DIR / "baseline_heuristic.json").read_text(encoding="utf-8"))
    return [r for r in baseline["results"] if r["track"] == "clip"]


def _pinned_heuristic() -> list[str]:
    return sorted(r["stem"] for r in _heuristic_results() if r["correct_top1"])


@pytest.mark.parametrize("stem", _pinned_heuristic()[:5])
def test_the_heuristic_ranker_still_reproduces_today(stem: str) -> None:
    """``ranker: heuristic`` with ``tone_onset: false`` and ``tone_candidates:
    false`` is the escape hatch; it must stay the detector before all three
    (``baseline_heuristic.json``: ``eval_beep_detector.py --track clip --ranker
    heuristic --no-tone-onset --no-tone-candidates``)."""
    entry, (audio, sample_rate) = _clip_audio(stem)
    config = BeepDetectConfig(
        ranker=BeepRankerConfig(ranker="heuristic"), tone_onset=False, tone_candidates=False
    )

    detection = detect_beep(audio, sample_rate, config)

    recorded = next(r for r in _heuristic_results() if r["stem"] == stem)
    assert detection.time == pytest.approx(recorded["detected_time_s"], abs=1e-9)
    # Score and confidence too: a swapped confidence formula or runner-up rule
    # keeps the time and changes these. (The recorded run predates #1237,
    # which moved them by at most 7e-8.)
    assert detection.candidates[0].score == pytest.approx(recorded["detected_score"], abs=1e-6)
    assert detection.confidence == pytest.approx(recorded["detected_confidence"], abs=1e-6)
