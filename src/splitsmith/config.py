"""Pydantic models for configuration and pipeline data structures."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from .access import AccessConfig

# ---------------------------------------------------------------------------
# Pipeline data structures
# ---------------------------------------------------------------------------


class StageRounds(BaseModel):
    """Round count + target breakdown for a stage.

    Drives the ensemble's adaptive Voter C and apriori boost (issue #103
    + #143 follow-up): ``expected`` is the canonical "expected number of
    shots on this stage" used to pick top-(K+slack) and to lift the
    top-K candidates over the consensus line. ``paper_targets`` and
    ``steel_targets`` are passive metadata for now -- surfaced in the
    audit JSON for downstream stratified eval.

    Sourced from SSI Scoreboard's ``min_rounds`` / ``paper_targets`` /
    ``steel_targets`` per stage; populated by the project's scoreboard
    import path.
    """

    expected: int | None = Field(
        default=None,
        description="Required round count from the stage card (SSI ``min_rounds``).",
    )
    paper_targets: int | None = Field(default=None, description="Paper-target count.")
    steel_targets: int | None = Field(default=None, description="Steel-target count.")


class StageData(BaseModel):
    stage_number: int
    stage_name: str
    time_seconds: float
    scorecard_updated_at: datetime
    stage_rounds: StageRounds | None = None


IntervalClass = Literal[
    "first_shot",
    "split",
    "transition",
    "movement",
    "reload",
    "activation",
]

IntervalClassSource = Literal["auto", "manual"]

# Stage events (spec 2026-10-08): regions on the stage timeline, one lane
# per kind. Independent of shots -- a movement may span several shots,
# which the per-gap ``interval_class`` cannot say. A draw (spec
# 2026-10-17) is the hands starting the draw to the first shot, one per
# stage, and may overlap a movement (a draw on the move).
EventKind = Literal["draw", "movement", "reload", "activation"]


class StageEvent(BaseModel):
    """One region on the stage timeline, in seconds from the beep.

    A reload's handles mean hand off the grip -> gun back on target (the
    full manipulation cost), not the mechanical magazine change. Ids are
    ``evt-<n>`` and never reused within a stage (the ``cand-<n>`` rule).

    The stored shape ignores unknown keys: the desktop app and the CLI share
    ``~/.splitsmith``, so a doc a newer version wrote must still load on an
    older one. The events PUT's request model forbids them instead.
    """

    model_config = ConfigDict(extra="ignore")

    id: str
    kind: EventKind
    start: float = Field(ge=0.0)
    end: float
    source: IntervalClassSource
    note: str | None = None

    @model_validator(mode="after")
    def _end_after_start(self) -> StageEvent:
        if self.end <= self.start:
            raise ValueError(f"event {self.id}: end ({self.end}) must be after start ({self.start})")
        return self


class Shot(BaseModel):
    shot_number: int
    time_absolute: float
    time_from_beep: float
    split: float
    peak_amplitude: float
    confidence: float = Field(ge=0.0, le=1.0)
    notes: str = ""
    # The detector's scoring time: where the ensemble's features are measured
    # (the candidate's original leading-edge walk). ``time_absolute`` is the
    # shot time (the rise foot, docs/METHODOLOGY.md). Internal to detection:
    # never serialized, ``None`` on shots that did not come from the detector.
    feature_time: float | None = Field(default=None, exclude=True)

    # Coaching annotations (issue #159). All optional so old audit JSONs
    # load unchanged; the Coach page populates them on first open via the
    # auto-classifier (#160). interval_class_source is required whenever
    # interval_class is set, so we can preserve manual overrides across
    # re-classification.
    interval_class: IntervalClass | None = None
    interval_class_source: IntervalClassSource | None = None
    improvement_flag: bool = False
    # The shot repaired an earlier hit (``coach.FIELD_MAKEUP``). Its gap is
    # the cost of the repair, so no split statistic reads it.
    makeup: bool = False
    coaching_note: str | None = None

    @property
    def scoring_time(self) -> float:
        """Where the ensemble measures this candidate's features."""
        return self.feature_time if self.feature_time is not None else self.time_absolute

    @model_validator(mode="after")
    def _coach_annotations_consistent(self) -> Shot:
        if self.interval_class is not None and self.interval_class_source is None:
            raise ValueError("interval_class_source must be set when interval_class is set")
        if self.interval_class is None and self.interval_class_source is not None:
            raise ValueError("interval_class_source must be unset when interval_class is unset")
        return self


class StageAnalysis(BaseModel):
    stage: StageData
    video_path: Path
    beep_time: float
    shots: list[Shot]
    anomalies: list[str] = Field(default_factory=list)


