# Manual create: folder picker, remembered location, results PDF import: Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** The Manual tab of Create match picks its folder like the Scoreboard tab, both tabs remember the last parent folder in the global user config, and Manual can load an SSI "Results per stage and division" PDF and create the match with chosen shooters.

**Architecture:** A pure text parser (`ssi_results_pdf.py`) turns the PDF's extracted text into a Pydantic report; a stateless route returns it to the SPA; `create-manual` accepts a list of shooters with per stage results and writes them through Stage details' `apply_rows`. The remembered folder is one `GlobalPrefs` field written by the server on every local create.

**Tech Stack:** Python 3.11, FastAPI, Pydantic, `pypdf` (new, approved), React + vitest.

**Spec:** `docs/superpowers/specs/2026-12-20-manual-create-import-design.md`

## Global Constraints

- `uv` only. `pypdf` goes in base `dependencies`, not an extra.
- Stored paths are `as_posix()`.
- Hosted never reads or writes the remembered folder; the settings route 404s hosted.
- New route declares `Depends(require_feature(Feature.create_match))`.
- No real competitor names in the repo. Test text uses invented names.
- After any route or model change: `uv run python scripts/export_openapi.py`, then `pnpm gen:api` in `src/splitsmith/ui_static`, commit both.
- SPA copy: ASCII, no dash punctuation. New SPA files follow `.claude/rules/ui-budget.md` (read it before Task 5).
- Black line length 110, ruff clean.

## Review Focus

1. A PDF exported with SSI set to English: headers differ, structure does not. Must parse. (Task 2 test.)
2. A PDF with no text layer, an encrypted one, or another SSI report: one 400 with the spec's message, never a 500. (Task 3 test.)
3. A competitor missing from some stages (DQ, DNF): those stages get no time, the shooter still imports. (Task 2 and Task 4 tests.)
4. The remembered folder is on an unplugged drive: `exists` false, create disabled until a folder is picked, nothing recreated. (Task 1 and Task 5 tests.)
5. Two competitors with the same name: both listed, told apart by competitor number and division, both importable. (Task 6 test.)

---

### Task 1: Remembered parent folder

**Files:**
- Modify: `src/splitsmith/user_config.py` (`GlobalPrefs`)
- Modify: `src/splitsmith/ui/server.py` (settings route beside `/api/settings/scrub`; a helper)
- Modify: `src/splitsmith/ui/match_api.py` (both create handlers call the helper after `_register_match_at`)
- Test: `tests/test_create_match_settings.py`

**Interfaces:**
- Produces: `GlobalPrefs.last_match_parent_dir: str | None = None`
- Produces: `_server._remember_match_parent(target: Path) -> None` (no-op hosted; saves `target.resolve().parent.as_posix()`)
- Produces: `GET /api/settings/create-match -> CreateMatchSettings{parent_dir: str, exists: bool, remembered: bool}`. Unset: `parent_dir` is `(Path.home() / "Splitsmith").as_posix()`, `remembered` false, `exists` true (the default is created on demand, as today). Set: `exists` is `_is_dir_with_timeout(path)`.

- [ ] **Step 1: Failing tests** (local app fixture as in `tests/test_stage_details_api.py`, `SPLITSMITH_HOME` at `tmp_path`):
  - `test_default_when_nothing_remembered`: `remembered is False`, `parent_dir` ends with `/Splitsmith`.
  - `test_manual_create_remembers_parent`: POST create-manual with `project_folder=tmp_path/"m"/"one"`; GET returns `parent_dir == (tmp_path/"m").as_posix()`, `exists True`, `remembered True`.
  - `test_missing_remembered_folder_reports_not_exists`: save prefs naming `tmp_path/"gone"`; GET returns `exists False` and `tmp_path/"gone"` is still absent.
  - `test_hosted_route_is_404` (use the hosted fixture from `tests/test_hosted_create_target.py`).
- [ ] **Step 2:** Run `uv run pytest tests/test_create_match_settings.py -n0`; expect failures.
- [ ] **Step 3:** Implement the field, helper, route and the two calls.
- [ ] **Step 4:** Run the file again, plus `tests/test_user_config.py`; all pass.
- [ ] **Step 5:** Commit `feat(create): remember the last match parent folder`.

