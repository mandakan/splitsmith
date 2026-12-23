"""Detect the start beep timestamp via bandpass + envelope peak detection.

Strategy:

1. Bandpass to ``[freq_min_hz, freq_max_hz]`` (typical shot-timer beep
   2-5 kHz). Hilbert envelope, smoothed at ``envelope_smoothing_ms``
   (40 ms by default -- wide enough to bridge the natural intra-beep
   wobble, narrow enough to keep the 300-500 ms beep distinct from
   sustained ambient noise).

2. **Adaptive cutoff**: a candidate run must clear ``max(min_amplitude *
   global_peak, noise_floor * noise_factor, min_abs_peak)``. The noise-
   floor leg is what recovers handheld / phone clips where the beep is
   faint in absolute terms but still 10x+ above the median noise floor.
   ``global_peak`` is held in reserve for cases where a gunshot dominates
   the band; ``min_abs_peak`` is a sub-noise sanity floor.

   **Tonal lines** add the candidates the runs miss (``tone_candidates``,
   #949 defect 2): a candidate at every start of a sustained tonal line
   (``beep_tone.tone_lines``) that no run's time is already at. A beep too
   quiet for the cutoff, or one inside another sound's run, still starts a
   line. Over the 328 labelled clips the beep is a candidate on 313 with
   them and on 298 without.
3. **Ranking**: every candidate gets ten timer-agnostic features
   (``beep_features.candidate_features``: silence preference, tonal ratio,
   duration, prominence over the floor, loudness relative to the window,
   spectral flatness and prominence; ``with_tone_line``: whether a tonal
   line starts at its time, how far that stands out and how long it holds).
   By default a logistic regression
   fitted on the labelled corpus (``BeepRankerConfig``, #949) turns them into
   a probability that ranks the candidates, and a confidence head over
   (logit, margin to the best other candidate) gives each one's confidence.
   ``ranker: heuristic`` keeps the earlier hand-written product,
   ``tanh(silence_score / silence_saturation_scale) * tonal_factor *
   dur_factor``, with ``candidate_confidence``:

   * ``silence_score = run_peak / (max envelope in pre-silence window)``.
     IPSC beeps are preceded by ~3 s of "Are you ready / Stand by" + a
     pause; mid-stage transients are not. Higher = quieter pre-roll.
   * ``tonal_score = energy_in_3_kHz_band / energy_in_full_band``,
     in [0, 1]. The IPSC timer emits a near-pure ~3.0-3.3 kHz tone;
     gunshots, steel rings, and RO chatter spread energy across the
     full 2-5 kHz band. ``dur_factor`` ramps 0 -> 1 between
     ``dur_match_min_ms`` and ``dur_match_full_ms``, squared.

   Multiplying hand-picked factors let one of them decide the ranking
   (loudness, until #950 saturated it); learning the combination from the
   corpus took top-1 from 51 % to 84 % out of fold (#949).

4. **Adaptive rise-foot leading edge**: walk backward from the run's peak
   while the envelope stays above ``max(peak * RISE_FOOT_FRAC, noise_floor
   * RISE_FOOT_NOISE_FACTOR)``. The noise-floor lower bound stops the
   walk from sliding into pre-beep noise on faint beeps where 5 % of the
   peak falls below the noise floor.

This shares the "leading edge" definition with shot_detect: peak-relative
when the beep is loud, noise-floor-relative when it isn't, insensitive
to gain / distance / ambient noise, and lands at the visibly audible
start of the rise.

Pure function: takes audio + sample rate + config, returns a BeepDetection. No
file I/O. ``load_audio`` is provided as a thin convenience for callers.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.fft import next_fast_len
from scipy.signal import butter, hilbert, sosfiltfilt

from ..config import BeepCandidate, BeepDetectConfig, BeepDetection, BeepFeatures, BeepRankerConfig
from . import tone as beep_tone
from .features import candidate_features, feature_vector, with_tone_line

# Rise-foot leading-edge parameters. Same definition as shot_detect (the
# burst's own peak is the reference, so detection is insensitive to gain /
# distance / ambient noise). Tied to the smoothed bandpass envelope -- the
# tone's amplitude profile, not the raw oscillation. The noise-floor
# multiplier kicks in when the burst is only marginally above the floor:
# walking back to 5 % of a faint peak otherwise crosses into pre-beep noise.
_RISE_FOOT_FRAC = 0.05
_RISE_FOOT_NOISE_FACTOR = 1.5
# Fine smoothing window applied to the rise-foot envelope only. Just enough
# to suppress single-sample wobble; not so wide that it shifts the onset.
_LEADING_EDGE_SMOOTHING_MS = 10.0
# A tonal line this close to a candidate's time is that candidate's own tone
# (``beep_tone``'s keep distance), and half the width of a line's own band.
_SAME_EVENT_S = 0.04
_LINE_HALF_HZ = 200.0

# Confidence-formula weights. Empirically tuned against the labelled
# calibration suite (issue #220 layer 3): the resulting distribution has
# >=0.7 right ~95 % of the time and 0.5-0.7 sitting around chance, which
# is the gap the HITL queue (#219) needs. Bump these only with paired
# eval-set numbers in the commit; the threshold settings downstream
# rely on the calibration holding.
_CONFIDENCE_TONAL_WEIGHT = 0.45
_CONFIDENCE_DURATION_WEIGHT = 0.30
_CONFIDENCE_SILENCE_WEIGHT = 0.25
# Silence-score saturation point: tanh(silence / SILENCE_SCALE) maps the
# raw ratio to [0, 1]. 5x is "comfortably above pre-roll noise" -- below
# it we're in steel-ring / mag-swap-quiet territory; above it the metric
# is saturated.
_CONFIDENCE_SILENCE_SCALE = 5.0
# Duration normalisation: ramp from 0 at MIN_MS to 1 at FULL_MS. Slightly
# wider than the ranking-side prior so a 250 ms beep still gets ~0.25
# confidence (it would land in HITL, which is the right call).
_CONFIDENCE_DUR_MIN_MS = 200.0
_CONFIDENCE_DUR_FULL_MS = 400.0
# Margin tilt: the runner-up's score is folded in via
# ``mix * (margin_floor + (1 - margin_floor) * margin)``. ``margin = 0``
# (ties with runner-up) leaves only ``margin_floor`` of the quality
# score; ``margin = 1`` (runner-up scores 0) preserves the full quality.
_CONFIDENCE_MARGIN_FLOOR = 0.6


def candidate_confidence(
    *,
    silence_score: float,
    tonal_score: float,
    duration_ms: float,
    score: float,
    runner_up_score: float,
) -> float:
    """Map per-candidate diagnostic features to a calibrated [0, 1].

    The formula is a weighted blend of three quality components --
    tonal purity, duration plausibility, saturating silence preference
    -- multiplied by a margin tilt that demotes the winner when a
    runner-up scores nearly as high. Calibration evidence lives in
    ``tests/fixtures/beep_calibration/baseline.json``; bumping the
    constants without re-checking the eval-set bins is asking for a
    silent regression.

    Pure function: no audio, no I/O. Tests cover the corner shapes
    (peak winner, tied runner-up, sub-min duration, etc.).
    """
    tonal_norm = max(0.0, min(1.0, tonal_score))
    dur_span = max(1.0, _CONFIDENCE_DUR_FULL_MS - _CONFIDENCE_DUR_MIN_MS)
    dur_norm = max(0.0, min(1.0, (duration_ms - _CONFIDENCE_DUR_MIN_MS) / dur_span))
    silence_norm = math.tanh(max(0.0, silence_score) / _CONFIDENCE_SILENCE_SCALE)
    quality = (
        _CONFIDENCE_TONAL_WEIGHT * tonal_norm
        + _CONFIDENCE_DURATION_WEIGHT * dur_norm
        + _CONFIDENCE_SILENCE_WEIGHT * silence_norm
    )
    if score > 0.0:
        margin = max(0.0, min(1.0, 1.0 - runner_up_score / score))
    else:
        margin = 0.0
    margin_factor = _CONFIDENCE_MARGIN_FLOOR + (1.0 - _CONFIDENCE_MARGIN_FLOOR) * margin
    return max(0.0, min(1.0, quality * margin_factor))


class BeepNotFoundError(RuntimeError):
    """No beep candidate met the duration + amplitude criteria."""


def load_audio(path: Path) -> tuple[np.ndarray, int]:
    """Load an audio file and return (mono float32 samples, sample rate)."""
    data, sr = sf.read(path, always_2d=False)
    if data.ndim > 1:
        data = data.mean(axis=1)
    return data.astype(np.float32, copy=False), int(sr)


def _bandpass_envelope(
    audio: np.ndarray, sample_rate: int, lo: float, hi: float, smoothing_ms: float
) -> np.ndarray:
    """4th-order Butterworth bandpass + Hilbert envelope + moving-average smooth."""
    sos = butter(4, [lo, hi], btype="band", fs=sample_rate, output="sos")
    band = sosfiltfilt(sos, audio)
    # The FFT inside ``hilbert`` runs at the buffer's own length unless told
    # otherwise, and a length with a large prime factor (a 28 s clip at
    # 48 kHz: 2^6 * 7 * 3049) is ~8x slower than the next fast one.
    n = len(band)
    env = np.abs(hilbert(band, N=next_fast_len(n))[:n]).astype(np.float32)
    smooth_win = max(1, int(round(sample_rate * smoothing_ms / 1000.0)))
    if smooth_win > 1:
        kernel = np.ones(smooth_win, dtype=np.float32) / smooth_win
        env = np.convolve(env, kernel, mode="same")
    return env


@dataclass(frozen=True)
class _Run:
    """One above-cutoff run that cleared ``min_duration_ms``, with what
    ranking and the onset walk need. Internal to this module and its tests."""

    audio: np.ndarray  # the search-window audio the run indexes into
    start: int
    end: int
    run_peak: float
    noise_floor: float
    global_peak: float
    silence_score: float
    tonal_ratio: float
    score: float
    features: BeepFeatures
    # A tone-line candidate's own time, seconds (``_tone_line_runs``): its
    # line's start, not a rise foot walked back from the run's peak.
    onset_s: float | None = None


@dataclass(frozen=True)
class _Bands:
    """The search window and what every candidate in it is measured on."""

    audio: np.ndarray
    env: np.ndarray  # the search band's envelope, coarse
    tonal_env: np.ndarray  # the tonal band's
    noise_floor: float
    global_peak: float
    cutoff: float


def _candidate_runs(audio: np.ndarray, sample_rate: int, config: BeepDetectConfig) -> list[_Run]:
    """Every scored above-cutoff run in ``audio``'s search window, in time order.

    Raises ``BeepNotFoundError`` when there is none.
    """
    bands = _bands(audio, sample_rate, config)
    runs = _envelope_runs(bands, sample_rate, config)
    if not runs:
        raise _not_found(bands, config)
    return runs


def _not_found(bands: _Bands, config: BeepDetectConfig) -> BeepNotFoundError:
    return BeepNotFoundError(
        f"no beep candidate of >={config.min_duration_ms} ms above "
        f"cutoff {bands.cutoff:.4f} (peak={bands.global_peak:.4f}, "
        f"noise_floor={bands.noise_floor:.4f}) in [{config.freq_min_hz}, "
        f"{config.freq_max_hz}] Hz"
    )


def _bands(audio: np.ndarray, sample_rate: int, config: BeepDetectConfig) -> _Bands:
    """The search window's envelopes, noise floor and cutoff.

    Raises ``BeepNotFoundError`` on an empty window or flat audio.
    """
    if audio.ndim != 1:
        raise ValueError("audio must be 1-D (mono); mix down before calling detect_beep")
    if audio.size == 0:
        raise ValueError("audio is empty")

    # Limit the search to the configured leading window. This prevents mid-
    # stage low-activity moments from out-scoring the real beep on silence
    # preference alone (e.g. a steel ring after a long reload, late in the
    # stage, can have lower pre-window energy than the beep itself).
    if config.search_window_s and config.search_window_s > 0:
        search_hi = min(audio.size, int(round(config.search_window_s * sample_rate)))
        audio = audio[:search_hi]
        if audio.size == 0:
            raise BeepNotFoundError("search window is empty")

    # Two envelopes: coarse (40 ms) for run detection / scoring, fine (10
    # ms) for rise-foot leading-edge timing. The coarse envelope bridges
    # intra-beep dips; the fine envelope keeps the leading-edge sample
    # accurate -- a wide moving-average smear shifts the apparent onset
    # earlier by ~half the smoothing window, which would otherwise blow
    # the ~15 ms tolerance the audit JSONs use.
    # (``env_fine`` is computed by ``detect_beep``, which owns the onset walk.)
    env = _bandpass_envelope(
        audio,
        sample_rate,
        config.freq_min_hz,
        config.freq_max_hz,
        config.envelope_smoothing_ms,
    )
    peak_value = float(env.max())
    if peak_value <= 0.0:
        raise BeepNotFoundError("flat audio: no energy in beep band")

    # Noise floor = median of the smoothed envelope. Robust to gunshots /
    # steel rings (a few high samples don't move the median) and to long
    # quiet leads (most samples are near-silent so median stays small).
    noise_floor = float(np.median(env))

    # Effective cutoff: see ``BeepDetectConfig`` -- three legs, take the max.
    cutoff = max(
        config.min_amplitude * peak_value,
        config.noise_floor_factor * noise_floor,
        config.min_abs_peak,
    )

    # Tonal-quality envelope: same audio, narrower bandpass around the
    # IPSC timer fundamental. We compare run-window energy in this band
    # against the wider band envelope above.
    tonal_env = _bandpass_envelope(
        audio,
        sample_rate,
        config.tonal_band_lo_hz,
        config.tonal_band_hi_hz,
        config.envelope_smoothing_ms,
    )
    return _Bands(
        audio=audio,
        env=env,
        tonal_env=tonal_env,
        noise_floor=noise_floor,
        global_peak=peak_value,
        cutoff=cutoff,
    )


def _envelope_runs(bands: _Bands, sample_rate: int, config: BeepDetectConfig) -> list[_Run]:
    """Every run of the envelope above the cutoff for ``min_duration_ms`` or
    longer, scored, in time order."""
    above = bands.env >= bands.cutoff
    edges = np.diff(above.astype(np.int8), prepend=0, append=0)
    starts = np.flatnonzero(edges == 1)
    ends = np.flatnonzero(edges == -1)  # exclusive
    min_run_samples = int(round(sample_rate * config.min_duration_ms / 1000.0))
    return [
        _scored_run(bands, sample_rate, config, int(s), int(e))
        for s, e in zip(starts, ends, strict=True)
        if (e - s) >= min_run_samples
    ]


def _scored_run(
    bands: _Bands, sample_rate: int, config: BeepDetectConfig, s: int, e: int, onset_s: float | None = None
) -> _Run:
    """``bands.audio[s:e]`` as a candidate: its score and features."""
    audio, env, tonal_env = bands.audio, bands.env, bands.tonal_env
    noise_floor, peak_value = bands.noise_floor, bands.global_peak
    pre_window_samples = int(round(sample_rate * config.silence_window_s))
    pre_skip_samples = int(round(sample_rate * config.silence_pre_skip_s))
    run_peak = float(env[s:e].max())
    # Silence-preference uses the MAX of the pre-window envelope, not
    # its mean. Mean-based scoring let mid-stage candidates beat the
    # real beep when the pre-window happened to span a magazine swap
    # or a brief lull between shots: the lull dragged the mean down
    # even when the window also contained one or two loud transients.
    # Max-based scoring asks "is there anything else loud in recent
    # past?" -- a real beep has a clean pre-roll, so the answer is no.
    #
    # Candidates near t=0 don't have a full pre-window. The metric is
    # undefined for them, so we substitute a neutral 1.0: tonal +
    # duration must do the discrimination instead. Otherwise a
    # truncated-pre-window candidate gets ``peak / noise_floor``,
    # which beats real beeps whose pre-window contains RO chatter.
    pre_hi = max(0, s - pre_skip_samples)
    pre_lo = max(0, pre_hi - pre_window_samples)
    available_pre_s = (pre_hi - pre_lo) / sample_rate
    if available_pre_s < config.min_pre_window_s:
        silence_score = 1.0
    else:
        pre_max = float(env[pre_lo:pre_hi].max())
        pre_max = max(pre_max, noise_floor)
        silence_score = run_peak / (pre_max + 1e-6)

    # Tonal concentration: energy in the IPSC fundamental band over
    # energy in the full search band, computed on the smoothed envelope.
    # Sums over a few hundred ms of run samples are stable; a single-
    # sample peak ratio would be noisy.
    wide_energy = float(np.sum(env[s:e]))
    narrow_energy = float(np.sum(tonal_env[s:e]))
    tonal_ratio = narrow_energy / (wide_energy + 1e-6)
    tonal_ratio = max(0.0, min(1.0, tonal_ratio))

    # Composite score: silence-preference, modulated by tonal quality
    # AND duration-match. tonal_weight=0 + dur_match_weight=0 falls
    # back to legacy silence-only behaviour.
    weight = max(0.0, min(1.0, config.tonal_weight))
    tonal_factor = (1.0 - weight) + weight * tonal_ratio
    # Duration-match factor: ramp from 0 at min_ms to 1 at full_ms,
    # squared to make the penalty bite harder on short transients.
    # A 168 ms shot (typical post-smoothing length) lands at
    # ((168-150)/150)^2 = 0.014; a 340 ms beep at 1.0. The squaring
    # is what actually demotes shots whose pre-window happens to be
    # quiet (magazine-swap lulls etc.) -- silence-preference alone
    # can't tell those from the real beep.
    dur_ms = (e - s) * 1000.0 / sample_rate
    span_ms = max(1.0, config.dur_match_full_ms - config.dur_match_min_ms)
    dur_ratio = max(0.0, min(1.0, (dur_ms - config.dur_match_min_ms) / span_ms))
    dur_weight = max(0.0, min(1.0, config.dur_match_weight))
    dur_factor = (1.0 - dur_weight) + dur_weight * dur_ratio * dur_ratio
    # Saturate silence-preference before combining (issue #949). Raw
    # silence_score is unbounded and loudness-driven; tonal_factor and
    # dur_factor are bounded to [0, 1]. Multiplying an unbounded term by
    # bounded ones lets the loudest candidate win outright -- which is a
    # gunshot, not a beep. tanh() puts all three on comparable footing.
    saturated_silence = math.tanh(silence_score / config.silence_saturation_scale)
    score = saturated_silence * tonal_factor * dur_factor

    return _Run(
        onset_s=onset_s,
        audio=audio,
        start=int(s),
        end=int(e),
        run_peak=run_peak,
        noise_floor=noise_floor,
        global_peak=peak_value,
        silence_score=silence_score,
        tonal_ratio=tonal_ratio,
        score=score,
        features=candidate_features(
            audio,
            sample_rate,
            run_start=int(s),
            run_end=int(e),
            run_peak=run_peak,
            noise_floor=noise_floor,
            global_peak=peak_value,
            silence_score=silence_score,
            tonal_ratio=tonal_ratio,
            band_lo_hz=config.freq_min_hz,
            band_hi_hz=config.freq_max_hz,
        ),
    )


def _timed_lines(bands: _Bands, sample_rate: int) -> list[tuple[beep_tone.ToneLine, float]]:
    """Every tonal line in the search window with its time: the line's start,
    moved onto the sustained rise of the line's own band when that is close
    (``beep_tone.tone_offset_ms``). The spectrogram sees a loud tone some 20
    to 35 ms before it sounds; over the corpus the moved time is within 5 ms
    of the audited beep on 268 of 301 clips, the envelope's own on 270."""
    out = []
    for line in beep_tone.tone_lines(bands.audio, sample_rate):
        time = line.start_s
        off = beep_tone.tone_offset_ms(
            bands.audio, sample_rate, time, (line.hz - _LINE_HALF_HZ, line.hz + _LINE_HALF_HZ)
        )
        if off is not None and abs(off) <= _SAME_EVENT_S * 1000:
            time = max(0.0, time + off / 1000.0)
        out.append((line, time))
    return out