class BeepFeatures(BaseModel):
    """Ranker inputs for one beep candidate (#949, spec 2026-10-06).

    Computed by :func:`splitsmith.beep.features.candidate_features`, the one
    implementation both ``detect_beep`` and the ranker's trainer use.
    Timer-agnostic (no tone frequency, no position in the window) and
    unchanged by recording gain.
    """

    log_silence: float
    tonal_ratio: float
    duration_ms: float
    log_peak_over_floor: float
    peak_over_global: float
    spectral_flatness: float
    log_spectral_prominence: float
    # The tonal line starting at the candidate's time
    # (``beep.features.with_tone_line``): 1 when there is one, the log of how
    # far it stands over its neighbouring frequencies, and how long it holds,
    # seconds. All 0 with no line, and on candidates stored before these.
    tone_line: float = 0.0
    log_line_prominence: float = 0.0
    line_duration_s: float = 0.0


class BeepCandidate(BaseModel):
    """One ranked beep candidate from ``beep_detect``.

    Surfaced to the production UI so the user can pick a different candidate
    when the auto-winner is wrong (issue #22). Fields:

    * ``score`` -- what ranks the candidates. With the learned ranker (the
      default, ``BeepRankerConfig``) it is the ranker's probability that this
      run is the beep; with ``ranker: heuristic`` it is
      ``tanh(silence / silence_saturation_scale) * tonal_factor * dur_factor``.
      Comparable only within one detection run.
    * ``silence_score`` -- raw silence-preference component, kept for
      diagnostics.
    * ``tonal_score`` -- raw tonal-concentration ratio in [0, 1]: fraction
      of the run's bandpassed energy that falls inside the IPSC timer
      fundamental band. ~1.0 for a pure tone, << 1.0 for gunshots / steel.
    * ``confidence`` -- calibrated probability in [0, 1] that this candidate
      is the real beep: the ranker's confidence head over (its logit, its
      margin to the best other candidate). Auto-trust and the review queue
      threshold on it (``AutomationConfig.beep_low_confidence_threshold``).
      Current per-bin precision is in
      ``tests/fixtures/beep_calibration/ranker_report.json``; re-measure
      there before quoting a number.
    * ``features`` -- the ranker's inputs (:class:`BeepFeatures`); ``None``
      on candidates stored before #949.
    """

    time: float
    score: float
    peak_amplitude: float
    duration_ms: float
    silence_score: float = 0.0
    tonal_score: float = 0.0
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)
    features: BeepFeatures | None = None


class BeepDetection(BaseModel):
    """Result of running beep_detect on a clip; carries diagnostics for the audit report.

    ``candidates`` holds the top-N silence-preference-ranked candidates with
    ``candidates[0]`` matching ``time``/``peak_amplitude``/``duration_ms``.
    The list is empty for callers that don't request alternatives (kept
    optional for backwards compatibility with on-disk audit JSON).
    ``confidence`` mirrors the winning candidate's confidence so callers
    that don't surface the candidate list still get the threshold value.
    """

    time: float
    peak_amplitude: float
    duration_ms: float
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)
    candidates: list[BeepCandidate] = Field(default_factory=list)
    # ``BeepRankerConfig.model_version`` of the ranker that chose ``time``, or
    # ``"heuristic"``; ``None`` on detections stored before #949.
    ranker_version: str | None = None


class TrimResult(BaseModel):
    """Result of trim_video: the output path and the absolute seconds-into-source window."""

    output_path: Path
    start_time: float
    end_time: float

    @property
    def duration(self) -> float:
        return self.end_time - self.start_time


class CsvShot(BaseModel):
    """A row of the splits CSV. ``time_from_start`` is seconds from the beep."""

    shot_number: int
    time_from_start: float
    split: float
    peak_amplitude: float
    confidence: float = Field(ge=0.0, le=1.0)
    notes: str = ""


class ReportFiles(BaseModel):
    """Paths to the per-stage output artefacts referenced in the report's footer."""

    video: Path | None = None
    csv: Path | None = None
    fcpxml: Path | None = None


class VideoMetadata(BaseModel):
    """Subset of ffprobe output needed to author an FCPXML at the source frame rate."""

    width: int
    height: int
    duration_seconds: float
    frame_rate_num: int  # e.g. 30000 for 29.97
    frame_rate_den: int  # e.g. 1001 for 29.97


class VideoStageMatch(BaseModel):
    """A confidently-matched stage and the clips of its one run.

    ``video_path`` is the earliest-starting clip; ``additional_video_paths``
    are the other cameras on the same run (a head cam plus a club mate's
    phone), earliest first. The matcher does not pick a primary: it knows
    timestamps, not mounts.
    """

    stage_number: int
    video_path: Path
    video_timestamp: datetime
    additional_video_paths: list[Path] = Field(default_factory=list)


