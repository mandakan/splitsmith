"""Splitsmith opens shootnscoreit.com in the user's browser and never requests
it: the site's robots.txt bars automated clients from the results PDFs."""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
#: Name the address without requesting it: the PDF's footer text, and links
#: the user opens. These may not make web requests at all.
NAMES_IT = {
    "src/splitsmith/ssi_results_pdf.py",
    "src/splitsmith/ui/scoreboard/local.py",
    "src/splitsmith/ui/stage_details_api.py",
}
ADDRESS = re.compile(r"https?://(www\.)?shootnscoreit\.com", re.IGNORECASE)
CLIENT = re.compile(
    r"^\s*(import|from)\s+(httpx|requests|urllib|aiohttp|http\.client|playwright)", re.MULTILINE
)


def test_only_files_that_make_no_requests_name_the_site() -> None:
    files = [*(ROOT / "src/splitsmith").rglob("*.py"), *(ROOT / "scripts").rglob("*.py")]
    sources = {
        f.relative_to(ROOT).as_posix(): f.read_text(encoding="utf-8")
        for f in files
        if "node_modules" not in f.parts
    }
    assert {name for name, text in sources.items() if ADDRESS.search(text)} == NAMES_IT
    assert [name for name in NAMES_IT if CLIENT.search(sources[name])] == []
