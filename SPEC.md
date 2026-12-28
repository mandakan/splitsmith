# Technical Specification

This document is the source of truth for the splitsmith implementation. Read this before writing any code. If something is ambiguous, ask before guessing.

## Goals

1. Take head-mounted camera footage of an IPSC stage and produce per-shot split times accurate to within ~10ms.
2. Produce a Final Cut Pro timeline with a running timer overlay and per-shot split labels, ready to open and review.
3. Be robust enough to batch-process a full match (7–10 stages) in one command.
4. Surface uncertainty rather than hide it — flag anomalies for manual review.

## Non-goals

- Real-time / live analysis. This is offline batch processing.
- GUI. CLI only.
- Cloud / API hosting. Local tool.
- Distinguishing the user's shots from neighbouring bays' shots. Best-effort only; manual review will catch these.
- Classifying split semantics (draw vs split vs transition vs reload). The user does this; the tool surfaces the data.
- Cross-platform GUI tooling. macOS-first; Linux best-effort.

## Architecture

Interactive diagrams live under `docs/architecture/` (see its README): the
system view, the `StageStatus` lifecycle, the per-stage detection job chain,
the share-link preview sequence, and the hosted data model.

### Pipeline

```
raw videos + stage JSON
    │
    ▼
[1] Match videos to stages         (video_match.py)
    │   uses video mtime/ctime vs scorecard_updated_at
    ▼
[1b] Optionally: declare take coverage          (api: PATCH shooters/{slug}/raw-videos/coverage)
    │   one source file may cover N stages;
    │   POST suggest-coverage proposes stages from client-probed span;
    │   attach with covers_stages creates N StageVideos + enqueues
    ▼
[2] Derive per-stage search window               (beep_windows.py)
    │   scoreboard mode: anchor on scorecard_updated_at;
    │   sequential fallback: previous stage's beep + time + reset_margin;
    │   conflict detection: beep_windows.find_beep_conflicts flags
    │   stages within conflict_threshold_s (default 2 s)
    ▼
[3] Detect start beep per (stage, video)        (beep_detect.py, jobs)
    │   inside its derived search window via ffmpeg -ss/-t;
    │   bandpass + tonal/duration scoring + calibrated confidence;
    │   automation.beep_low_confidence_threshold gates auto-trust
    │   -> below it, items land in `GET /api/hitl-queue` (#219);
    │   windowed mode soft-fails (beep_auto_detect_failed) vs raising;
    │   sequential chain: next covered stage resumes from this beep
    ▼
[4] Trim video                     (trim.py)
    │   lossless (`-c copy`) for archival; audit-mode short-GOP
    │   re-encode for SPA scrub
    ▼
[5] Detect shots                   (shot_detect.py / ensemble/)
    │   3-voter ensemble (envelope + CLAP + GBDT; PANN folded into
    │   GBDT as a feature) with per-camera-class thresholds +
    │   adaptive priors from stage_rounds; consensus seeds shots[]
    ▼
[6] Generate outputs               (csv_gen.py, fcpxml_gen.py,
    │                              audit_data.py, ui/exports.py,
    │                              ui/match_exports.py,
    │                              report.py)
    │
    ▼
CSV + FCPXML + report per stage   match-level FCPXML / MP4 /
                                  YouTube sidecar;
                                  take overview + peaks endpoints
```

