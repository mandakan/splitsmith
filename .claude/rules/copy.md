---
paths:
  - "src/splitsmith/ui_static/src/pages/**"
  - "src/splitsmith/ui_static/src/components/**"
---

# SPA copy: say less, say where to look

Long help text was the most repeated complaint in playtests of other titles,
and the create page proved it here: every section opened with a paragraph,
some repeating their own heading. Users read the screen, not the prose.

## The rule

- Help text, a section intro or an empty state is one or two short lines.
- It names the one thing the user needs, or where to find it ("Add more later
  on the Footage page"). Name the page or control as the nav or button says it.
- It never describes what the screen already shows: not the heading, the
  field labels, the button, the placeholder or a count that is on screen.
- A heading says something its eyebrow or kicker does not. When the two
  would match, the heading names the task ("One row per stage").
- An empty state says what is missing and the one step that fills it.
- When a control changes, its copy changes in the same PR.

## Mechanics (as the What's new rules)

- ASCII only.
- No dash as punctuation: no em or en dash, no spaced hyphen, no double
  hyphen. Use a colon, a comma, parentheses or two sentences.
- No hype or filler: no "simply", "easily", "seamless", "powerful", no
  exclamation marks.
- No issue numbers and no flavour copy (`ui-budget.md`).

## Tests

A test that asserts on copy asserts on the words a user acts on (a button,
a heading, an error), not on an intro sentence; when copy changes, update the
test that names it in the same PR.