class VideoMatchResult(BaseModel):
    """Outcome of match_videos_to_stages: confident matches plus what couldn't be resolved."""

    matches: list[VideoStageMatch] = Field(default_factory=list)
    ambiguous_stages: dict[int, list[Path]] = Field(default_factory=dict)
    orphan_videos: list[Path] = Field(default_factory=list)
    unmatched_stages: list[int] = Field(default_factory=list)


# ---------------------------------------------------------------------------
# Configuration models (tunable; YAML-overridable)
# ---------------------------------------------------------------------------


class BeepRankerConfig(BaseModel):
    """The learned beep-candidate ranker (#949, spec 2026-10-06).

    A logistic regression over :class:`BeepFeatures` ranks a stage's beep
    candidates, and a confidence head over (the candidate's logit, its margin
    to the best other candidate's logit) answers "is this the beep?". Both are
    the trainer's final fit, pasted from
    ``tests/fixtures/beep_calibration/ranker_report.json`` (``models.lr.final_fit``);
    ``tests/test_beep_ranker_config.py`` fails if they drift. Retrain with
    ``uv run python scripts/train_beep_ranker.py`` and paste the new values.

    ``ranker: "heuristic"`` restores the hand-written score and confidence
    (``tanh(silence) * tonal * duration``, ``candidate_confidence``).
    """

    ranker: Literal["learned", "heuristic"] = "learned"
    model_version: str = "beep-ranker-lr-3e625225"
    features: tuple[str, ...] = (
        "log_silence",
        "tonal_ratio",
        "duration_ms",
        "log_peak_over_floor",
        "peak_over_global",
        "spectral_flatness",
        "log_spectral_prominence",
        "tone_line",
        "log_line_prominence",
        "line_duration_s",
    )
    mean: tuple[float, ...] = (
        0.44255569,
        0.77485906,
        291.02544702,
        3.57848146,
        0.50308229,
        0.29742441,
        5.41838552,
        0.34834437,
        1.1471413,
        0.14075258,
    )
    scale: tuple[float, ...] = (
        1.40238645,
        0.11404584,
        145.5383393,
        1.12758799,
        0.29607346,
        0.19278284,
        3.74776579,
        0.47644577,
        1.71880962,
        0.22321142,
    )
    coef: tuple[float, ...] = (
        0.25908516,
        0.79107266,
        0.1033004,
        -0.09828998,
        0.19736144,
        2.61583516,
        3.85436968,
        -0.48090175,
        1.10376145,
        1.17426403,
    )
    intercept: float = -3.61758573
    head_coef: tuple[float, float] = (0.63637194, 0.63953333)
    head_intercept: float = -4.12522595

    @model_validator(mode="after")
    def _shapes_match_the_features(self) -> BeepRankerConfig:
        expected = tuple(BeepFeatures.model_fields)
        if self.features != expected:
            raise ValueError(
                f"features must be {expected} in that order, got {self.features}. A ranker block "
                "copied into a config file from an earlier version no longer fits: remove it to use "
                "the shipped ranker."
            )
        for name in ("mean", "scale", "coef"):
            if len(getattr(self, name)) != len(expected):
                raise ValueError(f"{name} has {len(getattr(self, name))} values for {len(expected)} features")
        return self


