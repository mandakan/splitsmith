# Detection methodology

Splitsmith treats *consistency across stages and matches* as more important than matching any other tool's exact timestamps. This document covers what the detector does, why, and how its output relates to a hardware shot timer like the CED7000.

## Beep detection (`beep_detect.py`)

1. Bandpass-filter the audio to `[freq_min_hz, freq_max_hz]` (default 2-5 kHz). Hilbert envelope, smoothed at 40 ms (broad enough to bridge the natural intra-beep dips IPSC tones produce). A separate 10 ms-smoothed envelope is held for rise-foot timing so the smoothing bias doesn't shift the leading edge.
2. **Adaptive cutoff**: a candidate run must clear `max(min_amplitude * peak, noise_floor * noise_factor, min_abs_peak)`. The noise-floor leg recovers handheld / phone clips where the beep is faint in absolute terms but still well above the recording's median noise floor.
   **Tonal lines** (`tone_candidates: true`, 2026-12-23): the runs above are cut by loudness, so they miss a beep too quiet for the cutoff and one that a voice or a shot runs into without a gap. A timer is a pure tone, so every start of a sustained tonal line in the window (`beep_tone.tone_lines`: a frequency from 1.5 to 7 kHz standing 4x over its neighbours for 150 ms) is a candidate too, when it stands 8x or more and no run's time is within 40 ms. On the 328-clip corpus the beep is a candidate on 313 clips with them and on 298 without.