The CLI walks the pipeline in batch (`splitsmith process`); the
production UI runs each stage on demand and surfaces the HITL queue
+ confidence gates; the MCP server (`splitsmith mcp`, issue #211)
exposes every step as agent-callable tools so a Claude Code skill
or other MCP client can drive the same flow.

### Module responsibilities

**`cli.py`** — Typer-based CLI. Two main commands: `process` (batch, takes stage JSON) and `single` (one video, explicit time). Handles output directory creation and orchestration. No analysis logic here.

**`video_match.py`** — Match raw video files to stages. Strategy:
1. Read video file creation/modification time (prefer ctime where available).
2. Compare against `scorecard_updated_at` from stage JSON, with configurable tolerance (default ±15 minutes).
3. If multiple videos match a stage or none match, prompt for manual mapping.
4. Output: `dict[stage_number, video_path]`.

Be aware: `scorecard_updated_at` is when the score was *typed in*, not when the stage was shot. Real shoot time is typically 1–10 minutes earlier. Bias the matching window accordingly.

**`beep_windows.py`** - Pure module deriving per-stage search windows inside multi-stage single-take videos.
- `derive_scoreboard_windows`: for stages with `scorecard_updated_at`, expected beep offset is `(scorecard - video_start) - stage_time - scorecard_lead_s`; pads by pre/post; clamps to file bounds.
- `sequential_window`: fallback when no scorecard timestamps; previous stage's beep anchors the next search window; each stage runs to end-of-file so found beeps narrow downstream searches, never current.
- `find_beep_conflicts`: flags stage pairs whose detected beeps sit closer than `conflict_threshold_s` (default 2 s); signals carve-up errors where two stages latched onto the same physical beep.
- All functions pure: datetimes + seconds in, windows out. No file I/O, no project access - the job layer (server.py) resolves the video's wall-clock start, duration, and sibling beeps, then calls in here.
- Configuration: `BeepWindowConfig` in config.py (scorecard_lead_s, pre/post_pad_s, reset_margin_s, min_window_s, conflict_threshold_s).

**`beep_detect.py`** — Find the start beep timestamp in the audio.
- Most shot timer beeps are pure tones in the 2.2-3.3 kHz range, lasting 200-500 ms (empirically 2298, 2402, 2698, 2700, 3198 Hz on the labelled fixture set).
- Approach: bandpass filter to 2-5 kHz, compute Hilbert envelope, smooth at 40 ms; rank candidate runs with a logistic regression over seven per-run features (`beep_features`), fitted on the labelled corpus and shipped as `BeepRankerConfig` coefficients (#949). `ranker: heuristic` restores the hand-written `tanh(silence) * tonal_factor * duration_factor`.
- Adaptive cutoff: `max(min_amplitude * peak, noise_floor * noise_factor, min_abs_peak)`. The noise-floor leg recovers handheld / phone clips where the beep is faint in absolute terms but well above the recording's median noise floor.
- Return: a `BeepDetection` with `time` (rise-foot leading edge), `peak_amplitude`, `duration_ms`, calibrated `confidence` in [0, 1], and the ranked candidate list.
- Confidence is a calibrated head over the winner's logit and its margin to the runner-up (`BeepRankerConfig.head_*`); per-bin precision lives in `tests/fixtures/beep_calibration/ranker_report.json`. The HTTP server / MCP / SPA use it against `automation.beep_low_confidence_threshold` (default 0.97 since #949; 0.95 from #296, 0.6 before) to decide whether the auto-trust chain fires (#219).
- Multi-stage mode: receives a derived `beep_window` tuple (start_s, end_s) from beep_windows.py; ffmpeg extracts that span's audio via `-ss start_s -t (end_s - start_s)`; detection runs inside the window; results are offset back to source-absolute via the window bounds. Windowed mode soft-fails (sets `beep_auto_detect_failed = True`) instead of raising when no candidate clears the confidence threshold, allowing sequential chaining to continue to the next covered stage.
- Must be robust to: ambient match noise, RO commands, distant beeps from other bays, AGC'd handheld phones with faint beeps, mid-stage shots with quiet pre-roll.
- Calibration suite + harness live under `tests/fixtures/beep_calibration/` and `scripts/eval_beep_detector.py`. `baseline.json` is the current detector's run; `tests/test_beep_regression.py` pins every fixture it gets right. `scripts/train_beep_ranker.py` refits the ranker and rewrites `ranker_report.json`.

**`shot_detect.py`** — Detect gunshot timestamps in audio.
- Use `librosa.onset.onset_detect` with spectral flux as the onset envelope.
- Constrain search to `[beep_time, beep_time + stage_time + 1.0]` window.
- Apply minimum gap between shots (default 80ms — tighter than this is rare even for fast shooters and likely indicates double-detection of a single shot).
- Return: list of timestamps (seconds, relative to audio start).
- Output structure: `list[dict]` with `time`, `confidence`, `peak_amplitude` per shot.

Tuning notes:
- Echoes from steel/walls: typically 10–80ms after shot, lower amplitude. The min-gap parameter handles most of these.
- AGC ducking on Insta360 Go 3S: follow-up shots may have lower amplitude. Don't filter on absolute amplitude; use relative.
- Open guns / heavy comp: shots blend. May need to lower the onset detection delta parameter.

**`trim.py`** — Video trim via ffmpeg subprocess. Two modes (issue #16):
- `lossless` (CLI default): `ffmpeg -ss <start> -i <input> -t <duration> -c copy <output>`. Instant, archival, but inherits source GOP (1-4s on Insta360 head-cam).
- `audit` (UI-screen default for #15): re-encodes with `libx264 -preset fast -crf 20 -g 15 -keyint_min 15 -sc_threshold 0 -pix_fmt yuv420p -c:a copy`. 0.5s keyframe spacing at 30fps so browser scrubbing lands within ~1 frame of the pointer. Audio is stream-copied so the detector input is bit-exact across modes.
- Note: `-ss` before `-i` is fast but may not be frame-accurate; the buffer absorbs any seek imprecision. In audit mode the re-encode re-aligns frames, so the concern is moot.
- Start: `max(0, beep_time - 5)`
- End: `beep_time + stage_time + 5`

**`audit_data.py`** — Read a stage's audit JSON and convert it to engine `Shot` records.
- `read_audit_data`: the audit precondition (#619). A missing file is zero shots, not an error — detection never having run is a legitimate state, so the trim and FCPXML spine still export and the shot-dependent artefacts skip themselves. A file that exists but won't parse raises `StageExportError`.
- `audit_shots_to_engine_shots`: audit `shots[]` → `Shot` records. Audit times are clip-local; the engine wants source-absolute, so `time_absolute = beep_time_in_source + time_from_beep`. Shot 1's split is the draw; shot N>1 is the difference between successive `time_from_beep` values, matching `csv_gen.write_splits_csv`.
- **Why a core module and not part of `ui/exports.py`, where both used to live:** two consumers on opposite sides of the codebase need them — the export pipeline and `compare/overlay_data.py`. The compare side reaching into the web-UI layer closed an import cycle through `overlay_render` (issue #760). Nothing here knows about HTTP; it imports only `config`.

**`match_project.py`** — The on-disk match-project model (`MatchProject`, `StageEntry`, `StageVideo`, `StageStatus`) plus its schema migrations and atomic JSON writes.
- Top-level, not under `ui/`, despite having started there: it imports nothing from `ui` and thirteen of its twenty-three importers sit outside it (`cli`, `backup`, `cleanup`, `relink`, `camera_select`, `match_model`, `match_trims`, all of `mcp/`, all of `sync/`, three of `compare/`).
- Nothing under `compare/` imports the web-UI layer, pinned by `test_compare_does_not_reach_into_the_web_ui_layer`.

**`export_naming.py`** — The names export artefacts get on disk.
- `stage_file_base(stage_number, stage_name)` → `stage<N>_<slug>`, the shared stem every per-stage artefact appends to (`_trimmed.mp4`, `_cam_<video_id>_trimmed.mp4`, `.csv`, `.fcpxml`).
- One writer produces these names and six readers look for them (CLI, `ui.exports`, `ui.project`, `ui.server`, MCP export tools, `compare.project_loader`). They all call this rather than interpolating, so they cannot drift.
- `slugify(name, *, fallback)` takes its fallback explicitly. `stage` and `match` are both correct for their own job — an unnamed project should not produce `stage-match.fcpxml` — and letting each caller hard-code one is what caused two readers to look for files the exporter never wrote.
- Distinct from `match_model.slugify_filename`, which strips diacritics and bounds its length for URL-safe ids. Merging them would rename existing files.

**`export_runs.py`** -- pure. The durable record of one export invocation (#629).
- `ExportRun` = `run_id`, `kind` (`stage` / `match`), `finished_at`, `duration_seconds`, `stage_numbers`, `formats`, `anomaly_count`, `artifacts`. `formats` is what the run *requested*; `artifacts` is what it *wrote*, each an `ExportArtifact(filename, kind)` whose `filename` is a basename under the shooter's `exports/` dir -- the same key `download_export_file` takes.
- Exists because four facts are not derivable from a directory listing: which deliverables came out of one invocation, how long it took, which formats were selected, and how many anomalies it reported. Everything else about an export is already discoverable from `export_overview` / `match_export_files`.
- `append_run(doc, run)` prepends; newest-first is the *stored* order, so no reader sorts. No cap on the log -- the retention decision on #629 keeps run records indefinitely and defers eviction of derived video to its own issue.
- Reads never raise: `load_log` drops an entry it cannot validate and keeps its siblings. A malformed bookkeeping document must not fail an export or 500 a page.
- `duration_seconds` is wall clock for the job body. `match_exports.MatchExportResult.duration_seconds` is the stitched timeline's length -- a different number, never wire one into the other.
- Persistence is the caller's: `AppState.load_export_runs` / `save_export_runs` write a `state_docs` row of kind `export_runs` when hosted and `<shooter_root>/export_runs.json` on desktop. Deliberately *not* under `exports/` -- everything in that directory is listed and offered to the user as a deliverable, and the history is not one.
- `server._record_export_run` is the only writer. It re-loads and re-appends on an optimistic-lock conflict (a concurrent export job's run landed first) and never raises: the deliverables are already written by the time it runs, so failing the job over bookkeeping would report a successful export as broken.

**`ui/exports_api.py`** -- the export routes, lifted out of `server.py` under #919's lift-as-you-go rule. `GET exports/overview`, `GET exports/runs`, `GET exports/file/{filename:path}`, `POST stages/{n}/export`, `POST export/match`. Paths are unchanged, so the `/api/matches/{id}/` alias middleware, the capability table and every SPA call site are untouched.
- Must never import `server`: `server` imports the two request models (`ExportStageRequest`, `MatchExportRequest`) from here, so an import back would be a load-time cycle. Anything shared goes to a third module -- that is why `ensure_source_reachable` lives in `ui/http_errors.py`.
- The export *job bodies* stay in `server.py`; lifting `register_job_bodies` is a separate and much larger job.

**`csv_gen.py`** — Write splits CSV.
- Columns: `shot_number, time_from_start, split, peak_amplitude, confidence, notes`
- Time format: seconds with 3 decimal places (millisecond precision).
- Notes column starts blank; user fills in (`draw`, `reload`, etc.).

**`fcpxml_gen.py`** — Generate FCP timeline XML.
- Target FCPXML version 1.10 (FCP 11.x compatible).
- Structure: project → sequence → spine with three video lanes:
  - V1: trimmed video
  - V2: running timer (basic title with time-of-day expression starting at beep frame)
  - V3: per-shot split titles (~0.5s duration each, monospace, color-coded)
- Color coding rule:
  - Green (`#00C853`): split ≤ 0.25s
  - Yellow (`#FFD600`): split 0.25–0.35s
  - Red (`#D50000`): split > 0.35s
  - Special: first shot (draw) and shots after >1s gap (transitions/reloads) get a different color (e.g., blue) to indicate they're not pure splits.
- Frame rate: detect from source video via ffprobe, generate fcpxml at matching rate.
- Add markers on the V1 clip at each shot timestamp for keyboard navigation in FCP.

**Rendered output: `composition.py`, `mp4_render.py`, `overlay_card.py`, `overlay_still.py`, `overlay_summary_cell.py`, `stage_summary_data.py`, `summary_card.py`** (issues #973, #972).
- `composition.py`: the renderer-agnostic timeline IR. Besides the stages it carries `TitleCard` (per-stage slate / lower-third, with optional `info` lines such as the round count), `MatchTitle` (`title_page` / `closing`), intro / outro `Segment`s and, per stage, a `SummaryHold` (the summary's `TileStageData` plus the shooter's label and a duration). FCPXML lowers only what FCP's Basic Title can draw and records the rest as anomalies at the request layer.
- `mp4_render.py`: the single-shooter MP4 renderer. `plan_timeline` walks the IR into spine order (intro, title page, per stage: slate, stage, summary hold; closing, outro) and places the stage-to-stage transitions as boundaries between consecutive items (#1244: a crossfade of d seconds centred on the cut, each neighbour trimmed by d/2, the boundary an `xfade` + `acrossfade` of two edge renders, a miss reported as a cut); every non-stage item is its own segment encoded like a stage, a lower-third rides the stage's own filter graph with a fade. Returns `Mp4RenderResult` (timeline length as written, degradations). The compare grid's `compare/mp4_grid.py` does the same for the grid with its own N+1-track stream layout (`build_card_segment_command`) and its own spine (`plan_grid_spine`, `narrow_grid_plan`, `grid_edge_plan`, `build_boundary_segment_command`, #1244).
- `overlay_card.py`: declares a card in the overlay typography (`card_groups`), hands the declaration with the Look's palette to the Look's template for the card's slot (`card_context`) and composes the rasterized result over a blurred, dimmed frame (`build_card_still`, `build_lower_third`); `lower_third_filters` is the one spelling of the fade both renderers use.
- `looks.py`: the Look directory (spec 2026-10-06): `look.json` palette tokens plus one HTML template per card slot, shipped under `data/looks/` and shadowed by `~/.splitsmith/looks/<name>/`. Pure; `overlay_theme.load_theme` reads the palette from it. `look_catalog()` (#1246) lists every installed Look with every slot's variants and the preview each resolves to (`preview_file`: the Look's `preview/<slot>-<variant>.webp|png`, else the shipped default's).
- `look_tools.py` + `looks_cli.py`: `splitsmith looks new | check | preview | list` (#1262): copy a Look or start from a starter, probe every template in Chromium against sample cards (`ChromiumRasterizer.probe_template`), render every card to PNGs and a contact sheet.
- `look_store.py` + `db/looks.py`: an account's own Looks (#1263): `LookStore` over the Looks folder locally and the `user_looks` table hosted (manifests only), materialized for the renderers through `looks.set_user_looks_provider`.
- `ui/looks_api.py`: `GET /api/looks` (the catalog) and `GET /api/looks/{name}/preview/{file}` (a preview file by bare name inside an installed Look's `preview/`; anything else 404).
- `ui_static/src/lib/looks.ts` + `useLooks.ts`: the SPA's pure reader of the catalog and its one fetch; `lookGallery.slotsForLook` folds it into the gallery.
- `look_template.py`: the template contract, `TemplateContext` (`window.splitsmith`: theme tokens, the card data and its declared groups, canvas size, fps, the engine stylesheet and the `file://` URL of the shared engine scripts `fit.js` and `cell.js`), and `template_digest`, what the segment cache keys a motion clip by.
- `identity.py`: the per-shooter identity (`ShooterIdentity` on the project: accent, club, logo name) and its resolution against a Look (`resolve_identity` -> `ResolvedIdentity`: the shooter's accent or `None`, the Look's `accent_series` by slot only with `series_default`, the logo as a path or `None`). Pure; the request layer resolves, `Composition.shooters` and `render_grid_mp4(identities=)` carry the result, templates get it as `data.shooters`.
- `look_motion.py`: an animated template's frames as a lossless alpha MOV (`write_motion_clip`, raw RGBA piped into ffmpeg's `png` encoder) and the overlay filters that lay it on a card's backdrop with the last frame held.
- `look_sting.py`: a sting (#1245), the `transition` slot's template over a boundary: `sting_context` (what the template receives: `data.transition` and `data.shooters`), `sting_motion` (its frames over the boundary's length, keyed by `template_digest`) and `sting_overlay_filters` (the clip over the crossfaded video for the whole segment). Both MP4 renderers call it; a missing sting is a fade with a degradation.
- `overlay_still.py`: the letterbox / blur / dim trio under every held still, shared by the cards, the grid's summary and the single-shooter summary.
- `stage_summary_data.py` + `overlay_summary_cell.py`: what a stage summary knows (`TileStageData`, `load_stage_shots`) and says (`summary_groups`, the approved bands design), hoisted out of `compare/` so core code never imports from it; `build_summary_still` composes it full-frame.
- `summary_card.py`: the per-stage `<base>_summary.png` + held ProRes `<base>_summary.mov` beside the overlay MOV, for FCP editors -- the alpha overlay cannot extend the trim or blur the footage, so the result screen is a separate clip.
- Degradation policy, everywhere: no usable Chromium skips a card (a card is its text) but keeps a summary's blurred freeze without text; a render never fails because of a card. A missing head frame composes on the theme's surface colour.

**`music.py`** -- The user's own music on a rendered match video (spec 2026-12-28).
- Tracks are files on this computer: `<user_config_dir>/music/<slug>-<12hex>.flac` plus a `.json` with label, length and loudness. Desktop only (`ui/music_api.py`, every route in `LOCAL_ONLY_ROUTES`); hosted keeps no copy of anybody's music.
- `envelope` is pure: the level over the export's clock from each stage's beep and last shot (`TimelineEntry.beep` / `action_end`), down before the beep and back after the last shot.
- `place_music` is pure too: a `MusicAnchor` puts one moment of the song on the start, a stage's beep or a time in the video, and is resolved against the timeline that was written, so a card that was skipped moves nothing. A beep that is not in the video falls back to the start and says so (page and result). `levels` is the one gain curve (loudness, volume, fades, `envelope`), used by the mix and by the page.
- `POST /api/shooters/{slug}/export/plan` (`ui/export_plan.py`) answers the timeline of an export before it is rendered, with the song's place and levels. The Export page draws it (`components/export/MusicStrip`) and plays it (`lib/mixPlayer`: the stages' audio and the song decoded on one `AudioContext` clock; the song in 20 s parts from `/api/music/{id}/part`). One shooter's MP4 only; the grid has a start point.
- `audio_dress.mix_music_in_place` mixes it in the pass after the render, with the Look's sounds, and sets the level: one measured gain and an oversampled limiter. An export without music is untouched by all of it. A mix that fails keeps the render, says so, and holds back the YouTube upload (`MatchExportResult.music_left_out`).
- A grid takes it too: `mp4_grid` writes the same timeline (the shared beep, the last shot of whoever fired last), and the music goes on the mix track only. The shooters' own tracks are copied, with names and default flag restated (`mp4_grid.grid_track_args`).

**`audio.py`** - Audio extraction and caching for multi-stage clips.
- `ensure_video_audio(...)`: Extract a stage's audio at 48 kHz mono; keyed per-stage per-video so reassignments don't reuse stale caches.
- `take_audio_path(...)` and `ensure_take_audio(...)`: Extract a whole-take audio at 8 kHz mono (lightweight); keyed by blake2s(storage_path) so it cannot collide with per-stage 48 kHz WAVs. Reuses the same extract/cache/storage-push pattern as per-stage audio.
- Peaks JSON (3000 bins): generated post-beep-detection for both per-stage (48 kHz) and whole-take (8 kHz) audio. Filenames encode the bin count.

**`ui/server.py`** - Multi-stage take overview and coverage management (issue #348 / #427).
- Take overview: Per-raw-video endpoints (`GET /api/shooters/{slug}/raw-videos/overview` and `GET /api/shooters/{slug}/raw-videos/peaks`) expose duration, per-stage beep status (found/none/pending), conflict list via `beep_windows.find_beep_conflicts()`, and peaks data.
- Coverage management: `PATCH /api/shooters/{slug}/raw-videos/coverage` edits the covers_stages list; `POST /api/shooters/{slug}/videos/suggest-coverage` proposes stages from a client-probed wall-clock span.
- When coverage is declared (attach with covers_stages, or edit via PATCH), the backend creates N StageVideos (one per covered stage) and enqueues windowed beep-detection jobs for each. Conflict detection flags carve-up errors for the take overview page.

**`splitsmith.mcp`** -- Model Context Protocol server (issue #211).
- Wraps splitsmith's pipeline as agent-callable tools so MCP-aware clients (Claude Desktop, Claude Code, IDE plugins) can drive a match end-to-end.
- Stateless: every tool takes `project_root` (path string) as its first arg so multiple agents can collaborate on the same project without an in-memory handle.
- Optional sandbox: `SPLITSMITH_MCP_ALLOWED_ROOT` (or `splitsmith mcp --allowed-root`) constrains every path argument.
- Tool surface (16 tools across read-only / write / detect / export categories) -- see the README for the full list. Detection tools (`detect_beep`, `detect_shots`, `trim_audit_clip`) are synchronous; `detect_shots` lazy-loads the CLAP/GBDT/PANN runtime once per server lifetime (mirror of the HTTP server's `_get_ensemble_runtime`).
- Companion skill: `skills/splitsmith-match/SKILL.md` is the Claude Code runbook that orchestrates the tools with HITL checkpoints (ambiguous video assignments, low-confidence beeps via `get_hitl_queue`, low-confidence shots).

**`report.py`** — Human-readable per-stage summary.
Format example:
```
Stage 3 — "Per told me to do it!"
Official time: 14.74s
Detected beep at: 12.453s
Detected last shot at: 27.182s (14.729s after beep) — matches official within 11ms ✓
Detected 16 shots.

Splits:
  Shot  1 (draw):       1.42s  ⚠ slow draw
  Shot  2:              0.21s  ✓
  Shot  3:              0.19s  ✓
  Shot  4 (transition): 1.34s
  ...

Anomalies:
  None.

Files:
  Video:  analysis/stage3_per-told-me-to-do-it_trimmed.mp4
  CSV:    analysis/stage3_per-told-me-to-do-it_splits.csv
  FCPXML: analysis/stage3_per-told-me-to-do-it.fcpxml
```

Anomaly detection:
- Beep-to-last-shot window differs from the timer's `time_seconds` by >100ms → flag, naming the shots after the one the timer caught, or a missed final shot.
- Any split <80ms → flag (likely double-detection).
- Any split >3s within the stage window → flag (likely missed shot, or just a long transition).
- Shot count differs significantly from typical IPSC stage round counts → informational note (we don't know exact round count).

**`compare/`** — Multi-shooter side-by-side FCPXML export. Reads N existing single-shooter `MatchProject` directories (all from the same match) and emits one FCPXML where each stage is a beep-aligned grid compound clip. Each shooter must already have per-stage lossless trims on disk.
- `manifest.py`: `CompareManifest` Pydantic model + `load_manifest` YAML loader. Validates `audio_from` matches a label, label uniqueness, and resolves relative paths against the manifest's parent dir.
- `project_loader.py`: `load_shooter` walks `MatchProject.stages`, derives the per-stage trim path via the same `_slugify` rule the per-stage exporter uses, and computes `beep_offset_in_clip = min(trim_pre_buffer_seconds, primary.beep_time)`. Stages without a primary, beep, trim, or marked `skipped` are omitted. A stage dropped for a *missing trim* is also recorded in `missing_trims`, which the CLI prints as a warning -- a black filler tile is otherwise indistinguishable from "this shooter didn't shoot the stage". A stage with no exported trim falls back (`CompareStageBundle.trim_source`): locally (desktop, CLI) to the shooter's full-resolution audit trim (`trimmed/stage<N>_cam_<id>_trimmed.mp4`) while it is current by the trim job's own reuse rule (`trim.audit_trim_matches`: the `.params.json` equals `trim.audit_trim_params` for the current beep, stage time and buffers, and the cut is not older than the source on this disk); on hosted, where storage keeps no full trim, the grid job cuts the stage trim from the source with the export's window and stream copy, for a confirmed beep only (`cut_from_source`). A stale audit trim counts as missing, and the 720p `_web.mp4` is never a fallback. Each stand-in is a degradation on the MP4 grid's result and a note in the stage's FCPXML marker. Both `load_shooter` and `load_shooter_from_match` apply the local rule, so it covers `compare export` too.
- `layout.py`: pure math. `choose_grid(roster_count)` picks the smallest of `{1up, 2up-h, 2up-v, 2x2, 3x3, 4x4}` that fits the full roster (sized for the manifest, not the present subset, so slot indices stay stable across stages). `compute_layout(...)` returns a `GridLayout` with `slots_per_label` (alphabetical) and `empty_slots` for filler placement.
- `filler.py`: `ensure_filler` shells out to ffmpeg (`-f lavfi -i color=c=black -an`) to produce a silent black mp4 sized to the longest tile in the stage. Filename encodes `(W, H, fps_num, fps_den, duration_ms)` so stages with matching geometry share one file.
- `emitter.py`: builds the FCPXML. Sequence format from the audio-source shooter; per-tile assets dedup formats via the same `formats_by_key` pattern as `fcpxml_gen.generate_match_fcpxml`. Slot 0 (alphabetically first present label) is the spine clip; others on lanes 1..N-1; filler tiles take later lanes. Beep alignment: `delta = round((max_beep - tile_beep) / fd)` so every tile's clip-local beep coincides at the same parent timeline frame. Audio: `<adjust-volume amount="-96dB"/>` on every tile except `manifest.audio_from`. Outer spine: one `<ref-clip>` per stage with a `<marker>` named `Stage N -- <name>`.
- `cli.py`: Typer sub-app exposing `splitsmith compare export <manifest>`.

**`camera_select.py`** — Per-shooter camera selection for trim and compare exports. A selector is a `camera_mount` ("chest") or a role ("primary" / "secondary"); resolution is mount-first so a user who tags mounts gets the obvious behaviour, with roles as the fallback for untagged projects.
- `resolve_camera(videos, camera)`: the video this selector names on one stage, or `None` when it isn't there (normal -- a cam was forgotten or its battery died -- and callers substitute the primary). Raises `CameraResolutionError` when the selector is *ambiguous* on the stage: two secondaries under `"secondary"`, or two videos wearing the same mount tag. Ingest order must never decide which camera the user gets.
- `validate_camera(stages_videos, camera)`: whole-project check, run once. Resolvable on at least one stage is enough; a value matching nothing anywhere is a typo or a stale config and fails loudly rather than silently exporting every tile from the primary.
- `parse_camera_overrides(pairs)`: parses the CLI's repeatable `SHOOTER=VALUE`.

**`match_trims.py`** — Trim-only export across every shooter in a match; produces the lossless per-stage trims a compare grid needs, from a beep and a stage time alone. No shot detection: the grid's emitter never reads shot data, and `exports.export_stage` treats a missing audit as zero shots.
- `plan_trims(...)`: pure -- reads each shooter's `project.json` and classifies, touching no media (it asks `MatchProject.source_present`, which never mirrors a hosted object). `--dry-run` therefore shows exactly what a real run would do.
- `run_trims(plan, ...)`: drives `exports.export_stage` with trim-only flags, one stage at a time. One stage's failure never ends the run.
- The permanent skip rules live in `ui.project.trim_blocker`, shared with the SPA's `ready_to_trim` and the per-stage export endpoint, so eligibility cannot drift between surfaces. `SkipReason` adds what only a planner sees: `source_unreachable`, `already_exported`, `camera_ambiguous`.

**`events.py`** -- pure. Stage events (movement / reload / activation regions on the audit doc, spec 2026-10-08) beside `coach.py`'s per-gap classes: lane validation, the once-per-stage reload seed (`seed_doc`, division capacity), and every derived figure (per-shot `moving`, exposed reload time, `stage_event_summary`); `lib/events.ts` is its TS twin over the shared `tests/fixtures/events/cases.json`.

**`share_card.py`** -- pure. Builds the `MatchCard` / `StageCard` models plus
their content hash. **Does not own the split rule** -- `coach.statistic_splits`
(issue #772) does; `stage_figures` only derives the draw and the mean of
whatever that shared helper returns, plus the two figures' provenance
(`"coach"` once a stage has any classified interval, `"threshold"` when it
falls back to the auto-classifier's split rule).

**`share_card_html.py`** -- pure. Card model to a 1200x630 HTML document.
No browser, no file I/O beyond resolving a bundled font path.

**`share_card_render.py`** -- rasterizes a card through
`overlay_raster.Rasterizer` and caches the PNG under a content-addressed
storage key (`card_hash`, over everything the card displays). Serves a
bundled plate if Chromium is absent.

**`ui/share_og.py`** -- hosted-only. Serves four route families on the
anonymous share surface:
- the card PNGs (`/api/share/{token}/og.png`, `/api/share/{token}/og/{slug}/{stage}.png`);
- a JSON `og-meta` route describing what a shell should render;
- the HTML shells (`/share/{token}`, `/share/{token}/results`,
  `/share/{token}/results/{slug}/{stage}`), which inject `og:*`/`twitter:*`
  meta tags into the SPA's `index.html` server-side, since crawlers do not
  run JavaScript.

The shells sit outside the middleware that pins a share's owner (`_share_alias`
only rewrites `/api/...` paths). Rather than resolve the token or impersonate
the owner a second time, a shell handler makes an in-process ASGI sub-request
back into the anonymous `og-meta` API -- token resolution and owner
impersonation have exactly one implementation, in `_share_alias`, and the
shell only ever touches the JSON that comes back.

`build_stage_card` heals legacy unclassified audit docs in memory and never
persists -- this route is share-only and must never mutate a doc an anonymous
caller reached through impersonation. What counts as "needs a heal" is
`coach.heal_unclassified`, shared with `get_stage_coach`, the compare payload
and the overlay renderer (#780); it returns whether the doc changed, which
only `get_stage_coach` -- the one caller on a writable surface -- acts on.

The `og:image` URL carries `?v=<card_hash>` as its freshness mechanism: a
re-audit changes the figures, which changes the hash, which changes the URL,
so a crawler refetches instead of an object write nobody's cached copy ever
points at.

**`ui/identity_media.py`** -- the logo where a render can read it: `ensure_local_logo` mirrors a hosted logo down like a trim (best effort), `resolved_identity_for` / `grid_identities` are what every export entry point calls.

**`comment_identity.py`** -- pure. Server-derived display names for
anonymous commenters, so the client never supplies one. `derive_handle`
turns the client's opaque `author_key` into a deterministic
`adjective noun NN` handle ("Prone Popper 47") via `HMAC(secret, key)`
indexed into a curated IPSC wordlist; the secret
(`SPLITSMITH_COMMENT_HANDLE_SECRET`, falling back to a fixed dev value)
is what stops an attacker grinding keys offline to collide with an
existing handle. `hash_author_key` is the storage form of the key (plain
SHA-256 -- the input is already high-entropy client randomness, nothing
to brute-force). `author_handle` is denormalized onto each comment row
at write time, so rotating the secret never renames existing comments.

**`db/comments.py`** -- `CommentStore`, a per-owner store for public
timestamped comments (#comments). Constructed with the *match owner's*
user id, not the commenter's -- on an anonymous write that is the
tenant `_share_alias` impersonated, and it is what keeps this store's
shape identical to every other tenant store despite serving
unauthenticated callers. `match_comments` carries the same
`tenant_isolation` RLS policy as the rest of the tenant tables.
Deletion is soft (`deleted_at`) for everything except `purge_match`,
the one hard delete: it exists for match teardown, where a soft delete
would leave "delete my match" quietly keeping other people's text
about it -- wired into `ui/match_delete.py`'s `_delete_hosted` cascade,
between the state-docs step and the registry-row step.

**`ui/comments.py`** -- request/response models (`CommentCreateRequest`,
`CommentOut`, the owner-only `CommentOwnerOut`) and `to_out`, the single
projection point that keeps `author_key_hash` / `share_token_id` off
the anonymous-safe response type. The comment routes themselves live in
`ui/server.py`, reachable both by the owner (via the
`/api/matches/{match_id}/...` alias) and anonymously (via
`/api/share/{token}/...`, admitted only through a comment-scoped token
-- see CLAUDE.md's share-link section for the two-allowlist design).

### Author codes

Every comment carries an `author_code`: six Crockford-base32 characters
derived by HMAC from the author's account id (signed-in) or hashed
browser key (pseudonymous), never from the raw identifier. It is
denormalized onto the row at write time for the same reason
`author_handle` is -- rotating the handle secret must not re-identify
historical authors.

It exists because a display name is self-chosen: an account can set
theirs to another commenter's, including a generated pseudonym. The code
is always in the DOM and in a tooltip. For a reader who cannot moderate,
it renders visibly only when two distinct codes in one thread normalize
to the same name (`lib/authorAmbiguity.ts`); for the match owner it is
always visible, as the label on a detail trigger they can expand to see
every name that code has posted under, which is the signal a rename
leaves.

That aggregate is match-scoped and owner-only (`GET
/api/match/comment-authors`, absent from `_SHARE_PATH_RE`). Aggregating
an author across matches would reveal that they commented on other
people's share links.

## Data structures

```python
# Pydantic models in config.py

class StageData(BaseModel):
    stage_number: int
    stage_name: str
    time_seconds: float
    scorecard_updated_at: datetime

class Shot(BaseModel):
    shot_number: int          # 1-indexed
    time_absolute: float      # seconds from audio start
    time_from_beep: float     # seconds from beep
    split: float              # seconds since previous shot (or from beep for shot 1)
    peak_amplitude: float
    confidence: float         # 0.0 to 1.0
    notes: str = ""

class StageAnalysis(BaseModel):
    stage: StageData
    video_path: Path
    beep_time: float
    shots: list[Shot]
    anomalies: list[str]

class RawVideo(BaseModel):
    """One uploaded raw video file attached to a match.
    
    A raw video is the original camera recording the user uploaded once;
    a single 30-minute head-cam clip typically covers multiple stages.
    StageVideo entries are the per-stage references that point at this
    raw via storage_path - N:1 relationship (many StageVideos can
    resolve to the same RawVideo when one source covers multiple stages).
    """
    original_filename: str
    size_bytes: int = 0
    sha256: str | None = None              # populated on hosted uploads
    uploaded_at: datetime
    storage_path: str                      # project-relative or absolute path
    covers_stages: list[int]               # stage numbers this take spans
    duration_seconds: float | None = None  # backfilled by detect-beep worker
    recorded_start: datetime | None = None # wall-clock UTC, backfilled from
                                           # st_birthtime or mtime - duration

class StageVideo(BaseModel):
    """One video file assigned to a stage.
    
    Assigned videos hash "<path>#<stage_number>" so one source file
    covering N stages yields N distinct video_ids (per-video API routes
    and cache filenames stay collision-free).
    """
    path: Path
    role: Literal["primary", "secondary", "ignored"]
    beep_time: float | None = None
    beep_window: tuple[float, float] | None = None  # (start_s, end_s)
                                                    # into source file
    beep_window_source: Literal["scoreboard",
                                "sequential",
                                "manual"] | None = None
    stage_number: int | None = None        # stamped by MatchProject,
                                           # feeds video_id computation
    # ... other fields
```

## Configuration

Defaults live in code; users can override via `config.yaml` in the working directory.

```yaml
beep_detect:
  freq_min_hz: 2000
  freq_max_hz: 5000
  min_duration_ms: 150
  min_amplitude: 0.3

shot_detect:
  min_gap_ms: 80
  onset_delta: 0.07          # librosa onset_detect delta param
  pre_max_ms: 30
  post_max_ms: 30

video_match:
  tolerance_minutes: 15
  prefer_ctime: true

output:
  trim_buffer_seconds: 5.0
  fcpxml_version: "1.10"
  split_color_thresholds:
    green_max: 0.25
    yellow_max: 0.35
    transition_min: 1.0      # splits above this aren't colored as splits
```

## Testing

Every detection module gets fixture-based tests. Fixtures live in `tests/fixtures/` as short audio/video clips with hand-labeled ground truth in adjacent JSON files.

```
tests/fixtures/
├── beep_only.wav
├── beep_only.json          # {"beep_time": 1.234}
├── stage_short.mp4
├── stage_short.json        # {"beep_time": ..., "shots": [...]}
└── ...
```

Tests assert detection within tolerance (e.g., shot timestamps within ±15ms of ground truth). Run with `uv run pytest`.

## CLI design

Using Typer:

```bash
# Batch process
splitsmith process \
    --videos PATH \
    --stages PATH \
    --output PATH \
    [--config PATH] \
    [--no-trim] \
    [--no-fcpxml] \
    [--no-csv]

# Single stage
splitsmith single \
    --video PATH \
    --time SECONDS \
    --output PATH \
    [--stage-name TEXT] \
    [--config PATH]

# Detect-only (just print results, no files)
splitsmith detect \
    --video PATH \
    --time SECONDS

# Regenerate FCPXML from a CSV (after manual edits)
splitsmith fcpxml \
    --csv PATH \
    --video PATH \
    --output PATH

# Multi-shooter comparison: render N shooters' beep-aligned trims as
# a per-stage grid into one FCPXML.
splitsmith compare export PATH/TO/manifest.yaml

# One shooter's stitched match video from finished per-stage exports:
# FCPXML, FCP7 XML or a rendered MP4 with generated cards and summaries.
splitsmith match export PATH/TO/match --shooter SLUG --format mp4 \
    [--titles slate|lower-third|none] [--title-page] [--title-info TEXT] \
    [--closing-card] [--summary-hold SECONDS] [--intro PATH] [--outro PATH]
```

The `fcpxml` regeneration command matters — the user will manually fix detection errors in the CSV and want to rebuild the timeline.

The `compare` command reads N existing single-shooter projects (each with per-stage lossless trims already exported) plus a manifest YAML naming them, and emits one FCPXML where each stage is a beep-aligned grid compound clip. See `compare/` under module responsibilities for the per-module breakdown and `examples/compare-bromma-classifier-2026.yaml` for an annotated manifest.

`splitsmith match trims <match>` produces those per-stage trims for every shooter in a match folder directly from a beep and a stage time -- shot detection is not required. Run it before `compare export` when a match hasn't been through the full audit pipeline yet.

## Error handling principles

- Fail loudly on missing inputs, unsupported video formats, missing ffmpeg.
- Soft-fail per stage during batch: if stage 3 errors, log it and continue to stage 4.
- Always write a report file even on partial success — the report is the audit trail.
- Use `rich` for output: progress bars, colored warnings, formatted tables.

## What NOT to add (yet)

- ML-based shot classification.
- Direct upload to YouTube / cloud storage.
- Web UI.
- Real-time analysis modes.
- Auto-suggesting training drills based on splits.

These might be valuable later but are explicitly out of scope for v1. Ship the boring useful core first.

## Production UI v1 (issue #11/#12) — match-project on-disk layout

The production UI (`splitsmith ui --project PATH`) treats a *match* as the persistence unit. A match project is a directory on disk with a fixed layout; the UI is just a view over it. Videos can be added to an existing match at any time (head-cam now, bay-cam from a friend a day later) without invalidating prior audit work — the model is intentionally append-friendly.

### Directory layout

```
<project-root>/
  project.json              # MatchProject metadata + per-stage index
  raw/                      # original video files (or symlinks)
  audio/                    # extracted .wav cache
                            # per-stage/per-video: stage<N>_cam_<video_id>*.wav
                            # per-stage peaks: stage<N>_cam_<video_id>*.peaks-*.json
                            # take-wide peaks (key = blake2s of storage_path): take_<key>.peaks-*.json
                            # take audio (8 kHz mono): take_<key>.wav
  trimmed/                  # per-stage trimmed MP4s (Sub 5 / #16)
                            # audit trim: stage<N>_cam_<video_id>_trimmed.mp4 (+ .params.json)
                            # its 720p faststart rendition for hosted playback: stage<N>_cam_<video_id>_web.mp4
  audit/                    # per-stage audit JSON (same shape as fixture format)
  exports/                  # CSV / FCPXML / report.txt
  scoreboard/               # cached SSI JSON + raw fetch responses
```

### `project.json` shape

Pydantic model `splitsmith.ui.project.MatchProject`. All writes go through `atomic_write_json` (temp file + `os.replace`) so a crashed save can never corrupt the file.

```jsonc
{
  "schema_version": 1,
  "name": "Tallmilan 2026",
  "created_at": "2026-04-30T08:10:32+00:00",
  "updated_at": "2026-05-01T19:28:21+00:00",
  "competitor_name": "Mathias",
  "scoreboard_match_id": "ssi-12345",
  "stages": [
    {
      "stage_number": 3,
      "stage_name": "Per told me to do it",
      "time_seconds": 14.74,
      "scorecard_updated_at": "2026-04-26T16:41:00+00:00",
      "skipped": false,
      "videos": [
        {
          "path": "raw/VID_20260426_162417.mp4",
          "role": "primary",
          "added_at": "2026-04-26T18:00:00+00:00",
          "processed": { "beep": true, "shot_detect": true, "trim": true },
          "beep_time": 12.453,
          "beep_window": [0.0, 60.0],
          "beep_window_source": "scoreboard",
          "notes": ""
        },
        {
          "path": "raw/baycam_friend.mp4",
          "role": "secondary",
          "added_at": "2026-04-28T09:14:00+00:00",
          "processed": { "beep": true, "shot_detect": false, "trim": true },
          "beep_time": 12.501,
          "beep_window": null,
          "beep_window_source": null,
          "notes": "bay cam from friend, added 2 days post-match"
        }
      ]
    }
  ]
}
```

### Per-video role and pipeline

| `role`    | beep detect | shot detect | trim |
|-----------|:-----------:|:-----------:|:----:|
| primary   |     ✓       |     ✓       |  ✓   |
| secondary |     ✓       |     —       |  ✓   |
| ignored   |     —       |     —       |  —   |

The **primary** is the audit truth — detection runs on its audio and audit JSON timestamps live on its timeline. **Secondaries** are alternate viewing angles; their beep is detected so they can be aligned to the primary by beep offset, but their shots are not detected (the primary's audit is the truth). **Ignored** videos are skipped entirely (warmups, neighbor-bay grabs).

The pipeline is **idempotent**: re-entering ingest only processes videos with `processed.* == false`. Adding a secondary to an audited stage runs only beep + trim for that file; the audit JSON is untouched.

### Accessibility (locked, see #21)

- **WCAG 2.2 Level AA** is the target across the production UI.
- **Color is never the only signal** (WCAG 1.4.1). Splits, statuses and audit markers all carry shape, glyph, or text in addition to color.
- **Color-blind safe palette** (Okabe-Ito derived) for split colors. Distinguishable under deuteranopia, protanopia, and tritanopia.
- `fcpxml_gen.py` emits band names as text (`[GREEN]` / `[YELLOW]` / `[RED]` / `[BLUE]`); FCP renders marker color from FCP-side preferences. The in-app palette and FCPXML output are decoupled.
- The `MarkerGlyph` component encodes audit-marker state by shape (filled triangle / outline triangle with strikethrough / dashed diamond) so users who can't perceive color can still distinguish detected / rejected / manual.
- `prefers-reduced-motion` is respected globally.

### Implementation status

Sub 1 (#12) shipped: `MatchProject` Pydantic model + atomic write, FastAPI backend, React + Vite + shadcn/ui SPA, locked design tokens with `/_design` visual spec, app shell, dark/light/system theme toggle.

Sub 2 (#13) shipped: ingest screen + supporting backend.

- `MatchProject.unassigned_videos` plus helper methods: `import_scoreboard`, `register_video` (symlinks into `<project>/raw/`, falls back to copy on systems without symlink support), `assign_video` (move between stages or back to unassigned, with primary-demotion semantics), `auto_match` (runs `video_match.py` heuristic, returns suggestions without mutation).
- API: `POST /api/scoreboard/import`, `POST /api/videos/scan`, `POST /api/videos/auto-match`, `POST /api/assignments/move`. Scoreboard import refuses overwriting existing stages by default (would orphan video assignments) — caller passes `overwrite=true` to force.
- Ingest screen: drop SSI JSON, scan a folder of videos by path, see auto-suggested primary assignments, drag/click to reassign, mark as ignored, unassign back to tray, conflict highlighting on duplicate primaries.

Subsequent sub-issues fill in the audit screen (#15), short-GOP trim (#16), and analysis/export (#17).

### Stage-list editing (#521)

Stage lists are editable after creation via `PUT /api/match/stages`. The request carries the full desired list, not a patch -- the server diffs it against `Match.stages` to compute what was added, removed, and renamed. The edit is match-level and fans out to every shooter, because per-shooter stage lists have to stay aligned with the match's.

Because the diff is against `Match.stages`, the editor reads `Match.stages` too, via `GET /api/match/stages`. A shooter's `project.stages` is a different document and is not a substitute: linking a scoreboard rewrites `match.stages` with the scoreboard's names and `stage_rounds` while leaving each shooter project on its placeholder names, and no later sync closes that gap. Submitting a shooter's copy therefore reads as a rename of every stage, reverting names and stripping `stage_rounds` -- which the ensemble consumes as the `expected` prior.

The fan-out is not atomic: a lost optimistic lock on shooter N's save returns 409 with shooters 1..N-1 already written and the match document untouched. Applying an edit is therefore idempotent -- both append paths skip a `stage_number` the target list already holds -- so an identical retry cannot give a shooter two entries sharing one number, and one artifact key.

Derived caches are resolved per shooter, at `<match_root>/shooters/<slug>/{audio,trimmed}/`. There is no single root for the purge to walk.

`stage_number` is stable for a stage's lifetime -- not permanent. Nothing renumbers an existing stage while it lives, but contiguous renumbering and reordering are intended future work that this design defers rather than precludes. Removing a stage therefore leaves a gap: removing stage 3 from 1-6 yields 1, 2, 4, 5, 6. A stage added afterward is allocated from `Match.next_stage_number`, a monotonic counter persisted on the match document; it only ever increases, so a freed number is never handed out again. A match document predating the field backfills it from `max(stages) + 1` on its first edit. That non-reuse is a property of the counter, not of leaving gaps -- computing `max(stages) + 1` fresh on every add would hand a freed number straight back out whenever the removed stage happened to be the highest-numbered one.

Non-reuse is what lets this ship without an artifact-migration engine: every per-stage artifact is keyed on `stage_number` (`audit/stage<N>.json`, `stage<N>_cam_*.wav`, `stage<N>_cam_*_trimmed.mp4`), so never renumbering a live stage is what keeps the audit progress on stages the user didn't touch intact. It also means a worker write that lands after a removed stage's artifacts are purged is inert rather than a correctness bug -- the number can never be read back as belonging to a live stage -- which is why this feature ships with no job cancellation (see #645).

Removing a stage releases its videos to `unassigned_videos` on every shooter (uploaded footage is never deleted -- in a hosted deployment it may be the user's only copy) and deletes that stage's audit doc plus derived caches.

## Accounts

### Account display name

`users.display_name` is set through `PATCH /api/me` from the `/account`
page, and is the name published on comments the account posts on other
people's shared stages. It is optional: an account with no name comments
under a server-derived pseudonym instead, and splitsmith never publishes
an account's email address.

Validation lives in `splitsmith.display_name.normalize_display_name`
(NFC, whitespace-collapsed, no control characters, 60 characters). A
blank name normalizes to `NULL`, never `""` -- the comment attribution
branch falls back on a blank name, and an empty string would publish an
empty author. Tab is deliberately exempt from the control-character
refusal and collapses as whitespace instead of being rejected -- it is
the only control character a person plausibly types into a text field.

## Hosted deployment: self-hosted workers

The production server supports registering home Docker boxes as compute workers alongside
the Cloud Run worker job. Self-hosted workers run the same Procrastinate worker code against
Neon and R2 directly (direct-DB model), so no new job transport is needed. The dispatcher
wakes the preferred available tier first; the Cloud Run job is the fallback.

### Registration

An admin (any email in `SPLITSMITH_ADMIN_EMAILS`) opens the Workers admin page, names a
worker, and submits the form. The server creates a pending `workers` row and returns a
one-time registration token (shown once in the dialog) plus a copy-paste `docker run`
command.

The agent runs on the home box with that token:

```
docker run -d --restart unless-stopped \
  -v splitsmith-agent:/data \
  <IMAGE> agent \
  --server-url https://my.splitsmith.app \
  --token <REGISTRATION_TOKEN>
```

The agent calls `POST /api/workers/register` once, exchanging the token for a permanent
worker token and direct Neon and R2 credentials (the R2 keys are the worker job's; the
database role is the agent's own, `splitsmith_agent`, separate from the API's). Both are
persisted to the state dir (`agent.json`, mode 0600). Subsequent starts
reuse that file; `--token` is not needed again.

**Credential-revocation limitation.** Deleting a worker in the admin UI revokes its
channel and worker tokens but does not invalidate the Neon or R2 credentials the agent
already downloaded. Real revocation requires rotating those at the provider (Neon
role password via `scripts/db_roles.py rotate`, R2 access keys), then re-registering the
remaining boxes, which hold the bundle they were given.

### Wake channel

Production uses the bucket marker (`SPLITSMITH_WAKE_CHANNEL=r2`): when a compute job is
enqueued the server writes a small marker object to the storage bucket, and each agent
HEADs it every 30 s and drains when its ETag changes. Nothing holds a connection to the
serve instance, so serve (on Cloud Run) and Neon both scale to zero between jobs; pickup
takes up to the poll interval. The agent learns the channel from its registration bundle.

The original channel, still the default when `SPLITSMITH_WAKE_CHANNEL` is unset, is a
long-lived outbound SSE connection to `GET /api/workers/channel` authenticated by the
worker token, on which the server pushes a `wake` event per enqueue. It needs no inbound
port either, but the open connection keeps serve running for as long as a box is
connected, which on Cloud Run is billed around the clock.

Either way the agent runs one drain (`run_worker(wait=False)`) per wake, then releases the
Neon connection.

### Dispatch policy

The `workers` table holds every compute target, including the Cloud Run worker job
(seeded automatically as `kind='cloud_run'` when `SPLITSMITH_WORKER_JOB` names it). Each
row has `enabled` (bool) and `priority` (int, higher fires first; self-hosted default 1000,
the Cloud Run job 100).

On enqueue, the dispatcher:

1. Groups enabled, registered targets by priority into tiers and takes the top tier.
2. Wakes each target in the tier - self-hosted via the bucket marker (or the SSE
   channel), the Cloud Run job by starting an execution (`jobs.run`, authenticated with
   serve's service account).
3. If the top tier had no available target (no connected home agent on SSE; the marker
   cannot tell, so it always counts as delivered), falls through to the next tier
   immediately.
4. If a wake was delivered but no Procrastinate heartbeat appears within the grace window
   (default 90 s), escalates to the next tier.

Disabling a target (including the Cloud Run row) prevents the dispatcher from waking it. A
connected but disabled agent receives a `disabled` event and idles without draining.

### Env vars

| Var | Used by | Default | Purpose |
| --- | --- | --- | --- |
| `SPLITSMITH_ADMIN_EMAILS` | serve | (none) | Comma-separated list of admin email addresses; a user is admin iff their authenticated email matches (case-insensitive). Required to access `/admin/workers`. |
| `SPLITSMITH_AGENT_STATE_DIR` | agent | `/data` | Directory where the agent persists `agent.json`. Mount a named Docker volume here so the agent survives container restarts without re-registering. |
| `SPLITSMITH_AGENT_IMAGE` | serve | `ghcr.io/mandakan/splitsmith:latest` | Docker image tag shown in the register dialog's copy-paste command. Swap to a locally built tag if not pulling from the registry. |

## References

- librosa onset detection: https://librosa.org/doc/main/generated/librosa.onset.onset_detect.html
- FCPXML format reference: https://developer.apple.com/documentation/professional_video_applications/fcpxml_reference
- ffmpeg lossless cutting: https://trac.ffmpeg.org/wiki/Seeking