class BeepDetectConfig(BaseModel):
    freq_min_hz: int = 2000
    freq_max_hz: int = 5000
    min_duration_ms: int = 150
    # Cutoff is ``max(min_amplitude * global_peak, noise_floor * noise_factor,
    # min_abs_peak)``. Each leg defends a different failure mode:
    #
    # * ``min_amplitude * global_peak`` -- on recordings where a gunshot sets
    #   the global peak, this floor is high and effectively unused (gunshots
    #   sit in the same 2-5 kHz band). Kept low (0.05) for that case.
    # * ``noise_floor * noise_factor`` -- recovers handheld / phone clips
    #   where the beep is faint (envelope ~0.01-0.05) but still well above
    #   the median noise floor. The dominant gating leg in practice.
    # * ``min_abs_peak`` -- belt-and-braces against pathological clips with
    #   sub-noise envelopes (e.g. a thumb over the mic). Set very low so it
    #   doesn't crowd out faint real beeps.
    min_amplitude: float = 0.05
    min_abs_peak: float = 0.005
    # Cutoff = max(..., noise_floor * noise_factor). 5x is empirically the
    # crossover between "always finds the beep" and "starts admitting low-SNR
    # ambient transients" on the labelled fixture set. Real beeps clear this
    # by 10x+ comfortably.
    noise_floor_factor: float = 5.0
    # Hilbert-envelope smoothing window. The IPSC tone is sustained ~300-500
    # ms but its envelope wobbles (carrier intermodulation, mic AGC pump);
    # 40 ms smoothing bridges the natural intra-beep dips so a single run
    # spans the whole tone. 10 ms (the previous default) fragmented faint
    # beeps into 100-150 ms shards that fell below ``min_duration_ms``.
    envelope_smoothing_ms: float = 40.0
    # Silence-preference scoring: an IPSC beep is preceded by ~3 s of "Are you
    # ready / Stand by", then a brief pause. A steel ring or shot during the
    # stage is NOT. We score each candidate by run_peak / (mean envelope in
    # [start - silence_window_s, start - silence_pre_skip_s] + eps) and pick
    # the highest score. ``silence_pre_skip_s`` skips the immediate ramp-up
    # so the metric isn't polluted by the beep's own envelope leakage.
    silence_window_s: float = 1.5
    silence_pre_skip_s: float = 0.2
    # Minimum amount of available pre-window (after the skip) for
    # silence-preference scoring to be meaningful. Below this, silence_
    # score falls back to the neutral 1.0 -- a candidate at t=0.05 s
    # otherwise gets a degenerate ``peak / noise_floor`` score that
    # beats real beeps whose pre-window contains "Are you ready / Stand
    # by" chatter. 0.2 s is well below the headcam minimum (0.3 s
    # available at the canonical 0.5 s pre-trim) so it doesn't disable
    # the metric on the trivially-trimmed case.
    min_pre_window_s: float = 0.2
    # Tonal-quality scoring: the IPSC timer emits a near-pure tone whose
    # exact frequency varies by manufacturer (Pact, Pocket Pro, CED, Tallmi-
    # lan etc.) -- empirical fundamentals on the labelled fixture set span
    # 2.3-3.2 kHz. Gunshots, steel rings, and RO chatter spread energy
    # across the full 2-5 kHz band. We measure energy concentration in
    # [tonal_band_lo_hz, tonal_band_hi_hz] vs the wider
    # [freq_min_hz, freq_max_hz] band and tilt the silence-preference score
    # by the ratio. ``tonal_weight`` (in [0, 1]) sets how strongly this
    # tilts ranking; 1.0 = full weight, 0.0 = legacy silence-only. Empiri-
    # cally 0.5 is the sweet spot: enough tilt to demote broadband shots
    # without throwing out real beeps that sit at the band edges.
    tonal_band_lo_hz: int = 2200
    tonal_band_hi_hz: int = 3500
    tonal_weight: float = 0.7
    # Duration-prior scoring: IPSC timer beeps run 300-500 ms; gunshots and
    # steel rings post-smoothing land at 100-200 ms. The duration factor
    # ramps linearly from 0 at ``dur_match_min_ms`` to 1 at
    # ``dur_match_full_ms`` and is multiplied into the composite score.
    # Demotes short transients without rejecting them outright -- a borderline
    # candidate can still surface in top-N for HITL review.
    dur_match_min_ms: float = 150.0
    dur_match_full_ms: float = 300.0
    dur_match_weight: float = 1.0
    # Silence-preference saturation (issue #949). ``silence_score`` is
    # ``run_peak / pre_window_max`` -- unbounded, and it scales with absolute
    # loudness, while the tonal and duration factors it multiplies are both
    # bounded to [0, 1]. Unsaturated, the loudest candidate wins regardless of
    # tonal evidence: gunshots outscore beeps by up to 42x on silence alone
    # while the beep holds a tonal_score of 1.000. ``tanh(silence / scale)``
    # compresses that to [0, 1) so tonal purity and duration can actually
    # decide. 5.0 matches the constant ``candidate_confidence`` has always
    # used for the same quantity -- ranking and confidence now agree about
    # what a strong pre-roll is worth.
    silence_saturation_scale: float = 5.0
    # Hard search-window cap. Real IPSC beeps come within the first ~30 s of a
    # head-cam recording: shooter walks to the line, RO runs through commands,
    # beep. After that window we're inside the stage where mid-stage moments
    # of relative silence followed by a loud transient (a steel ring after a
    # reload, etc.) can score higher than the actual beep on silence-preference
    # alone. Capping the search avoids that failure mode entirely. Override per
    # video in YAML if your recording is longer-leading.
    search_window_s: float = 30.0
    # Number of ranked candidates to surface alongside the auto-winner.
    # The production UI shows these as "other candidates" so the user can
    # pick the right one without typing a timestamp by hand (issue #22).
    # ``0`` returns just the winner (legacy behaviour).
    top_n_candidates: int = 5
    # Place each candidate's time on its timer tone's sustained rise, in the
    # band of the timer's own line (``beep_tone.tone_onset``), instead of
    # the rise foot of the run's envelope in the fixed band above. The run
    # can start on a sound just before the tone, or after its start, and
    # some timers sit outside the fixed band. A candidate with no tonal line
    # keeps its rise foot. ``False`` is the old leading edge.
    tone_onset: bool = True
    # Also take a candidate at the start of every sustained tonal line in
    # the search window that no run's time is already at
    # (``beep_tone.tone_lines``): a beep too quiet for the cutoff, or inside
    # another sound's run (#949 defect 2). ``False`` is runs only.
    tone_candidates: bool = True
    # A line makes a candidate of its own only when it stands this far over
    # its neighbouring frequencies. A voice or a ring holds a line at 4 to 7x
    # and would otherwise turn "no beep here" into a weak candidate; the
    # quietest beeps the lines recovered stand at 8 to 10x. On the corpus 8
    # ranks as well as no floor with a quarter fewer candidates, and 12
    # loses three beeps.
    tone_candidate_min_prominence: float = 8.0
    # How candidates are ranked and how confident the winner is (#949).
    ranker: BeepRankerConfig = Field(default_factory=BeepRankerConfig)


