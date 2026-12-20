# Manual create: folder picker, remembered location, results PDF import

Date: 2026-12-20. Approved in conversation by the owner.

## Intent

Creating a match by hand is slower than it should be. The Manual tab has a
bare text field for the folder, nothing remembers where matches go, and
every stage and shooter is typed. Shoot'n Score It (SSI) lets any user
export "Results per stage and division" as a PDF, and that file holds
most of what the form asks for.

## Goals

- Manual gets the same parent folder picker and folder name field as the
  Scoreboard tab.
- The parent folder of the last created match is remembered in the global
  user config, so the desktop app and `splitsmith ui` share it.
- The Manual tab can load the SSI results PDF, fill in match, stages and
  roster, and let the user choose which shooters join the project.
- Form fields the server throws away are either saved or removed.

## Non-goals

- JSON file import in the create flow (stays in #522).
- Hits per stage (A/C/D/M): the PDF does not carry them. Stage details
  keeps its paste for that.
- Other SSI report types. They get a clear refusal.
- Linking the match to a scoreboard match id. The PDF has none.

## Anti-goals

- A half-filled form after a failed import.
- Real competitors' names in the repo. Tests use invented names.
- Silently recreating a remembered folder that is gone (an unplugged
  drive would get a stray directory tree).

## Approaches considered

1. **Paste the results table.** Reuses the Stage details parser, but
   covers one shooter and no match details.
2. **JSON file import (#522).** The parser exists, but SSI offers no such
   download to a normal user.
3. **Results PDF import (picked).** It is the export the owner can
   actually get, it holds every shooter, and it needs no token, so it
   works hosted too. Cost: one new dependency, `pypdf` (approved).

Reading the PDF in the browser with pdf.js was dropped: far heavier than
a pure Python reader on the server.

## Design

### Remembered folder

- `GlobalPrefs.last_match_parent_dir: str | None`, stored `as_posix()`.
- Both create endpoints write it after a successful local create (the
  parent of the created folder). Hosted never reads or writes it.
- `GET /api/settings/create-match` returns `{parent_dir, exists}`.
  Unset means `~/Splitsmith`, expanded. `exists` false with a set value
  makes the page say the folder was not found and ask the user to pick;
  create stays disabled until they do.
- Both tabs start from it. The folder block (parent picker, name field,
  resolved path, duplicate name check) becomes one shared component.

### PDF parser

- New module `splitsmith/ssi_results_pdf.py`. A pure function takes the
  extracted text and returns a Pydantic `ResultsReport`: match name,
  date, stages (number, name, max points), competitors (number, name,
  division, power factor, category, per stage time, points, hit factor,
  percent). A thin wrapper extracts text from bytes with `pypdf`.
- What the sample showed (16 pages, 6 stages, 57 competitors):
  - Page 1: report title, match name, ISO date.
  - Sections `<DIVISION> Results per stage`, then `Stage: N. Name`, then
    rows `rank pct stage_points hf points time number. name sign+division
    cat cls [ics]`.
  - A table can break across pages: the footer line and the header row
    repeat mid table.
  - The name column is free text and can contain several words and a
    company name. Split the row at the sign plus the section's division
    name (case-insensitive), not by counting words from the right.
  - Long division names run into the next cell
    (`-Pistol Caliber Carbine Optics- U`).
  - Headers are localized (Swedish in the sample). Parse by structure
    (`Stage:` lines, numeric shape), not header words.
- `+` is major, `-` is minor.
- Max points of a stage is the stage points of its 100 percent row.
  Expected rounds is max points / 5 when that divides evenly, else
  empty. Editable in the form.
- Time 0.00 is "no time", not a real time.
- Checks before accepting: at least one stage and one competitor, every
  row's points / time within 0.001 of its hit factor (skipping zero
  times). Otherwise raise one typed error; the API answers 400 with
  "This is not a Results per stage and division PDF from Shoot'n Score
  It."

### API

- `POST /api/match/import/results-pdf`, gated by
  `require_feature(Feature.create_match)`, body capped at 5 MB, returns
  the `ResultsReport`. Stateless: nothing is stored.
- `CreateMatchManualRequest` gains `shooters: list[...]` (name,
  division, power factor, optional per stage time, points, hit factor,
  percent). `primary_shooter` stays accepted as a one-shooter shorthand.
  At least one shooter is required.
- For each shooter the server writes stage times onto the stages and the
  scores through the same path Stage details saves through, marked as
  entered, so a later paste of hits works as today.
- Division is saved as SSI spells it (`division.py`): "Open Major",
  "Production Optics".

### Manual tab

- "Import results PDF" at the top, next to "or fill in by hand".
- After import: match name and date filled, stage table filled, and a
  shooter list with search and a count ("2 of 57"). The user's own row
  comes first and is preselected when the saved scoreboard identity's
  name matches. "Add shooter" still adds a typed one.
- Import replaces what the form holds, after a confirm if the user has
  typed stages or shooters.
- Club, match type, default division and target type: the plan checks
  each against the server. Division is saved per shooter. A field with
  nowhere to go is removed from the form.

## My calls

- Field name `last_match_parent_dir` and the settings route name.
- Server writes the remembered folder, so every client gets it for free.
- The "Minor" suffix is written only for divisions that allow both
  power factors (Open, Standard, Classic, Revolver); others carry none.
- 5 MB cap; hit factor tolerance 0.001.
- Tests: the parser on invented text in the sample's shape, including a
  page break mid table, a multi-word name and a run-together division.
  One test goes through real PDF bytes; the plan picks how the PDF is
  made (Playwright, already a dependency, can print one from HTML).

## Left to the builder

- How the body is uploaded (raw bytes or multipart, whichever the
  project already supports without a new dependency).
- `whats_new.json` entry, OpenAPI export and `pnpm gen:api`.
- `pypdf` goes in the base dependencies; check the slim desktop install
  and the hosted image both pick it up.
