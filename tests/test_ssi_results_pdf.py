"""The SSI "Results per stage and division" report parser. Names are invented."""

from __future__ import annotations

from datetime import date
from pathlib import Path

import pytest

from splitsmith.ssi_results_pdf import NoResultsYetError, NotAResultsReportError, parse_results_text

FIXTURES = Path(__file__).parent / "fixtures" / "ssi_results"
SV = (FIXTURES / "report_sv.txt").read_text(encoding="utf-8")
EN = (FIXTURES / "report_en.txt").read_text(encoding="utf-8")


def _by_number(report, number: int):  # noqa: ANN001, ANN202
    return next(c for c in report.competitors if c.number == number)


def test_reads_match_stages_and_competitors() -> None:
    report = parse_results_text(SV)
    assert report.match_name == "Winter Cup 2026"
    assert report.match_date == date(2026, 3, 1)
    assert [(s.stage_number, s.stage_name, s.max_points, s.expected_rounds) for s in report.stages] == [
        (1, "The Long One", 60.0, 12),
        (2, "Papa- papa!!!", 135.0, 27),
        (3, "Fast is fast…", 32.0, None),
    ]
    assert sorted(c.number for c in report.competitors) == [3, 7, 12, 21, 22]
    first = _by_number(report, 7).results[0]
    assert (first.stage_number, first.time_seconds, first.points, first.hit_factor, first.stage_pct) == (
        1,
        10.70,
        56,
        5.2336,
        100.0,
    )


def test_power_factor_and_division_names() -> None:
    report = parse_results_text(SV)
    assert (_by_number(report, 12).division, _by_number(report, 12).power_factor) == ("Open Major", "major")
    assert (_by_number(report, 7).division, _by_number(report, 7).power_factor) == ("Open Minor", "minor")
    pcc = _by_number(report, 22)
    assert (pcc.division, pcc.power_factor, pcc.category) == ("Pistol Caliber Carbine Optics", "minor", "SS")


def test_multi_word_name_and_run_together_division() -> None:
    comp = _by_number(parse_results_text(SV), 21)
    assert comp.name == "Sam Holm Example Sports AB"
    assert comp.category is None
    assert comp.division == "Pistol Caliber Carbine Optics"


def test_table_broken_across_pages_keeps_its_stage() -> None:
    lind = _by_number(parse_results_text(SV), 12)
    assert [r.stage_number for r in lind.results] == [1, 2, 3]
    assert lind.results[1].time_seconds == 13.09


def test_zero_time_is_no_time() -> None:
    ek = _by_number(parse_results_text(SV), 3)
    assert ek.results[1].stage_number == 2
    assert ek.results[1].time_seconds is None


def test_competitor_missing_a_stage_has_fewer_results() -> None:
    assert [r.stage_number for r in _by_number(parse_results_text(SV), 3).results] == [1, 2]


def test_same_name_twice_is_two_competitors() -> None:
    report = parse_results_text(SV)
    assert [c.number for c in report.competitors if c.name == "Kim Berg"] == [7, 22]


def test_english_headers_parse_the_same() -> None:
    assert parse_results_text(EN) == parse_results_text(SV)


def test_other_text_is_refused() -> None:
    with pytest.raises(NotAResultsReportError):
        parse_results_text("Squad list\nWinter Cup 2026\n1 Kim Berg\n")
    with pytest.raises(NotAResultsReportError):
        parse_results_text("")


def test_hit_factor_mismatch_is_refused() -> None:
    with pytest.raises(NotAResultsReportError):
        parse_results_text(SV.replace("5.2336 56 10.70", "9.9999 56 10.70"))


def test_alias_that_looks_like_the_division_does_not_move_the_cut() -> None:
    text = SV.replace("7. Kim Berg -Open - U kimb", "7. Kim Berg -Open - U +opener")
    kim = _by_number(parse_results_text(text), 7)
    assert (kim.name, kim.division, kim.power_factor, kim.category) == (
        "Kim Berg",
        "Open Minor",
        "minor",
        None,
    )


