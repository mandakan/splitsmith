# When Scoreboard cannot help: guide the user to the results PDF

Date: 2026-12-26. Approved by the owner.

## Intent

Most matches are created from SSI Scoreboard. When it cannot read a match, or
does not answer, the user should still have a filled-in match a minute later,
from the results PDF that Shoot'n Score It (SSI) gives them. Today they get
an error or an empty form, and nothing tells them the PDF exists.

## What happens today

- **Restricted match.** Search lists it and picking it fails. "match 22/...
  not found on scoreboard" shows at the top of the page while the view has
  scrolled down to a false "No competitors on this match yet." Of 131 Swedish
  matches from August to December 2026, 52 are marked restricted. Four were
  tried and none could be read.
- **Scoreboard down or busy.** The notice names `SPLITSMITH_SSI_TOKEN`, which
  almost no user has, and links to an empty manual form.
- **No results yet.** "No competitors on this match yet." and a dead end.

## Goals

- Every dead end on From scoreboard shows the same way out, in place.
- The user never has to know what the report is called or where it is.
- The match they picked is not lost: its results page is one press away.
- It is clear that Splitsmith and SSI are not affiliated.

## Non-goals

- Fetching anything from SSI. See Constraints.
- Other SSI reports, hits per stage, or JSON import (#522).
- Linking the created match to Scoreboard later.
- PDF import in the Connect to scoreboard dialog. Only its copy changes.

## Anti-goals

- Asking for an SSI sign-in, or for the user's SSI details.
- Copying SSI's logo, colours or page into the app.
- A panel that sends the user to a PDF the importer then refuses.

## Constraints

- **SSI's robots.txt is respected.** It bars automated clients from
  `/ipsc/pdf/`. Splitsmith opens a page in the user's own browser and the user
  downloads the file. No server route, worker, test or script requests
  anything from shootnscoreit.com.
- The link goes to the results page, not to the PDF address. The user sees
  that it is the right match, can sign in there, and presses SSI's own button.
- The importer fix (#1808) is released first or together with this.

## Approaches

1. **A panel in place (picked).** Shown where the user got stuck, with the
   link for that match. Keeps their place.
2. **Switch to Manual setup with a banner.** Less to build. Loses the picked
   match and its link, and the user has to work out why the page changed.
3. **A step-by-step dialog.** Room for pictures, heavy for three steps.

Splitsmith downloading the PDF itself was considered and dropped (see
Constraints).

## The panel

    THIS MATCH IS RESTRICTED
    Scoreboard can't read it. Use the results PDF instead.

    1  Open the results page           [ Open on shootnscoreit.com ]
       Sign in if asked.
    2  Under "Download *.pdf", press "Division stage results".
    3  [ Drop the PDF here, or choose a file ]

    Fill in by hand
    Splitsmith is not affiliated with Shoot'n Score It.

One component, `ResultsPdfGuide`. The heading, first line and extras depend on
the case; the steps never change.

| Case | Signal | Heading and line | Extra |
|---|---|---|---|
| Restricted | match fetch answers 404 | "This match is restricted" / "Scoreboard can't read it. Use the results PDF instead." | |
| Down or busy | search or match fetch answers 401, 429 or 502, or the request fails | "Scoreboard is not answering" / "Try again, or use the results PDF." | Try again. Link field when no match is picked |
| No hits | search returns an empty list | "No matches for that search" / "Check the spelling, or use the results PDF." | Link field |
| No results yet | match has no stages or no competitors | "No results yet" / "Import the PDF when they are out, or fill in by hand." | |

- **Results page link:** `https://shootnscoreit.com/ipsc/results/match/<id>/selection/`,
  built from the picked match's id. It opens in the user's browser, from the
  desktop app too.
- **Link field:** "Paste the match's link from shootnscoreit.com". A match
  link (`/event/22/<id>/` or a results link) turns step 1 into that match's
  results page. Anything else: "That is not a match link." Without a link,
  step 1 opens shootnscoreit.com.
- **Try again** repeats the search or the match fetch that failed. On 429 it
  waits out `retry_after` and shows the seconds left.
- **Drop area** is a button with a file input; dropping is an extra. While
  the file is read it says "Reading...".

## After the PDF

- **Read:** the page moves to Manual setup, filled in, at the shooter list.
  This is today's import result, so nothing about picking or creating changes.
- **Wrong file:** the panel stays open. "That is another file. Press Division
  stage results on the results page."
- **No results in it:** "This PDF has no results yet. Download it again when
  the match is scored."
- **Another match:** when a match was picked and the PDF's match name differs
  (case and spacing ignored), ask "Use this PDF?" with both names. Buttons:
  "Use it" and "Choose another file".

## Elsewhere

- **Manual setup:** the import row gets "Where do I find it?", which opens the
  same three steps with the link field. Step 3 points at the import button
  that is already there.
- **Connect to scoreboard dialog:** the notice becomes "Scoreboard is not
  answering. Try again later." The token variable goes from both places.
- **No affiliation:** "Splitsmith is not affiliated with Shoot'n Score It." in
  the panel, the README, the site footer and the desktop About box.

## Accessibility

- After picking a match, focus moves to the panel's heading. After a search
  the panel is announced and focus stays in the search field, so a misspelled
  name can be typed again.
- Every step works by keyboard; the drop area is reachable as a button.
- The numbered steps are an ordered list. Link text says where it leads.

## Tests

- A pure module decides the case from the response, reads a pasted link and
  compares match names. Unit tests cover each row of the table.
- Page tests: each case shows its panel and no raw error, a good PDF lands on
  the filled Manual tab, a wrong PDF keeps the panel, another match asks.
- A test that no server code requests shootnscoreit.com.
- The page is looked at in Chromium and WebKit, wide and at 800 px. Phones
  get the desktop-only notice on this page, as before.

## My calls

- A restricted match is not marked in the search list. Some can be read, when
  the organiser has let Scoreboard in, so a mark would be wrong at times.
- "Restricted" is said for every 404 on a match picked from search. A match
  deleted from SSI in between gets the same panel, which is harmless.
- No screenshot of SSI's page. It would age, and it is SSI's.
