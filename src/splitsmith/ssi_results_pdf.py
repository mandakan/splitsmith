"""Shoot'n Score It's "Results per stage and division" report, read into a model.

The report is the one results export every SSI user can download. Its text
is a title page (report title, match name, date) and then, per division, a
table per stage with a row per competitor. Column headers are localized, so
nothing here reads them: a row is recognised by its shape and its division
by the section it sits in. The report has no hits (A/C/D), clubs or squads.
"""

from __future__ import annotations

import re
from datetime import date
from typing import Literal

from pydantic import BaseModel

#: Divisions SSI spells the power factor into ("Open Minor"); the others are
#: minor only and carry no suffix (see ``division.py``).
_DUAL_POWER_FACTOR = {"open", "standard", "classic", "revolver"}
_FOOTER = "https://shootnscoreit.com --"
_SECTION = re.compile(r"^(?P<division>.+) Results per stage$")
#: The name is missing where the organiser gave the stage none ("Stage: 1.").
_STAGE = re.compile(r"^[^\W\d][\w ]*: (?P<number>\d+)\.(?: (?P<name>.+))?$")
_ROW = re.compile(
    r"^(?P<rank>\d+) (?P<pct>\d+\.\d+) (?P<stage_points>\d+\.\d+) (?P<hf>\d+\.\d+)"
    r" (?P<points>-?\d+) (?P<time>\d+\.\d+) (?P<number>\d+)\. (?P<tail>.+)$"
)
_HF_TOLERANCE = 0.001


class NotAResultsReportError(ValueError):
    """The text is not a results per stage and division report."""


class NoResultsYetError(NotAResultsReportError):
    """The report is the right kind, but nothing in it is scored."""


class ReportStage(BaseModel):
    stage_number: int
    stage_name: str
    max_points: float | None = None
    #: ``max_points / 5`` when that is a whole number (every paper hit and
    #: steel scores 5 at best); None when the report does not say.
    expected_rounds: int | None = None


class ReportStageResult(BaseModel):
    stage_number: int
    #: None where the report shows 0.00: no time, not a time of zero.
    time_seconds: float | None = None
    points: int
    hit_factor: float
    stage_pct: float


class ReportCompetitor(BaseModel):
    number: int
    name: str
    #: As the scoreboard spells it: "Open Major", "Production Optics".
    division: str
    power_factor: Literal["minor", "major"]
    category: str | None = None
    results: list[ReportStageResult]


class ResultsReport(BaseModel):
    match_name: str
    match_date: date | None = None
    stages: list[ReportStage]
    competitors: list[ReportCompetitor]


def _split_tail(tail: str, section: str) -> tuple[str, str, str, str | None] | None:
    """``name, sign, division, category`` from a row's text after the
    competitor number. The name is free text of any length, so the row is
    cut at the section's own division name, which follows a ``+`` (major)
    or ``-`` (minor). SSI prints some minor-only divisions with no sign
    ("PCC Optics"); those are cut at the bare name."""
    cut = _cut_at(tail, section, ("+", "-"))
    if cut is None and section.lower() not in _DUAL_POWER_FACTOR:
        cut = _cut_at(tail, section, ("",))
    return cut


def _cut_at(tail: str, section: str, signs: tuple[str, ...]) -> tuple[str, str, str, str | None] | None:
    low, needle = tail.lower(), section.lower()
    # The name or the ICS alias after the cells can hold the same text, so
    # take the rightmost cut that still leaves the category and class cells
    # (and maybe an alias) behind it.
    at = len(low)
    while True:
        at = max(low.rfind(f" {sign}{needle}", 0, at) for sign in signs)
        if at <= 0:
            return None
        start = at + 1 + len(signs[0])
        rest = tail[start + len(section) :]
        cells = rest.split()
        # A long division name runs into the category cell ("...Optics- U",
        # "...OpticsS U"), so the cells are counted, not the spacing.
        if 2 <= len(cells) <= 3:
            break
    name = tail[:at].strip()
    sign = tail[at + 1 : start]
    division = tail[start : start + len(section)]
    category = None if cells[0].startswith("-") else cells[0]
    return name, sign, division, category