class ShotDetectConfig(BaseModel):
    min_gap_ms: int = 80
    onset_delta: float = 0.07
    pre_max_ms: int = 30
    post_max_ms: int = 30
    # Echo refractory: after a kept shot, suppress subsequent onsets within
    # ``echo_refractory_ms`` whose peak amplitude is below
    # ``echo_amplitude_ratio * previous_peak``. Catches classic intra-bay
    # echoes (lower amplitude, < 150 ms after the shot) without dropping real
    # fast splits, which are typically louder relative to the preceding shot.
    echo_refractory_ms: int = 150
    echo_amplitude_ratio: float = 0.4
    # Drop candidates with confidence below this threshold before returning.
    # Default 0.0 = keep all (current behavior). Sweep against audited fixtures
    # (issue #6 follow-up) shows 0.03 is the empirical maximum that preserves
    # recall (289 -> 243 candidates, -16 %, 0 real shots dropped). At 0.04+
    # AGC-ducked real shots start being dropped. 0.03 is the safe opt-in cap.
    min_confidence: float = Field(default=0.0, ge=0.0, le=1.0)
    # Recall fallback: after the librosa-based first pass, optionally run a
    # second pass to fill suspicious gaps. ``"none"`` (default) leaves the
    # behaviour unchanged. ``"cwt"`` runs a Ricker-wavelet two-pass detector
    # (see ``shot_detect._apply_cwt_recall_fallback``); recovers the rare
    # busy-ambient miss where spectral flux fails to fire, at the cost of
    # ~20 % more candidates per stage. Use for known-windy/noisy stages.
    recall_fallback: Literal["none", "cwt"] = "none"


class ShotRefineConfig(BaseModel):
    """Second-pass timing refinement.

    Run AFTER candidate filtering / user audit -- never feeds back into the
    voter feature distribution. Updates only the timestamp.
    """

    # ``"envelope"`` = wide broadband peak + rise-foot backtrack (default,
    # robust on busy IPSC stages). ``"aic"`` = Akaike picker on bandpassed
    # raw waveform (sub-ms accurate on isolated transients but degrades on
    # busy reverb backgrounds).
    method: Literal["envelope", "aic"] = "envelope"
    # Half-width of the audio window scanned around each approximate time.
    # 200 ms covers reverb-anchored cases where the candidate generator
    # placed its rise foot 100-200 ms after the true onset.
    search_half_window_ms: float = 200.0
    # Reject refinements whose confidence falls below this threshold and
    # keep the original timestamp instead. 0.0 = always accept.
    min_confidence: float = Field(default=0.5, ge=0.0, le=1.0)
    # Envelope-only: re-anchor to the wide-window peak only when it is at
    # least this much louder than the local-position peak. Small ratios
    # (< 2.0) mean the original was already on a peak; tight rise-foot
    # adjustment is used instead. Mirrors the same heuristic as the
    # candidate-time reverb-chain re-anchor.
    reanchor_ratio: float = 2.0
    # AIC-only: bandpass before AIC. Muzzle-blast energy concentrates above
    # ~500 Hz; bandpassing reduces wind/handling noise that can mask the
    # variance shift the AIC picker keys on.
    bandpass_low_hz: float | None = 500.0
    bandpass_high_hz: float | None = 12000.0


class VideoMatchConfig(BaseModel):
    tolerance_minutes: int = 15
    prefer_ctime: bool = True
    # Clips whose recording starts lie within this many seconds of each other
    # are one run filmed by several cameras. Measured on 2026 matches: the
    # cameras on one run started 0-78 s apart (78 on a trimmed head-cam
    # export), consecutive squad mates at least ~230 s apart.
    same_run_seconds: int = 90


