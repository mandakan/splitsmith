"""``POST /api/match/import/results-pdf``: a results report PDF read for the create page."""

from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

from splitsmith.ssi_results_pdf import parse_results_text
from splitsmith.ui.match_api import RESULTS_PDF_MAX_BYTES

REPORT = (Path(__file__).parent / "fixtures" / "ssi_results" / "report_sv.txt").read_text(encoding="utf-8")
URL = "/api/match/import/results-pdf"


def _pdf(pages: list[list[str]]) -> bytes:
    """A minimal text PDF, one text line per entry (Helvetica, WinAnsi)."""

    def literal(line: str) -> bytes:
        raw = line.encode("cp1252")
        return b"".join(b"\\%03o" % b if b in b"()\\" or b > 126 else bytes([b]) for b in raw)

    objects: list[bytes] = [b"", b""]  # catalog and page tree, filled in below
    objects.append(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>")
    kids: list[int] = []
    for lines in pages:
        body = b"BT /F1 8 Tf 30 800 Td 10 TL\n"
        body += b"".join(b"(" + literal(line) + b") Tj T*\n" for line in lines) + b"ET"
        objects.append(b"<< /Length %d >>\nstream\n%s\nendstream" % (len(body), body))
        content = len(objects)
        objects.append(
            b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Contents %d 0 R"
            b" /Resources << /Font << /F1 3 0 R >> >> >>" % content
        )
        kids.append(len(objects))
    objects[0] = b"<< /Type /Catalog /Pages 2 0 R >>"
    objects[1] = b"<< /Type /Pages /Count %d /Kids [%s] >>" % (
        len(kids),
        b" ".join(b"%d 0 R" % k for k in kids),
    )
    out = bytearray(b"%PDF-1.4\n")
    offsets = []
    for i, obj in enumerate(objects, 1):
        offsets.append(len(out))
        out += b"%d 0 obj\n%s\nendobj\n" % (i, obj)
    xref = len(out)
    out += b"xref\n0 %d\n0000000000 65535 f \n" % (len(objects) + 1)
    out += b"".join(b"%010d 00000 n \n" % o for o in offsets)
    out += b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (len(objects) + 1, xref)
    return bytes(out)


def _report_pdf() -> bytes:
    lines = [line for line in REPORT.splitlines() if line]
    return _pdf([lines[:14], lines[14:]])


def _client() -> TestClient:
    from splitsmith.ui.server import create_app

    return TestClient(create_app())


def _post(client: TestClient, data: bytes):  # noqa: ANN202
    return client.post(URL, files={"file": ("report.pdf", data, "application/pdf")})


def test_pdf_round_trip() -> None:
    resp = _post(_client(), _report_pdf())
    assert resp.status_code == 200, resp.text
    assert resp.json() == parse_results_text(REPORT).model_dump(mode="json")


def test_not_a_pdf_is_400() -> None:
    resp = _post(_client(), b"just some bytes")
    assert resp.status_code == 400
    assert resp.json()["detail"] == "This is not a Results per stage and division PDF from Shoot'n Score It."


def test_pdf_without_text_is_400() -> None:
    assert _post(_client(), _pdf([[]])).status_code == 400


def test_another_report_is_400() -> None:
    assert _post(_client(), _pdf([["Squad list", "Winter Cup 2026", "1. Kim Berg"]])).status_code == 400


def test_oversize_is_413() -> None:
    assert _post(_client(), b"%PDF-1.4\n" + b"0" * RESULTS_PDF_MAX_BYTES).status_code == 413


def test_a_report_without_results_says_so() -> None:
    lines = [
        "Shoot'n Score It https://shootnscoreit.com -- 2026-03-02 09:15",
        "Final Results per stage and division",
        "Winter Cup 2026",
        "2026-03-01",
    ]
    resp = _post(_client(), _pdf([lines]))
    assert resp.status_code == 400
    assert resp.json()["detail"] == "This PDF has no results yet. Download it again when the match is scored."