def _line_at(time: float, lines: list[tuple[beep_tone.ToneLine, float]]) -> beep_tone.ToneLine | None:
    """The tonal line that starts at ``time`` (within ``_SAME_EVENT_S`` of its
    start or its moved time), the most prominent when several do."""
    near = [
        line
        for line, moved in lines
        if abs(moved - time) <= _SAME_EVENT_S or abs(line.start_s - time) <= _SAME_EVENT_S
    ]
    return max(near, key=lambda line: line.prominence) if near else None


def _tone_line_runs(
    bands: _Bands,
    sample_rate: int,
    config: BeepDetectConfig,
    lines: list[tuple[beep_tone.ToneLine, float]],
    taken_s: list[float],
) -> list[_Run]:
    """A candidate at every tonal line's start that no time in ``taken_s`` is
    already at, in time order.

    The runs above are cut where a 3 kHz wide band is loud, so they miss a
    timer in three ways (#949 defect 2, #1737): a quiet beep never clears the
    cutoff; a beep that follows a voice or a shot without a gap sits inside
    the other sound's run, whose peak and rise foot are the other sound's;
    and where the level before the beep never falls under the foot, the walk
    back from a run that does start on the beep goes on past it. A line
    starts where the tone does in all three.
    """
    out: list[_Run] = []
    n = len(bands.audio)
    for line, time in lines:
        if line.prominence < config.tone_candidate_min_prominence:
            continue
        if line.duration_s * 1000.0 < config.min_duration_ms:
            continue
        if any(abs(time - t) <= _SAME_EVENT_S for t in taken_s):
            continue
        s = min(n - 1, int(round(time * sample_rate)))
        e = min(n, s + int(round(line.duration_s * sample_rate)))
        if e > s:
            out.append(_scored_run(bands, sample_rate, config, s, e, onset_s=time))
    return out