class FootageSortConfig(BaseModel):
    """Tunables for :mod:`splitsmith.footage_sort` (spec 2026-10-01).

    Seconds are relative to a clip's recording start. Measured on the 2026
    matches: a correct-clock clip's own scorecard is typed 46-227 s after it
    starts (phones), 65-121 s (glasses); squad mates score minutes apart.
    """

    # A scorecard earlier than this after the start is the previous shooter's.
    lead_min_s: float = 10.0
    # Assignment window: the first scorecard up to this long after the clip
    # ends (head cams often record past the scorecard, phones end before it).
    tail_max_s: float = 480.0
    # Clock trust and offset fitting use a tighter window: the run's own
    # scorecard follows the start by at most this much.
    fit_lead_max_s: float = 300.0
    # A second shooter's scorecard this close to the first makes a clip
    # ambiguous (scores typed back to back).
    tie_s: float = 20.0
    # A camera's clock is trusted when its recorded times line up at least
    # this share of the clips the best correction lines up.
    trust_ratio: float = 0.8
    # A fitted offset must line up at least ``fit_min_clips`` clips and this
    # many more than any offset more than ``fit_distinct_s`` away from it.
    fit_margin: int = 2
    fit_min_clips: int = 2
    fit_distinct_s: float = 60.0
    fit_grid_s: float = 15.0
    # Lead used to place an anchored clip when the scan has no trusted
    # camera to measure the typical lead from.
    default_lead_s: float = 60.0
    # A run is a stage's when a shot is heard this close to its official time
    # and none for ``time_quiet_s`` after. On 170 audited recordings of 13
    # matches, detected from scratch: against every stage of the match 115
    # named the right run, 4 a wrong one, the rest none; against the camera
    # owner's stages alone 133 and 1. A run of nobody in the match hit some
    # stage 29 times, so it is only ever a suggestion.
    time_tolerance_s: float = 0.10
    time_quiet_s: float = 3.0
    # A clip longer than this is not listened to.
    time_clip_max_s: float = 600.0
    # Clips of one (shooter, stage) whose corrected starts are this close
    # are one run on several cameras (shared with VideoMatchConfig).
    same_run_seconds: float = 90.0


class SplitColorThresholds(BaseModel):
    green_max: float = 0.25
    yellow_max: float = 0.35
    transition_min: float = 1.0


class OutputConfig(BaseModel):
    trim_buffer_seconds: float = 5.0
    fcpxml_version: str = "1.10"
    split_color_thresholds: SplitColorThresholds = Field(default_factory=SplitColorThresholds)
    # Trim mode (issue #16):
    # - "lossless": ffmpeg -c copy. Instant, archival-quality, but inherits the
    #   source's 1-4s GOP -- bad for in-browser scrubbing in the audit screen.
    # - "audit":    re-encodes video with a short GOP (default 0.5s @ 30fps) so
    #   browser <video> seeks land on a keyframe within ~1 frame of the
    #   pointer. Audio is stream-copied to keep the detector's input bit-exact.
    # CLI default stays "lossless" for backward compatibility; the production
    # UI defaults to "audit" because real-time scrubbing depends on it.
    trim_mode: Literal["lossless", "audit"] = "lossless"
    # Audit-mode encoding parameters. ``trim_gop_frames=15`` at 30fps means a
    # keyframe every 0.5s; lower for tighter scrub, higher for smaller files.
    trim_gop_frames: int = 15
    trim_audit_crf: int = 20
    # libx264 preset. Audit clips are throw-away cache files: encode speed
    # matters, file size doesn't. ``ultrafast`` is ~3-5x faster than ``fast``
    # on 2K/4K Insta360 footage at the cost of larger output -- a worthwhile
    # trade for the audit screen feeling responsive (issue #26).
    trim_audit_preset: str = "ultrafast"
    # Encoder for audit-mode trims. ``"auto"`` picks ``h264_videotoolbox`` on
    # macOS when ffmpeg advertises it (~10x speedup on large sources) and
    # falls back to ``libx264`` everywhere else. Set to a specific encoder
    # name to override.
    trim_audit_encoder: str = "auto"
    # Rendered MP4 exports keep each encoded stage and card segment under
    # ``<cache_dir>/render-segments`` (``splitsmith.segment_cache``), so a
    # re-export encodes only what changed and then stitches. Least
    # recently used segments go past this many gigabytes; 0 turns the
    # cache off. One 8-stage 2.7K/50 fps match at the YouTube preset is
    # about 4 GB.
    render_cache_gb: float = 20.0


class ProxyConfig(BaseModel):
    """Low-res, keyframe-dense preview proxy for fast scrub/seek in Ingest."""

    height: int = 480
    crf: int = 30
    preset: str = "veryfast"
    gop: int = 15
    audio_bitrate: str = "96k"
    video_codec: str = "libx264"


class WebTrimConfig(BaseModel):
    """Streaming rendition of the audit trim (#1031).

    The audit trim is a full-resolution scrub cache (tens of Mbit/s, no
    faststart) that hosted players used to stream straight from object
    storage. This rendition is cut *from* that trim, so it covers the
    same window and shares its beep anchor, at a bitrate a phone on a
    share link can start within a second. ``libx264`` on purpose: the
    size must be predictable on the desktop and the worker alike.
    """

    height: int = 720
    crf: int = 26
    preset: str = "veryfast"
    gop: int = 30
    audio_bitrate: str = "128k"
    video_codec: str = "libx264"