3. **Learned ranking** (#949): every candidate gets ten timer-agnostic features (silence preference, tonal ratio, duration, prominence over the noise floor, loudness relative to the window, spectral flatness and spectral prominence; whether a tonal line starts at its time, how far that line stands out and how long it holds). A logistic regression fitted on the labelled corpus ranks them; leave-one-match-out it picks the beep on 306 of 328 fixtures (293 before the tonal lines and their three features). The earlier hand-written `tanh(silence) * tonal * duration` product is still available as `ranker: heuristic`.
4. **Adaptive rise-foot leading edge**: walk back from the run's peak while the envelope stays above `max(peak * 5%, noise_floor * 1.5x)`. The noise-floor floor stops the walk from sliding into pre-beep silence on faint beeps where 5 % of the peak is below the floor.
   **Then the timer tone's own start** (`beep_tone.tone_onset`, `tone_onset: true`, 2026-10-17). A run can begin on a sound just before the tone (a shot or a click 120 to 190 ms early) or partway into it, and some timers sit outside the band above. So the timer's line is found near the edge (the steadiest narrow line from 1.5 to 7 kHz, its fundamental rather than a harmonic that stands out more), and the first moment it and its half, double and triple stand out over their neighbours for most of the next 100 ms. Prominence, not level: a broadband sound never makes a line, a quiet tone still does. If any of those lines starts within 40 ms of the edge, the edge stays; otherwise it moves to the fundamental's start. On the 328-clip corpus after its beep labels were audited against their tones (33 moved, 2026-10-17), top-1 went from 284 to 295 and no wrong beep kept 0.95 confidence or more; the three it moves off a right beep are weak tones, all below 0.7.
5. **Calibrated confidence in [0, 1]** per candidate -- a head over the candidate's ranker logit and its margin to the best other candidate (a lone candidate's margin is measured against an even chance), fitted on out-of-fold predictions. It is fitted on the labelled clips and on windows cut from them that hold no beep (each clip before its beep and from a second after it; 552 of the 634 have a candidate), because the detector is asked about such windows all the time and a head that has only seen clips with a beep trusts their one weak candidate: 53 of 563 before. Out of fold (each match scored by a model that never saw it), 246 of 328 fixtures clear 0.97 under the shipped head and none of them is wrong, and no beepless window's winner clears it (`tests/fixtures/beep_calibration/ranker_report.json`, `final_head_bins`). Five more windows are left out of that count because they hold another timer, a strong tone 300 to 450 Hz off the stage's own (`BEEPLESS_HOLDS_A_TIMER` in the trainer, picked from features and confirmed by ear as another bay's timer). The detector trusts four of them: nothing in one window tells another bay's timer from the stage's, so a window that misses the stage and catches a neighbour's start is still trusted. Field audio is out of sample, so the out-of-fold figure is the estimate that applies. The production UI / MCP use this to gate the **auto-trust** chain (`automation.beep_low_confidence_threshold`, default 0.97); below the threshold the beep lands in the HITL queue.

Calibration evidence + per-confidence-bin precision live under `tests/fixtures/beep_calibration/baseline.json`; rebuild via `scripts/build_beep_calibration.py` after adding new audited fixtures and re-run `scripts/eval_beep_detector.py` to refresh the table.

### Auto-trust + HITL queue (issue #219)

A detected beep with `confidence >= automation.beep_low_confidence_threshold` (default 0.97 since the learned ranker, #949; 0.95 from #296, 0.6 before) flips `beep_reviewed=True` automatically -- the downstream chain (auto-trim, auto-shot-detect-on-beep-verified) fires without a manual review click. Below the threshold the beep stays unreviewed and shows up in the **HITL queue**:

- HTTP: `GET /api/hitl-queue` returns `{items: [...], threshold: float}`.
- SPA: the **Needs review** card on the Ingest page polls the queue and surfaces each item's `suggested_action` text + a one-click "Open" button that scrolls to the relevant stage row.
- MCP: `get_hitl_queue` exposes the same shape; an agent (or `/splitsmith-match`) drives the picks via `select_beep_candidate` / `set_beep_manual` / `mark_beep_reviewed`.

Tune the threshold via `~/.splitsmith/config.yaml`:

```yaml
automation:
  beep_low_confidence_threshold: 0.97  # auto-trust >= this; below is HITL (0.97 is the default)
  shot_detect_on_beep_verified: true   # the existing chain gate
```

Per-project overrides + the resolved provenance badge (CLI > project > global > default) ride on the same automation block.

## Shot detection (`shot_detect.py`)

1. **Skip the first 500 ms after the beep.** Beep tones are 200-400 ms and human reaction + draw is never under 500 ms on a head-mounted recording.
2. **`librosa.onset.onset_detect`** with spectral flux (default `delta=0.07`, `pre_max=post_max=30 ms`) finds onset frames at ~10.7 ms resolution.
3. **80 ms minimum-gap filter** (greedy): drop onsets within 80 ms of a previously-kept one. Catches close echoes from steel/walls.
4. **150 ms echo refractory**: drop subsequent onsets within 150 ms of a kept onset whose peak amplitude is below 40% of the previous peak. Catches lower-amplitude intra-bay echoes.
5. **Rise-foot leading edge**: this is the per-shot time you see in outputs, defined below and computed by `splitsmith.rise_foot`.

### A shot's time: the rise foot

**Definition.** A shot's time is the foot of the rise that leads to the shot's own peak: walking back from that peak, the last moment the level is still above both 5 % of the peak and 1.5 x the noise floor just before the shot. An earlier sound separated from the burst by a dip (the level falls below a quarter of the peak and rises again behind it: an echo, the previous shot, a lead-in that falls back before the blast) is not part of the rise. A lead-in that ramps continuously into the burst is, and so is the burst's own first wavefront: when the level was above a quarter of the peak again within 3 ms behind the dip's lowest point, the dip is inside the burst, and the walk passes one such dip. Times are stored to the millisecond.

This is the leading edge the eye picks when scrubbing a zoomed waveform, and the same rule the beep detector uses for the beep (see above, step 4). It is measured against the shot's own peak, so it is **insensitive** to camera AGC ducking, recording gain and distance (the foot sits at the same point of a quieter shot's rise), and the noise floor keeps it from sliding into the noise before the shot on loud backgrounds.

**One rule, three places,** held identical by `tests/fixtures/rise_foot/cases.json` (run by `tests/test_rise_foot.py` and the app's `lib/peak-snap.test.ts`):
- the shot detector's reported time (`shot_detect`, `Shot.time_absolute`). Candidates are still found and scored at the detector's own leading-edge walk (`Shot.feature_time`), where the ensemble's models were trained: moving the scoring time made the September Vanguard firmware undetectable held out (#1386), so the rise foot is read from it and reported, and the models never see it,
- the app's drop snap in Audit and the fixture review while zoomed out (`lib/peak-snap.ts`; zoomed in to 2 ms per pixel or finer, a marker lands exactly where it is dropped),
- the review inventory's suggested corrections (`lab.inventory`).

A change to the definition changes all three and the cases file in the same PR.

### Placing a shot by eye

For reviewing fixtures and for correcting markers in Audit. The definition above is the authority; this is how it looks on a waveform.

**Checklist, per shot:**
1. **Zoom in** until a pixel is 2 ms or finer (the zoom this takes depends on the clip's length; around 15 to 20x on a stage-length clip). There a dropped marker lands exactly where you let go; zoomed out it snaps to the rise foot, which is right most of the time but not always (figure 7).
2. **Find the burst**, the large transient of the shot itself, and follow its rise **backwards** to where it leaves the background. That point is the shot time: the first moment the level stands clearly above the noise just before it, about a twentieth of the burst's height.
3. **Keep a lead-in that grows straight into the burst** (figure 5); **drop anything that dies back first**: a tone, a click, an echo, another bay's shot (figures 4 and 6). The test is the gap: if the level falls back towards the background between the earlier sound and the burst, the earlier sound is not this shot.
4. **Ignore what happens inside the burst.** Compressed cameras (GO 3S) dip and swing several times within one shot; the time is the start, never a dip or a swing (figures 2 and 7).
5. **Same rule on every shot**, however loud or quiet: splits are only right if every shot is timed at the same point of its rise.
6. **When you cannot tell** (wind, a shot buried in a neighbouring bay's), place your best guess and add a note to the shot rather than leave the detector's time.

**What it looks like** (real fixture audio; the green line is the shot time):

![Clean shot](images/shot-time/01-clean.png)
1. A clean shot: the burst leaves a quiet background at one sharp point.

![GO 3S compressed burst](images/shot-time/02-go3s-compressed.png)
2. A GO 3S shot. The camera compresses the blast into a burst with dips inside it; the old detector stopped at one of them, 26 ms in. The time is where the burst starts.

![Noisy background](images/shot-time/03-noisy.png)
3. A noisy background. Not the first wiggle that is a little larger than the rest: the point where the burst clearly rises out of the noise.

![Separated lead-in](images/shot-time/04-separated-lead-in.png)
4. A tone just before the shot, falling back before the blast. It is not the shot.

![Continuous lead-in](images/shot-time/05-continuous-lead-in.png)
5. A lead-in that grows straight into the burst is part of the rise: time where it starts.

![Earlier sound](images/shot-time/06-earlier-sound.png)
6. An earlier, separate sound (an echo, a shot in another bay) with background between it and the burst. Not this shot.

![Snap late](images/shot-time/07-snap-late.png)
7. Where the zoomed-out snap goes wrong: it stopped at a large swing 9 ms into the burst (dashed red). Zoom in and place it by eye at the start.

**History.** Shot times were first the half-rise (the first sample at half the local peak); that lands mid-rise, visibly later than the audible start, and people dragging markers consistently pulled them earlier, so the detector moved to the rise foot (5 % of the peak, walking back from the peak found near librosa's frame). That walk had no noise floor and stopped at the first dip, so it ran into the noise before some shots (Vanguard: 8 to 15 ms early) and stopped inside compressed bursts (GO 3S: 20 to 30 ms late, 27 % of reviewed shots); see `docs/cameras.md`, 2026-10-10. The definition above, from the beep detector plus the dip rule, fixes both: read by eye on 118 sampled shots (blind, from plots without any marks), the detector's current times sit a median 4.4 / 8.2 / 7.2 ms from the main burst's start (GO 3S / Vanguard / handheld) and the definition 0.6 / 3.5 / 2.6 ms (issue #1363). The wavefront clause came from reading the disagreements blind (2026-10-10): two readers independently put several GO 3S shots on a first spike 5 to 8 ms before the rule, which had stopped at a 1 to 2 ms dip inside the burst. Passing that dip moved 237 of 456 such stops in the corpus and took the shots within 3 ms of the hand reads from 80 / 34 / 57 % to 86 / 41 / 60 %.

### Comparing splitsmith times to a CED7000 / Pact / similar

**Don't expect absolute timestamps to match.** A CED7000 typically uses an absolute amplitude threshold; splitsmith uses the rise foot, which sits at the very start of the rise. On the same recording the two can differ by 5-15 ms per shot, splitsmith earlier.

**How a timer decides (2026-10-10, from the CED7000 manuals).** It scans forward from the beep and fires on the first moment the microphone level crosses a fixed threshold (sensitivity 1 to 8, higher catches quieter, more distant shots), then ignores everything for a dead time (0.08 s by default, adjustable from 0.02 to 0.09 s: the echo filter, and why two shots closer than 0.09 s cannot both register). It never looks back. Two consequences for the rise foot:

- **A lead-in that crosses the threshold fires the timer**, dip or not. The rise foot walks back from the peak and stops at a dip below a quarter of the peak, so on a weak first arrival a few ms before the burst (seen on a handheld phone, Höstfinalen XI stage 6) the two land apart: the timer at the lead-in, the rise foot at the burst.
- **A timer's threshold is fixed for the stage**; the rise foot's is relative to each shot's peak. On camera audio a fixed level is meaningless (gain, compression and the GO 3S's shot-to-shot level control), so the relative threshold stays; the camera's processing can also smear an onset the timer's microphone hears sharply, which no rule recovers.

Whether to move to the timer's forward-scan structure is open until per-shot timer data exists (photos of a timer's review screen for filmed stages); the stage times on scorecards give only the last shot, after a 0.01 s display, and cannot separate the rule from camera-to-timer geometry. The fixture review records, per confirmed shot, whether its time is the rule's (`walk_decided` events, `placement: "rule"` with `rule_time`) or the reviewer's override, so a definition change re-times the rule's shots from their sounds and leaves only the overrides to look at again.

**Splits *do* match across recordings.** Because the definition is the same for every shot, the *difference* between two consecutive shot times is comparable across stages, matches and recording conditions; a constant per-shot offset cancels in the subtraction. This is the metric that matters, and why a rule that lands at different points of different shots (as the old walk did on GO 3S) is worse than one that is consistently early or late.

## Confidence ranking

Each shot has a `confidence` score = geometric mean of normalized onset strength and normalized peak amplitude (each normalized to the max within the kept set). Sorting CSV rows by confidence ascending puts the most likely false positives (echoes, neighbouring bays) at the top -- fast triage when culling.

Real shots that come right after a long pause are AGC-ducked and rank lower in confidence, so don't blindly delete the bottom-N rows. Eyeball timestamps too.

## Ensemble performance dashboard

The 3-voter shot-detection ensemble is parameterised on a handful of knobs (consensus level, per-voter thresholds, apriori boost, Voter C slack, ...). Sweep them over the audited fixture set and render plots + a detailed report:

```bash
# 1. Build the per-candidate signal table (slow; redo after corpus or
#    feature changes). Without --skip-voter-e it also pulls the CLIP
#    visual probe scores for fixtures whose source video is reachable.
uv run python scripts/build_sweep_signals.py --skip-voter-e

# 2. Replay the voters over a parameter grid (fast; pure numpy).
uv run python scripts/run_sweep.py \
    --grid scripts/sweep_grids/consensus_x_apriori.yaml

# 3. Render plots + a markdown report under build/sweeps/<run_id>/.
uv run python scripts/plot_sweep.py
```

The latest sweep's overview PNG lands at `build/sweeps/latest_overview.png` and its detailed report at `build/sweeps/latest_report.md` (with per-fixture P/R/F1 tables and the full parameter dump). Pre-built grids live in `scripts/sweep_grids/`; the full key vocabulary is documented in `scripts/run_sweep.py`. Two parquet files back the dashboard:

- `build/sweeps/signals.parquet` -- one row per (fixture, candidate) with every raw voter signal + ground-truth label. Invariant under threshold sweeps.
- `build/sweeps/runs.parquet` -- one row per (run_id, parameter combo, fixture) with precision / recall / F1, per-voter solo-correct counts, and effective thresholds.

Latest snapshot:

![latest sweep overview](ensemble_dashboard/latest_overview.png)

(See [`ensemble_dashboard/latest_report.md`](ensemble_dashboard/latest_report.md) for the full per-fixture breakdown + parameter dump that produced it.)

The natural next step for a live dashboard is extending the existing **Algorithm Lab** page (`splitsmith ui --lab`) to read `runs.parquet` directly -- it already owns the fixture-eval + live-tuning surface. Standing up a separate Streamlit / marimo app would duplicate that infrastructure.