def _display_division(division: str, sign: str) -> str:
    if division.lower() not in _DUAL_POWER_FACTOR:
        return division
    return f"{division} {'Major' if sign == '+' else 'Minor'}"


def parse_results_text(text: str) -> ResultsReport:
    """Read the report's extracted text. Raises :class:`NotAResultsReportError`
    for anything else, including a report whose numbers do not add up."""
    lines = [line.strip() for line in text.replace("\f", "\n").splitlines()]
    lines = [line for line in lines if line and _FOOTER not in line]

    title: list[str] = []
    section: str | None = None
    stage: int | None = None
    stages: dict[int, ReportStage] = {}
    competitors: dict[int, ReportCompetitor] = {}
    seen: set[tuple[int, int]] = set()

    for line in lines:
        if m := _SECTION.match(line):
            section, stage = m["division"].strip(), None
            continue
        if section is None:
            title.append(line)
            continue
        if m := _STAGE.match(line):
            stage = int(m["number"])
            stage_name = (m["name"] or "").strip()
            known = stages.setdefault(stage, ReportStage(stage_number=stage, stage_name=stage_name))
            known.stage_name = known.stage_name or stage_name
            continue
        m = _ROW.match(line)
        if m is None or stage is None:
            continue  # a column header row, in whatever language
        cut = _split_tail(m["tail"], section)
        if cut is None:
            raise NotAResultsReportError(f"row without its division: {line!r}")
        name, sign, division, category = cut
        number, points = int(m["number"]), int(m["points"])
        seconds, hf, pct = float(m["time"]), float(m["hf"]), float(m["pct"])
        # A hit factor of zero is a floored one: points can be negative there.
        if seconds > 0 and hf > 0 and abs(points / seconds - hf) > _HF_TOLERANCE:
            raise NotAResultsReportError(f"hit factor does not match points and time: {line!r}")
        if pct == 100.0 and stages[stage].max_points is None and float(m["stage_points"]) > 0:
            top = float(m["stage_points"])
            stages[stage].max_points = top
            stages[stage].expected_rounds = int(top // 5) if top % 5 == 0 else None
        if (number, stage) in seen:
            continue
        seen.add((number, stage))
        competitor = competitors.setdefault(
            number,
            ReportCompetitor(
                number=number,
                name=name,
                division=_display_division(division, sign),
                power_factor="major" if sign == "+" else "minor",
                category=category,
                results=[],
            ),
        )
        competitor.results.append(
            ReportStageResult(
                stage_number=stage,
                time_seconds=seconds if seconds > 0 else None,
                points=points,
                hit_factor=hf,
                stage_pct=pct,
            )
        )

    match_date: date | None = None
    if len(title) > 2:
        try:
            match_date = date.fromisoformat(title[2])
        except ValueError:
            match_date = None
    if not competitors and _FOOTER in text and len(title) == 3 and match_date is not None:
        raise NoResultsYetError("no results in the report")
    if not stages or not competitors or len(title) < 2:
        raise NotAResultsReportError("no stages or competitors found")
    for report_stage in stages.values():
        report_stage.stage_name = report_stage.stage_name or f"Stage {report_stage.stage_number}"
    for competitor in competitors.values():
        competitor.results.sort(key=lambda r: r.stage_number)
    return ResultsReport(
        match_name=title[1],
        match_date=match_date,
        stages=[stages[n] for n in sorted(stages)],
        competitors=list(competitors.values()),
    )


def parse_results_pdf(data: bytes) -> ResultsReport:
    """Read the report from the PDF's bytes. A file that is not a PDF, has
    no text layer or cannot be opened is :class:`NotAResultsReportError` too."""
    # Imported here: only the import route needs the PDF reader.
    import io

    from pypdf import PdfReader

    try:
        reader = PdfReader(io.BytesIO(data))
        text = "\n".join(page.extract_text() or "" for page in reader.pages)
    except Exception as exc:  # noqa: BLE001 -- pypdf raises many types on a bad file
        raise NotAResultsReportError(f"unreadable PDF: {exc}") from exc
    return parse_results_text(text)


__all__ = [
    "NoResultsYetError",
    "NotAResultsReportError",
    "ReportCompetitor",
    "ReportStage",
    "ReportStageResult",
    "ResultsReport",
    "parse_results_pdf",
    "parse_results_text",
]