### Task 2: Results text parser

**Files:**
- Create: `src/splitsmith/ssi_results_pdf.py`
- Create: `tests/fixtures/ssi_results/report_sv.txt`, `report_en.txt` (invented names; shape copied from the sample: title page, `<DIVISION> Results per stage`, `Stage: N. Name`, header row, rows, footer lines, one table broken across a page with footer and header repeated)
- Test: `tests/test_ssi_results_pdf.py`

**Interfaces:**
- Produces:

```python
class ReportStage(BaseModel):
    stage_number: int
    stage_name: str
    max_points: float | None
    expected_rounds: int | None        # max_points / 5 when whole, else None

class ReportStageResult(BaseModel):
    stage_number: int
    time_seconds: float | None         # None for 0.00
    points: int
    hit_factor: float
    stage_pct: float

class ReportCompetitor(BaseModel):
    number: int
    name: str
    division: str                      # "Open Major", "Production Optics"
    power_factor: Literal["minor", "major"]
    category: str | None               # None for "-"
    results: list[ReportStageResult]

class ResultsReport(BaseModel):
    match_name: str
    match_date: date | None
    stages: list[ReportStage]
    competitors: list[ReportCompetitor]

class NotAResultsReportError(ValueError): ...

def parse_results_text(text: str) -> ResultsReport
```

Row grammar: `rank pct stage_points hf points time number. name SIGN division rest`. Split the tail at the last occurrence of ` +<Division>` or ` -<Division>` where `<Division>` is the current section's division name, case-insensitive; everything before is the name, the cell after is category/class/ICS (the category may be glued on as `-`: `-Pistol Caliber Carbine Optics- U`). Division display name: section name title-cased, plus " Major" for `+`, plus " Minor" for `-` only in Open, Standard, Classic, Revolver. Title page: the first non-footer line is the report title, the next the match name, the next an ISO date if it parses. Lines containing `https://shootnscoreit.com --` are footers. A line that is neither a section, a stage, a row nor a footer is a header row and is skipped. Validation: at least one stage and one competitor, and `abs(points / time - hf) <= 0.001` on every row with a time; else `NotAResultsReportError`.

- [ ] **Step 1: Failing tests** on the fixtures:
  - `test_reads_match_stages_and_competitors`: name, date, stage count, stage names, `expected_rounds` (max 60 gives 12, 135 gives 27), competitor count.
  - `test_power_factor_and_division_names`: `+Open` gives `("Open Major", "major")`, `-Open` gives `("Open Minor", "minor")`, `-Production Optics` gives `("Production Optics", "minor")`.
  - `test_multi_word_name_and_run_together_division`: a row `7. Kim Berg Example Sports AB -Pistol Caliber Carbine Optics- U` gives name `Kim Berg Example Sports AB`, category None.
  - `test_table_broken_across_pages_keeps_its_stage`.
  - `test_zero_time_is_no_time`.
  - `test_competitor_missing_a_stage_has_fewer_results`.
  - `test_english_headers_parse_the_same` (report_en gives a report equal to report_sv).
  - `test_other_text_is_refused` and `test_hit_factor_mismatch_is_refused`: `NotAResultsReportError`.
- [ ] **Step 2:** Run, expect failures.
- [ ] **Step 3:** Implement.
- [ ] **Step 4:** Run, pass. Also run the parser once on the owner's real PDF text from the scratchpad (not committed) and confirm 6 stages, 57 competitors, no competitor whose name ends in a company-less stray word from the next cell.
- [ ] **Step 5:** Commit `feat(import): parse the SSI results per stage report`.

### Task 3: PDF bytes and the import route

**Files:**
- Modify: `pyproject.toml`, `uv.lock` (`uv add pypdf`)
- Modify: `src/splitsmith/ssi_results_pdf.py`
- Modify: `src/splitsmith/ui/match_api.py`
- Modify: `src/splitsmith/ui/route_scope.py` if its tables require the new route (its tests say so)
- Test: `tests/test_results_pdf_import_api.py`

