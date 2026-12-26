"""Reading a clip's run for the footage sort (``ui/footage_sort_runs.py``)."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from splitsmith.compute import LocalComputeBackend
from splitsmith.config import FootageSortConfig
from splitsmith.footage_sort import SortClip, _fits_time
from splitsmith.ui import footage_sort_runs as runs

FIXTURES = Path(__file__).parent / "fixtures"


@pytest.mark.integration
@pytest.mark.parametrize(
    "stem",
    [
        "stage-shots-blacksmith-2026-stage1-s97dcec94",
        "stage-shots-blacksmith-2026-stage1-s97dcec94-apple-iphone17pro",
    ],
)
def test_a_real_run_is_as_long_as_its_official_time(stem: str, tmp_path: Path) -> None:
    wav = FIXTURES / f"{stem}.wav"
    if not wav.exists() or shutil.which("ffmpeg") is None:
        pytest.skip("fixture audio or ffmpeg is missing")
    truth = json.loads((FIXTURES / f"{stem}.json").read_text(encoding="utf-8"))
    camera = truth.get("camera") or {}
    clip = SortClip(clip_id="c", filename=wav.name, make=camera.get("make"), model=camera.get("model"))
    official = truth["stage_time_seconds"]

    heard = runs.ensure_run(tmp_path, wav, clip, longest_s=official + 20, compute=LocalComputeBackend())

    assert heard.beep == pytest.approx(truth["beep_time"], abs=0.05)
    assert _fits_time(heard.shots, official, FootageSortConfig())
    assert runs.cached_run(tmp_path, wav) == heard


def test_a_clip_that_cannot_be_read_is_not_tried_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    broken = tmp_path / "broken.mp4"
    broken.write_bytes(b"not a video")
    calls: list[Path] = []

    def fail(source: Path, *_: object) -> None:
        calls.append(source)
        raise OSError("no audio")

    monkeypatch.setattr(runs.audio, "_extract_audio", fail)
    clip = SortClip(clip_id="c", filename=broken.name)
    for _ in range(2):
        heard = runs.ensure_run(
            tmp_path / "runs", broken, clip, longest_s=30.0, compute=LocalComputeBackend()
        )
        assert heard == runs.RunReading()
    assert calls == [broken]