# Logits are clamped to +/- LOGIT_CLAMP, and a lone candidate's margin is
# measured against an even chance: the trainer's rules
# (scripts/train_beep_ranker.py). Against the clamp a lone candidate led by 10
# and more whatever it was, and the head trusted the one weak candidate of a
# window with no beep in it (PR #1804).
LOGIT_CLAMP = 10.0
LONE_MARGIN_LOGIT = 0.0


def _sigmoid(z: float) -> float:
    if z >= 0.0:
        return 1.0 / (1.0 + math.exp(-z))
    e = math.exp(z)
    return e / (1.0 + e)


def _learned_scores(runs: list[_Run], ranker: BeepRankerConfig) -> list[tuple[float, float]]:
    """(probability, confidence) per run, in ``runs`` order, with the trainer's
    exact arithmetic: the probability of the standardised linear logit ranks
    (unclamped, as ``predict_proba``), and the confidence head reads the logit
    clamped to +/-LOGIT_CLAMP and its margin to the best other run's clamped
    logit (``clip_logits`` / ``margins``)."""
    raw = []
    for run in runs:
        x = feature_vector(run.features)
        raw.append(
            ranker.intercept
            + sum(
                c * (v - m) / s for c, v, m, s in zip(ranker.coef, x, ranker.mean, ranker.scale, strict=True)
            )
        )
    clamped = [max(-LOGIT_CLAMP, min(LOGIT_CLAMP, z)) for z in raw]
    a, b = ranker.head_coef
    out = []
    for i, z in enumerate(clamped):
        others = [o for j, o in enumerate(clamped) if j != i]
        margin = z - (max(others) if others else LONE_MARGIN_LOGIT)
        out.append((_sigmoid(raw[i]), _sigmoid(a * z + b * margin + ranker.head_intercept)))
    return out