#: Every moment the highlight reel can show (``highlights``: finders, groups
#: and the order they play in).
MomentKind = Literal[
    "fastest_draw",
    "fastest_split",
    "longest_streak",
    "fastest_reload",
    "best_stage",
    "longest_burst",
    "fastest_string",
    "most_reloads",
    "moving_reload",
    "most_moving_shots",
    "fastest_stage",
    "top_hit_factor",
    "fastest_transition",
    "thinker",
    "slowest_draw",
    "slowest_reload",
    "longest_stage",
    "most_shots",
]
DEFAULT_MOMENTS: tuple[MomentKind, ...] = (
    "fastest_draw",
    "fastest_split",
    "longest_streak",
    "fastest_reload",
    "best_stage",
)


class HighlightConfig(BaseModel):
    """Tunables of the highlight reel's moment finders (spec
    2026-10-18-highlight-reel-design). Floors are sanity, not taste: a
    split under ``min_split_s`` is an echo detected twice, not a split.
    ``moments`` is the menu's choice, played in ``highlights.BEAT_ORDER``."""

    moments: list[MomentKind] = list(DEFAULT_MOMENTS)
    max_beats: int = 8
    burst_window_s: float = 1.0
    #: Fewer shots in the window is not worth a card (three in a second is
    #: accurate-paced shooting, not a burst).
    min_burst_shots: int = 4
    string_shots: int = 6
    min_pause_s: float = 1.0
    min_split_s: float = 0.10
    min_draw_s: float = 0.40
    min_reload_s: float = 0.50
    min_transition_s: float = 0.30
    streak_split_max_s: float = 0.30
    min_streak_shots: int = 4
    lead_s: float = 0.4
    tail_s: float = 0.6
    max_candidates: int = 20


class AcrossMatchesConfig(BaseModel):
    """How much a shooter must have before their figures across matches are
    shown (``across_matches.py``)."""

    #: Intervals of a type before its good level (the best quarter) is given.
    min_intervals: int = Field(default=8, ge=4)
    #: Intervals of a type in one match before that match's median is given.
    min_per_match: int = Field(default=3, ge=1)
    #: How many of a type's slowest intervals are listed.
    slowest: int = Field(default=5, ge=1)


class CoachAutoClassifyConfig(BaseModel):
    """Gap-time thresholds for the Coach interval auto-classifier (#160).

    The auto-classifier only ever assigns ``first_shot``, ``split``,
    ``transition``, or ``movement``. ``reload`` and ``activation`` are
    user-only overrides -- the rule cannot reliably distinguish them
    from movement without target metadata or hand cues.
    """

    # gap <= split_max_s -> "split". Raised from 0.50 to 1.00 on
    # 2026-09-14: a second shot on a far or moving target sits well above
    # half a second, and 0.50 classed whole stages as transitions, which
    # emptied their split statistics.
    split_max_s: float = Field(default=1.00, gt=0.0)
    # split_max_s < gap <= transition_max_s -> "transition"
    transition_max_s: float = Field(default=2.00, gt=0.0)
    # transition_max_s < gap -> "movement". The UI surfaces a "could be
    # reload?" hint when the gap exceeds reload_hint_min_s.
    reload_hint_min_s: float = Field(default=2.50, gt=0.0)
    # The shortest gap a proposed reload may sit in, when the division's
    # magazine capacity places the proposals: nobody reloads in 0.3 s.
    reload_min_s: float = Field(default=0.60, gt=0.0)
    # A first shot later than this after the beep gets a movement proposal
    # from the beep to it, beside the draw proposal (the shooter moved
    # before shooting). 2.0 s although it catches 47 % of the 265 audited
    # stages of 2026-10-17 (median first shot 1.94 s): with a draw region
    # beside it, a wrong guess is one tap to delete or relabel (spec
    # 2026-10-17).
    draw_movement_min_s: float = Field(default=2.00, gt=0.0)
    # A gap counts as quick (the second shot of a pair) up to this many times
    # the stage's lower-quartile gap. ``coach.likely_makeups`` looks for shots
    # with no quick gap on either side. A guess the user confirms, so it only
    # has to be useful, never right.
    makeup_quick_factor: float = Field(default=1.50, gt=0.0)