**Interfaces:**
- Consumes: `parse_results_text`, `NotAResultsReportError`.
- Produces: `parse_results_pdf(data: bytes) -> ResultsReport` (`pypdf.PdfReader`, plain `extract_text()` per page, joined; any pypdf error or empty text raises `NotAResultsReportError`). `pypdf` is imported inside the function so the slim import surface check stays green.
- Produces: `POST /api/match/import/results-pdf`, multipart `file` (the `upload_event_logo` pattern), `response_model=ResultsReport`. Over 5 MB: 413. `NotAResultsReportError`: 400 with detail `This is not a Results per stage and division PDF from Shoot'n Score It.`

- [ ] **Step 1: Failing tests.** A helper in the test builds a PDF from `report_sv.txt` (Playwright `page.pdf()` of a `<pre>` per page; mark `integration` if the suite's Playwright tests are) and:
  - `test_pdf_round_trip`: route returns the same report `parse_results_text` gives.
  - `test_not_a_pdf_is_400`, `test_pdf_without_text_is_400` (a PDF of an empty page), `test_oversize_is_413`.
  - `test_hosted_needs_create_match_feature` (pattern in `tests/test_access_gates.py`).
- [ ] **Step 2:** Run, fail. **Step 3:** Implement. **Step 4:** Run, pass; run `uv run python scripts/ci/assert_slim_import_surface.py`.
- [ ] **Step 5:** Commit `feat(import): results PDF import route`.

### Task 4: create-manual takes shooters with results

**Files:**
- Modify: `src/splitsmith/ui/server.py` (`CreateMatchManualRequest` and friends)
- Modify: `src/splitsmith/ui/match_api.py` (`create_match_manual`)
- Test: `tests/test_create_manual_shooters.py`

**Interfaces:**
- Produces:

```python
class CreateMatchShooterResult(BaseModel):
    stage_number: int
    time_seconds: float | None = None
    stage_points: float | None = None
    hit_factor: float | None = None
    stage_pct: float | None = None

class CreateMatchShooter(BaseModel):
    name: str
    division: str | None = None
    power_factor: Literal["minor", "major"] | None = None
    results: list[CreateMatchShooterResult] = []
```

- `CreateMatchManualRequest`: add `shooters: list[CreateMatchShooter] = []`; `primary_shooter` becomes optional and means one shooter without results. Neither given: 400 `at least one shooter is required`. Remove `club`, `match_type`, `default_division`; remove `target_type` from `CreateMatchStageDraft` (the server never stored any of them).
- Per shooter, in request order: mint slug with `taken=set(match.shooters)`, seed the legacy project as today, set `competitor_division = division`, then when `results` is non-empty call `stage_details_api.apply_rows(legacy, StageDetailsRequest(power_factor=..., rows=[...]))` with `manual` listing the score fields that are not None. Results naming a stage the match lacks: 400 (the `ValueError` text).

- [ ] **Step 1: Failing tests:**
  - `test_two_shooters_with_results`: two shooters, three stages; each project has `competitor_division`, `power_factor`, stage times, `scorecard.stage_points/hit_factor/stage_pct` with those fields in `manual`.
  - `test_missing_time_leaves_stage_untimed`: `time_seconds None` gives stored `0.0`, `time_seconds_manual False`.
  - `test_primary_shooter_still_works`, `test_no_shooter_is_400`, `test_result_for_unknown_stage_is_400` (and no `match.json` left behind is not required; say so in the test name only if true).
  - `test_same_name_twice_gets_two_slugs`.
- [ ] **Step 2:** Run, fail. **Step 3:** Implement. **Step 4:** Run, pass, plus `tests/test_hosted_create_target.py tests/test_stage_details_api.py`. Export OpenAPI and `pnpm gen:api`.
- [ ] **Step 5:** Commit `feat(create): manual create takes several shooters with results`.

### Task 5: Shared folder block, both tabs start from the remembered folder

**Files:**
- Create: `src/splitsmith/ui_static/src/components/match/ProjectFolderField.tsx` and `.test.tsx`
- Modify: `src/splitsmith/ui_static/src/pages/CreateMatch.tsx`, `src/splitsmith/ui_static/src/lib/api/match.ts`, `lib/api.ts` (alias for `CreateMatchSettings`)
- Test: `src/splitsmith/ui_static/src/pages/CreateMatch.test.tsx`

**Interfaces:**
- Produces: `api.getCreateMatchSettings(): Promise<CreateMatchSettings>`
- Produces: `<ProjectFolderField hostedMode matchName value onChange />` where `value`/`onChange` carry `{ projectFolder: string | null, valid: boolean }`. It owns: loading the settings, the parent folder row with Change (the existing `FolderPicker` call), the folder name input with the existing slug rules and duplicate check (move `validateSlug`, `existingLeaves` loading and `projectFolderPath` out of `ScoreboardVariant` unchanged), the "Will create" line. When `exists` is false it shows `Folder not found: <path>. Pick where matches go.` and reports `valid: false` until a folder is picked. Hosted: only the name input, `projectFolder: null`.
- `ScoreboardVariant` and `ManualVariant` both render it and drop their own folder state and the `~/Splitsmith` constants. Manual's submit is disabled while `valid` is false.

- [ ] **Step 1: Failing tests:** field shows the remembered parent; missing folder shows the notice and `valid false`, picking one clears it; Manual tab renders a "Change..." button and no free text folder input; hosted renders no parent row.
- [ ] **Step 2:** `pnpm test -- ProjectFolderField CreateMatch`, fail. **Step 3:** Implement. **Step 4:** tests, `pnpm typecheck`, `pnpm lint` pass.
- [ ] **Step 5:** Commit `feat(create): one folder block for both create tabs`.

### Task 6: Import and shooter selection on the Manual tab

**Files:**
- Create: `src/splitsmith/ui_static/src/lib/resultsImport.ts` and `.test.ts`
- Create: `src/splitsmith/ui_static/src/components/match/ImportedShooterList.tsx`
- Modify: `CreateMatch.tsx` (`ManualVariant`), `lib/api/match.ts`, `lib/api.ts`
- Test: `CreateMatch.test.tsx`

**Interfaces:**
- Produces: `api.importResultsPdf(file: File): Promise<ResultsReport>` (FormData, as `uploadEventLogo`).
- Produces in `resultsImport.ts`: `orderCompetitors(report, ownName: string | null): ReportCompetitor[]` (own row first when the name matches case-insensitively, then by division, then name) and `toShooters(report, pickedNumbers: Set<number>): CreateMatchShooter[]`.
- `ManualVariant`: an "Import results PDF" button (file input, `accept="application/pdf"`) above section 01 with the line "or fill in by hand". On success: name, date and stages replace the form (after `useConfirm` when the user already typed a stage name or a shooter), and section 03 becomes the shooter list: search box over name and division, a checkbox row per competitor showing `number. name` and division, a "N of M" count, own row preselected. Typed shooters stay possible through "Add shooter" (name plus division select). Submit sends `shooters` (picked imported ones, then typed ones). Remove the Club, Type, Default division and Target type controls. Create is disabled with no shooter. Import errors show the server's detail through the page's `onError`; the form is left as it was.

- [ ] **Step 1: Failing tests:** `orderCompetitors` puts the own name first; `toShooters` maps results and power factor; two same-name competitors both appear and both submit; page test: import fills name, date and stages, preselects the own row, submit body carries `shooters` with results; a 400 leaves typed values in place.
- [ ] **Step 2:** fail. **Step 3:** implement. **Step 4:** `pnpm test`, `pnpm typecheck`, `pnpm lint` pass.
- [ ] **Step 5:** Commit `feat(create): import an SSI results PDF on the manual tab`.

### Task 7: Release note, full checks, the rendered page

- [ ] **Step 1:** Add the `whats_new.json` entry with the `whats-new` skill; `uv run pytest tests/test_whats_new.py -n0`.
- [ ] **Step 2:** `uv run pytest` (full), `uv run ruff check .`, `uv run black --check .`, `tests/test_openapi_export.py` green; SPA `pnpm test && pnpm typecheck && pnpm lint && pnpm build`.
- [ ] **Step 3:** Start the server unbound with `SPLITSMITH_HOME` at a scratch dir and `SPLITSMITH_AUTO_SYNC=0`, open `/pick/new`, Manual tab: screenshot empty, after importing the owner's real PDF (from the uploads folder, never copied into the repo), and after create. Create a second match and confirm the parent folder is prefilled. Read the screenshots.
- [ ] **Step 4:** One review pass over the whole branch (`/code-review`), fix findings, commit.
- [ ] **Step 5:** Push, open the PR, watch CI, merge on green.
