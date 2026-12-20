"""``desktop/signing-keychain.sh``, run with stand-ins for macOS's ``security`` and ``codesign``."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest

pytestmark = pytest.mark.skipif(sys.platform == "win32", reason="a bash script for the release Mac")

SCRIPT = Path(__file__).parent.parent / "desktop" / "signing-keychain.sh"

SECURITY = """#!/usr/bin/env bash
echo "security $*" >> "$LOG"
case "$1" in
  list-keychains) echo "    \\"$LISTED\\"" ;;
  unlock-keychain) [ "$3" = "$GOOD_PASSWORD" ] ;;
  find-identity) [ -n "$NO_IDENTITY" ] || echo '  1) ABC123 "Developer ID Application: X (TEAM)"' ;;
esac
"""
CODESIGN = """#!/usr/bin/env bash
echo "codesign $*" >> "$LOG"
[ -z "$SIGN_FAILS" ] || { echo errSecInternalComponent >&2; exit 1; }
"""


def _run(
    tmp_path: Path, *, keychain: bool = True, **env: str
) -> tuple[subprocess.CompletedProcess[str], str]:
    stubs = tmp_path / "bin"
    stubs.mkdir()
    for name, body in (("security", SECURITY), ("codesign", CODESIGN)):
        (stubs / name).write_text(body, encoding="utf-8")
        (stubs / name).chmod(0o755)
    home = tmp_path / "home"
    folder = home / ".appstoreconnect" / "signing" / "splitsmith"
    folder.mkdir(parents=True)
    path = folder / "splitsmith-signing.keychain"
    if keychain:
        path.write_text("", encoding="utf-8")
        (folder / "keychain.password").write_text("s3cret\n", encoding="utf-8")
    log = tmp_path / "log"
    log.touch()
    base = {
        "PATH": f"{stubs}:{os.environ['PATH']}",
        "HOME": str(home),
        "TMPDIR": str(tmp_path),
        "LOG": str(log),
        "LISTED": str(path),
        "GOOD_PASSWORD": "s3cret",
        "NO_IDENTITY": "",
        "SIGN_FAILS": "",
    }
    result = subprocess.run(
        [
            "bash",
            "-euo",
            "pipefail",
            "-c",
            f'. "{SCRIPT}"; prepare_signing_keychain; echo "CSC=${{CSC_KEYCHAIN:-}}"',
        ],
        env={**base, **env},
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    return result, log.read_text(encoding="utf-8")


def test_unlocks_its_own_keychain_and_signs_a_probe_from_it(tmp_path: Path) -> None:
    result, log = _run(tmp_path)
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip().endswith("/splitsmith-signing.keychain")
    assert log.index("lock-keychain") < log.index("unlock-keychain") < log.index("codesign")
    assert "--keychain" in log.split("codesign --force", 1)[1]
    assert "--sign ABC123" in log
    assert not list(tmp_path.glob("splitsmith-sign-probe.*"))


def test_a_stale_password_file_stops_the_release_without_printing_it(tmp_path: Path) -> None:
    result, log = _run(tmp_path, GOOD_PASSWORD="other")
    assert result.returncode != 0
    assert "does not open" in result.stderr
    assert "s3cret" not in result.stdout + result.stderr
    assert "codesign" not in log.replace("-p codesigning", "")


def test_a_key_that_cannot_sign_stops_the_release(tmp_path: Path) -> None:
    result, _ = _run(tmp_path, SIGN_FAILS="1")
    assert result.returncode != 0
    assert "errSecInternalComponent" in result.stderr
    assert not list(tmp_path.glob("splitsmith-sign-probe.*"))


def test_a_keychain_off_the_search_list_stops_the_release(tmp_path: Path) -> None:
    result, _ = _run(tmp_path, LISTED="/other.keychain")
    assert result.returncode != 0
    assert "search list" in result.stderr


def test_no_identity_stops_the_release(tmp_path: Path) -> None:
    result, _ = _run(tmp_path, NO_IDENTITY="1")
    assert result.returncode != 0
    assert "no Developer ID Application identity" in result.stderr


def test_without_its_own_keychain_the_search_list_is_used(tmp_path: Path) -> None:
    result, log = _run(tmp_path, keychain=False)
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == "CSC="
    assert "unlock-keychain" not in log
    assert "--keychain" not in log


def test_a_named_keychain_that_is_missing_stops_the_release(tmp_path: Path) -> None:
    result, _ = _run(tmp_path, keychain=False, SPLITSMITH_SIGNING_KEYCHAIN="/nope.keychain")
    assert result.returncode != 0
    assert "missing file" in result.stderr