def test_name_containing_the_division_word() -> None:
    text = SV.replace("12. Alex Lind +Open", "12. Alex -Open Lind +Open")
    lind = _by_number(parse_results_text(text), 12)
    assert (lind.name, lind.division) == ("Alex -Open Lind", "Open Major")


def test_zero_hit_factor_row_with_negative_points_is_accepted() -> None:
    text = SV.replace(
        "3 35.58 21.3473 1.8621 27 14.50 3. Robin Ek", "3 0.00 0.0000 0.0000 -10 14.50 3. Robin Ek"
    )
    assert _by_number(parse_results_text(text), 3).results[0].points == -10


def test_category_run_into_a_long_division_name() -> None:
    text = SV.replace("-Pistol Caliber Carbine Optics SS U kb2", "-Pistol Caliber Carbine OpticsS U kb2")
    assert _by_number(parse_results_text(text), 22).category == "S"


# Shapes seen in real reports: stages the organiser never named, divisions
# printed with no power factor sign, and matches with nothing scored yet.

UNNAMED = (
    SV.replace(": 1. The Long One", ": 1.")
    .replace(": 2. Papa- papa!!!", ": 2.")
    .replace(": 3. Fast is fast…", ": 3.")
)

HEAD = "Shoot'n Score It https://shootnscoreit.com -- 2026-03-02 09:15\n"
TITLE = HEAD + "Final Results per stage and division\nWinter Cup 2026\n2026-03-01\n"
COLUMNS = "#. STAGE PERCENT STAGE POINTS HIT FACTOR POINTS TIME (sec) Competitor #. Name DIV CAT CLS ICS\n"
UNSIGNED = (
    TITLE
    + HEAD
    + "PCC OPTICS Results per stage\nStage: 1. The Long One\n"
    + COLUMNS
    + "1 100.00 60.0000 7.3418 58 7.90 21. Sam Holm PCC Optics - U\n"
    + "2 79.56 47.7361 5.8411 50 8.56 22. Kim Berg PCC Optics J U kb2\n"
)


def test_stages_without_a_name_get_their_number() -> None:
    report = parse_results_text(UNNAMED)
    assert [(s.stage_number, s.stage_name) for s in report.stages] == [
        (1, "Stage 1"),
        (2, "Stage 2"),
        (3, "Stage 3"),
    ]
    assert report.competitors == parse_results_text(SV).competitors


def test_a_stage_named_in_one_division_only_keeps_its_name() -> None:
    text = SV.replace(": 1. The Long One", ": 1.", 1)
    assert parse_results_text(text).stages[0].stage_name == "The Long One"


def test_a_minor_only_division_without_a_sign() -> None:
    report = parse_results_text(UNSIGNED)
    assert [(c.name, c.division, c.power_factor, c.category) for c in report.competitors] == [
        ("Sam Holm", "PCC Optics", "minor", None),
        ("Kim Berg", "PCC Optics", "minor", "J"),
    ]


def test_a_missing_sign_is_not_guessed_where_both_power_factors_exist() -> None:
    with pytest.raises(NotAResultsReportError):
        parse_results_text(SV.replace("7. Kim Berg -Open", "7. Kim Berg Open"))


@pytest.mark.parametrize(
    "text",
    [
        TITLE,
        TITLE + HEAD + "STANDARD Results per stage\nStage: 1.\n" + COLUMNS + "Stage: 2.\n" + COLUMNS,
    ],
)
def test_a_report_with_nothing_scored_says_so(text: str) -> None:
    with pytest.raises(NoResultsYetError):
        parse_results_text(text)


def test_other_text_is_not_a_report_without_results() -> None:
    with pytest.raises(NotAResultsReportError) as caught:
        parse_results_text("Squad list\nWinter Cup 2026\n2026-03-01\n1 Kim Berg\n")
    assert not isinstance(caught.value, NoResultsYetError)