def detect_beep(
    audio: np.ndarray,
    sample_rate: int,
    config: BeepDetectConfig,
) -> BeepDetection:
    """Locate the start beep in ``audio`` and return its leading-edge timestamp.

    Raises ``BeepNotFoundError`` if no candidate satisfies the duration/amplitude
    thresholds.
    """
    bands = _bands(audio, sample_rate, config)
    window = bands.audio
    noise_floor = bands.noise_floor
    env_fine = _bandpass_envelope(
        window,
        sample_rate,
        config.freq_min_hz,
        config.freq_max_hz,
        _LEADING_EDGE_SMOOTHING_MS,
    )

    # Every candidate and its time: the envelope's runs at their rise foot
    # (or their tone's start), then the tonal lines none of them is at.
    timed: list[tuple[_Run, float]] = []
    for run in _envelope_runs(bands, sample_rate, config):
        time = _rise_foot_leading_edge(env_fine, run.start, run.end, noise_floor) / sample_rate
        if config.tone_onset:
            onset = beep_tone.tone_onset(window, sample_rate, time)
            if onset is not None:
                time = max(0.0, onset)
        timed.append((run, time))
    lines = _timed_lines(bands, sample_rate)
    if config.tone_candidates:
        for run in _tone_line_runs(bands, sample_rate, config, lines, [t for _r, t in timed]):
            assert run.onset_s is not None
            timed.append((run, run.onset_s))
        timed.sort(key=lambda rt: rt[0].start)
    if not timed:
        raise _not_found(bands, config)
    # A candidate's line features need its time, so they are filled in here.
    timed = [(replace(run, features=with_tone_line(run.features, _line_at(t, lines))), t) for run, t in timed]
    runs = [run for run, _t in timed]
    time_of = {id(run): t for run, t in timed}

    # Score every run, then rank by that score (highest first; a stable sort,
    # so ties keep time order). The rise-foot leading edge is computed for
    # every candidate so the UI can show alternatives without a second pass.
    ranker = config.ranker
    scored: list[tuple[_Run, float, float]]
    if ranker.ranker == "learned":
        scored = [
            (run, prob, conf) for run, (prob, conf) in zip(runs, _learned_scores(runs, ranker), strict=True)
        ]
        ranker_version = ranker.model_version
    else:
        by_score = sorted(runs, key=lambda r: r.score, reverse=True)
        runner_up_score = by_score[1].score if len(by_score) > 1 else 0.0
        # Confidence uses the GLOBAL runner-up's score for every
        # candidate, not the next-lower in the sorted list. The HITL
        # protocol cares about "is the winner clearly better than the
        # next-best alternative?"; a runner-up's own confidence is
        # mostly informational so the UI can colour the chip.
        scored = [
            (
                run,
                run.score,
                candidate_confidence(
                    silence_score=run.silence_score,
                    tonal_score=run.tonal_ratio,
                    duration_ms=(run.end - run.start) * 1000.0 / sample_rate,
                    score=run.score,
                    runner_up_score=runner_up_score,
                ),
            )
            for run in runs
        ]
        ranker_version = "heuristic"

    ranked_models: list[BeepCandidate] = []
    for run, score, confidence in sorted(scored, key=lambda t: t[1], reverse=True):
        time = time_of[id(run)]
        ranked_models.append(
            BeepCandidate(
                time=time,
                score=score,
                peak_amplitude=run.run_peak,
                duration_ms=(run.end - run.start) * 1000.0 / sample_rate,
                silence_score=run.silence_score,
                tonal_score=run.tonal_ratio,
                confidence=confidence,
                features=run.features,
            )
        )

    top_n = config.top_n_candidates if config.top_n_candidates > 0 else 1
    surfaced = ranked_models[:top_n]
    winner = ranked_models[0]
    return BeepDetection(
        time=winner.time,
        peak_amplitude=winner.peak_amplitude,
        duration_ms=winner.duration_ms,
        confidence=winner.confidence,
        candidates=surfaced,
        ranker_version=ranker_version,
    )


def _rise_foot_leading_edge(env: np.ndarray, run_start: int, run_end: int, noise_floor: float) -> int:
    """Rise-foot of the tone: walk backward from the envelope peak (within the
    strong run) while the envelope stays at or above ``max(peak *
    RISE_FOOT_FRAC, noise_floor * RISE_FOOT_NOISE_FACTOR)``. The earliest
    such sample is the foot of the rise.

    The noise-floor lower bound prevents the walk from continuing into
    pre-beep silence on faint beeps where 5 % of the peak falls below the
    median noise floor (e.g. iPhone handheld clips with ~10x SNR).
    """
    if run_end <= run_start:
        return run_start
    peak_offset = int(np.argmax(env[run_start:run_end]))
    peak_idx = run_start + peak_offset
    peak = float(env[peak_idx])
    if peak <= 0.0:
        return run_start
    foot = max(peak * _RISE_FOOT_FRAC, noise_floor * _RISE_FOOT_NOISE_FACTOR)
    i = peak_idx
    while i > 0 and env[i - 1] >= foot:
        i -= 1
    return i