class DivisionCapacityConfig(BaseModel):
    """Magazine capacity per division, keyed on the division string as SSI
    spells it (the power factor is in the name where it matters:
    "Classic Major"). ``capacity + 1`` is the most rounds a shooter can
    fire before a reload (one chambered on a full magazine), and that is a
    bound the seeder uses, never a count. Open and Standard have no entry.
    A YAML override replaces the table.
    """

    capacities: dict[str, int] = Field(
        default_factory=lambda: {
            "Production": 15,
            "Production Optics": 15,
            "Classic Minor": 10,
            "Classic Major": 8,
            "Revolver Minor": 8,
            "Revolver Major": 6,
        }
    )


class BeepToneConfig(BaseModel):
    """The beep step's tone check and spectral view (spec
    2026-10-17-beep-spectral-view-design). The band is the detector's own
    tonal band (``BeepDetectConfig.tonal_band_*``); this holds the rest."""

    # A confirmed beep this far or farther from its tone's start is flagged.
    flag_ms: float = 20.0
    # How far from the confirmed beep the tone's rise is looked for. Wider
    # than Snap's 0.1 s for a shot: on Little Trouble stage 2 the tone began
    # 191 ms after the confirmed beep, past a cross-bay shot at +78 ms that a
    # 0.1 s reach found instead (2026-10-17). In the band the tone is the
    # strongest thing within 0.3 s, so the rule lands on it.
    reach_s: float = 0.3
    # Seconds either side of the beep the offset reads.
    window_s: float = 1.0
    # The spectrogram's top frequency and its longest request window.
    max_hz: float = 8000.0
    max_window_s: float = 4.0


class BeepWindowConfig(BaseModel):
    """Search-window derivation for multi-stage single-take videos.

    scorecard_updated_at is typed 1-3 min after the run ends and the run
    ends stage_time after the beep, so the expected beep offset inside
    the file is (scorecard - video_start) - stage_time - scorecard_lead_s.
    The window pads that estimate; clamping and a minimum length keep it
    inside the file and useful even when the estimate is rough.
    """

    scorecard_lead_s: float = 120.0
    pre_pad_s: float = 180.0
    post_pad_s: float = 180.0
    reset_margin_s: float = 45.0
    min_window_s: float = 20.0
    conflict_threshold_s: float = 2.0


class SpeechMaskConfig(BaseModel):
    """Proposing speech masks before a fixture's audio is published (lab only).

    A voice activity detector scores 32 ms frames; a region opens at
    ``threshold`` and closes below ``end_threshold``, so a word's tail is
    not cut. Regions shorter than ``min_speech_s`` are dropped (a shot's
    echo can score as speech for a frame or two), neighbours closer than
    ``merge_gap_s`` join, and each is padded by ``pad_s``. Nothing is ever
    masked within ``protect_ms`` of a labelled shot or the beep: speech
    there goes to a reviewer instead.
    """

    threshold: float = 0.5
    end_threshold: float = 0.35
    min_speech_s: float = 0.25
    merge_gap_s: float = 0.3
    pad_s: float = 0.1
    protect_ms: float = 50.0


class Config(BaseModel):
    beep_detect: BeepDetectConfig = Field(default_factory=BeepDetectConfig)
    shot_detect: ShotDetectConfig = Field(default_factory=ShotDetectConfig)
    shot_refine: ShotRefineConfig = Field(default_factory=ShotRefineConfig)
    video_match: VideoMatchConfig = Field(default_factory=VideoMatchConfig)
    output: OutputConfig = Field(default_factory=OutputConfig)
    coach_auto_classify: CoachAutoClassifyConfig = Field(default_factory=CoachAutoClassifyConfig)
    division_capacity: DivisionCapacityConfig = Field(default_factory=DivisionCapacityConfig)
    beep_windows: BeepWindowConfig = Field(default_factory=BeepWindowConfig)
    beep_tone: BeepToneConfig = Field(default_factory=BeepToneConfig)
    web_trim: WebTrimConfig = Field(default_factory=WebTrimConfig)
    highlights: HighlightConfig = Field(default_factory=HighlightConfig)
    footage_sort: FootageSortConfig = Field(default_factory=FootageSortConfig)
    access: AccessConfig = Field(default_factory=AccessConfig)
    speech_mask: SpeechMaskConfig = Field(default_factory=SpeechMaskConfig)

    @classmethod
    def load(cls, path: Path | None) -> Config:
        if path is None:
            return cls()
        with path.open("r", encoding="utf-8") as f:
            data = yaml.safe_load(f) or {}
        return cls.model_validate(data)


# ---------------------------------------------------------------------------
# Stage JSON loader (matches SSI Scoreboard export schema in examples/)
# ---------------------------------------------------------------------------


class CompetitorStages(BaseModel):
    """Subset of the SSI Scoreboard export needed by the pipeline."""

    competitor_id: int
    name: str
    division: str
    club: str
    stages: list[StageData]

    @field_validator("stages")
    @classmethod
    def _stages_sorted(cls, v: list[StageData]) -> list[StageData]:
        return sorted(v, key=lambda s: s.stage_number)
