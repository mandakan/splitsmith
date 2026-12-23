"""The timer tone's start, measured in its frequency band (spec
2026-10-17-beep-spectral-view-design).

A timer beep is a near-pure tone (2.3 to 3.2 kHz on the labelled corpus); a
cross-bay shot landing on it spreads energy across the spectrum. The full
range envelope rises with the shot, the band-passed one with the tone. Pure:
arrays in, numbers out, no I/O."""

from __future__ import annotations

import base64
from typing import NamedTuple

import numpy as np
from pydantic import BaseModel
from scipy.ndimage import median_filter
from scipy.signal import butter, sosfiltfilt, stft

from .. import rise_foot
from ..config import BeepDetectConfig, BeepToneConfig

_CFG = BeepToneConfig()
_COLUMN_S = 0.005
_NPERSEG = 1024
_DB_RANGE = 80.0
# The tone check: how long a rise must stay up, how much of that time, and
# its level against the loudest of the reach window.
_SUSTAIN_S = 0.1
_SUSTAIN_SHARE = 0.8
_LEVEL_FRAC = 0.15
# The timer's own band: half its width, how far a line stands over its
# neighbours, and the share of the window it must stand out in.
_TONE_HALF_HZ = 200.0
_LINE_PROMINENCE = 4.0
_LINE_MIN_SHARE = 0.15
# A line at a half or a third of the winner's frequency is the fundamental
# when it stands out in at least this share of the winner's columns.
_FUNDAMENTAL_SHARE = 0.5
# Where a line starts (tone_onset): the window and hop of its spectrogram,
# how long it must keep standing out and in what share of that time, how far
# from the given time to look, and how close a line start counts as "at" it.
_ONSET_NPERSEG = 1024
_ONSET_HOP_S = 0.002
_ONSET_SUSTAIN_S = 0.1
_ONSET_SHARE = 0.8
_ONSET_REACH_S = 0.3
_ONSET_KEEP_S = 0.04
# Lines over a whole buffer (tone_lines): the corpus's timers and their
# harmonics, and how long a line must hold: the detector's shortest run.
_LINES_LO_HZ = 1500.0
_LINES_HI_HZ = 7000.0
_LINES_SUSTAIN_S = 0.15
_LINES_CHUNK_COLUMNS = 2000


class Spectrogram(BaseModel):
    """One window's magnitude, column-major uint8 (0 = -80 dB of the
    window's loudest bin, 255 = that bin), ``len(hz)`` bytes per column."""

    start: float
    duration: float
    hz: list[float]
    columns: int
    data: str


def beep_tone_config() -> BeepToneConfig:
    """The tone check's settings: from ``SPLITSMITH_CONFIG`` (a YAML
    ``config.Config`` document) when set, else the defaults, the way
    ``coach.auto_classify_config`` reads its own."""
    import os
    from pathlib import Path

    from ..config import Config
    from ..runtime import ENV_CONFIG_FILE

    raw = os.environ.get(ENV_CONFIG_FILE, "").strip()
    return Config.load(Path(raw).expanduser()).beep_tone if raw else BeepToneConfig()


def default_band() -> tuple[float, float]:
    cfg = BeepDetectConfig()
    return (cfg.tonal_band_lo_hz, cfg.tonal_band_hi_hz)


def tone_line_hz(audio: np.ndarray, sr: int, beep_s: float) -> float | None:
    """The timer's own frequency near ``beep_s``: the steadiest tonal line
    within 1.5 to 7 kHz from 0.3 s before it to 0.5 s after (the bin that
    stands ``_LINE_PROMINENCE``x over its +-300 Hz neighbours in the most
    columns), else None when no line stands out (silence, a timer drowned
    out). The corpus's timers run from 1.6 to 5.4 kHz.

    A timer's harmonic can stand out more than the tone itself where the
    noise is quieter up there (Stockholm IPSC Open 6 on an iPhone: a 2.7 kHz
    timer read as 5.4 kHz, and the start measured on the harmonic was 158 ms
    early), so a line at half or a third of the winner's frequency that
    stands out in at least half as many columns is taken instead."""
    lo = max(0, int(round((beep_s - 0.3) * sr)))
    hi = min(len(audio), int(round((beep_s + 0.5) * sr)))
    if hi - lo < 4096:
        return None
    f, _t, z = stft(audio[lo:hi], fs=sr, nperseg=4096, noverlap=4096 - int(0.01 * sr))
    keep = (f >= 1500) & (f <= 7000)
    m, f = np.abs(z[keep]), f[keep]
    if m.size == 0 or m.max() <= 0:
        return None
    k = max(1, int(round(300 / (f[1] - f[0]))))
    pad = np.pad(m, ((k, k), (0, 0)), mode="edge")
    med = np.stack([np.median(pad[i : i + 2 * k + 1], axis=0) for i in range(m.shape[0])])
    score = (m / (med + 1e-12) > _LINE_PROMINENCE).mean(axis=1)
    i = int(score.argmax())
    if score[i] < _LINE_MIN_SHARE:
        return None
    step = f[1] - f[0]
    for div in (3, 2):
        j = int(round((f[i] / div - f[0]) / step))
        if j < 1 or j >= len(f) - 1:
            continue
        near = j - 1 + int(score[j - 1 : j + 2].argmax())
        if score[near] >= max(_LINE_MIN_SHARE, _FUNDAMENTAL_SHARE * score[i]):
            return float(f[near])
    return float(f[i])


def tone_band(audio: np.ndarray, sr: int, beep_s: float) -> tuple[float, float]:
    """+-``_TONE_HALF_HZ`` around :func:`tone_line_hz`: a fixed band misses
    some timers, and a narrow one keeps most of a shot out. The detector's
    band when no line stands out. On the 2026-10-17 corpus pass it agreed
    with the audited beep within 6 ms on 57 of 66 primaries."""
    hz = tone_line_hz(audio, sr, beep_s)
    if hz is None:
        return default_band()
    return (hz - _TONE_HALF_HZ, hz + _TONE_HALF_HZ)


def _line_onset(audio: np.ndarray, sr: int, near_s: float, hz: float) -> float | None:
    """The first moment within ``_ONSET_REACH_S`` of ``near_s`` where a line
    at ``hz`` stands ``_LINE_PROMINENCE``x over its +-300 Hz neighbours and
    keeps standing out for ``_ONSET_SHARE`` of the next ``_ONSET_SUSTAIN_S``.
    Prominence, not level: a broadband sound never makes a line, and a quiet
    tone still does."""
    lo = max(0, int((near_s - _ONSET_REACH_S - 0.05) * sr))
    hi = min(len(audio), int((near_s + _ONSET_REACH_S + _ONSET_SUSTAIN_S + 0.05) * sr))
    if hi - lo < _ONSET_NPERSEG:
        return None
    hop = int(_ONSET_HOP_S * sr)
    f, t, z = stft(audio[lo:hi], fs=sr, nperseg=_ONSET_NPERSEG, noverlap=_ONSET_NPERSEG - hop, boundary=None)
    m = np.abs(z)
    step = f[1] - f[0]
    b = int(round(hz / step))
    k = max(2, int(round(300 / step)))
    if b - k < 0 or b + k >= len(f):
        return None
    line = m[b - 1 : b + 2].max(axis=0)
    neigh = np.median(np.concatenate([m[b - k : b - 2], m[b + 3 : b + k + 1]]), axis=0)
    present = line / (neigh + 1e-12) > _LINE_PROMINENCE
    times = lo / sr + t
    n = max(1, int(round(_ONSET_SUSTAIN_S / _ONSET_HOP_S)))
    csum = np.concatenate([[0], np.cumsum(present)])
    for i in range(len(present) - n):
        if times[i] < near_s - _ONSET_REACH_S:
            continue
        if times[i] > near_s + _ONSET_REACH_S:
            break
        if present[i] and csum[i + n] - csum[i] >= _ONSET_SHARE * n:
            # The first window holding the line: the tone entered it about a
            # quarter window before its centre.
            return float(times[i]) - _ONSET_NPERSEG / (4 * sr)
    return None


def tone_onset(audio: np.ndarray, sr: int, near_s: float) -> float | None:
    """Where the timer's tone starts, seconds, when ``near_s`` is clearly off
    it; None to keep ``near_s``.

    The timer's line (:func:`tone_line_hz`) and its half, double and triple
    are each found where they start (:func:`_line_onset`). When any of them
    starts within ``_ONSET_KEEP_S`` of ``near_s`` it is kept: a weak
    fundamental can rise late where a harmonic is plain (Tallmilan 7). Else
    the fundamental's start, refined to its band's sustained rise
    (:func:`tone_offset_ms`) when that lies within ``_ONSET_KEEP_S``.

    Taking the earliest line instead moved good beeps early onto stray lines,
    and keeping ``near_s`` when the level rule agreed on any line put back
    confident mistakes: a harmonic passed it at a wrong pick (HFO Masters 6,
    Little Trouble 2). On the corrected 2026-10-17 corpus the detector's
    top-1 went from 284 to 295 of 329, and no wrong beep kept 0.95 or more.
    The three it moved off a right beep are weak tones on two Samsung clips
    and Oden Cup 5, all below 0.7."""
    hz = tone_line_hz(audio, sr, near_s)
    if hz is None:
        return None
    found: list[tuple[float, float]] = []
    for mult in (0.5, 1.0, 2.0, 3.0):
        h = hz * mult
        if 1200 <= h <= 9000:
            onset = _line_onset(audio, sr, near_s, h)
            if onset is not None:
                found.append((onset, h))
    if any(abs(onset - near_s) <= _ONSET_KEEP_S for onset, _h in found):
        return None
    fundamental = [onset for onset, h in found if h == hz]
    if not fundamental:
        return None
    onset = fundamental[0]
    off = tone_offset_ms(audio, sr, onset, (hz - _TONE_HALF_HZ, hz + _TONE_HALF_HZ))
    if off is not None and abs(off) <= _ONSET_KEEP_S * 1000:
        return onset + off / 1000.0
    return onset


class ToneLine(NamedTuple):
    """A sustained tonal line: where it starts, its frequency and how long it
    lasts, seconds and Hz."""

    start_s: float
    hz: float
    duration_s: float
    # How far the line stands over its neighbours, the median of its first
    # ``_LINES_SUSTAIN_S``.
    prominence: float


def tone_lines(audio: np.ndarray, sr: int) -> list[ToneLine]:
    """Every start of a sustained tonal line in ``audio``, in time order.

    A line is a frequency within ``_LINES_LO_HZ`` to ``_LINES_HI_HZ`` that
    stands ``_LINE_PROMINENCE``x over its +-300 Hz neighbours for
    ``_ONSET_SHARE`` of ``_LINES_SUSTAIN_S``: :func:`_line_onset`'s rule,
    asked of every frequency over the whole buffer instead of one frequency
    near one time. Starts within ``_ONSET_KEEP_S`` of each other (a tone's
    neighbouring bins and its harmonics) are one line, reported at its most
    prominent frequency, and a line that starts while one at least as
    prominent is sounding is dropped.

    This finds a timer by what it is, a pure tone, where the detector's
    runs find it by loudness in a 3 kHz wide band: a quiet beep under the
    loudness cutoff still makes a line, and a beep that follows a voice or
    a shot without a gap starts a line inside the one loud run (#949,
    defect 2)."""
    hop = int(_ONSET_HOP_S * sr)
    if len(audio) < _ONSET_NPERSEG or hop < 1:
        return []
    f = np.fft.rfftfreq(_ONSET_NPERSEG, 1.0 / sr)
    step = f[1] - f[0]
    k = max(3, int(round(300 / step)))
    keep = np.flatnonzero((f >= _LINES_LO_HZ) & (f <= _LINES_HI_HZ))
    if keep.size == 0 or keep[0] - k < 0 or keep[-1] + k >= len(f):
        return []
    # Each bin against the median of its neighbours, the line's own five bins
    # left out; the line is the loudest of the bin and its two neighbours.
    footprint = np.ones((2 * k + 1, 1), dtype=bool)
    footprint[k - 2 : k + 3] = False
    # A few seconds of spectrogram at a time, and only the rows in reach of
    # the lines' range: a multi-stage take's window runs to minutes, and its
    # whole spectrogram to gigabytes. The columns are the same either way.
    ratios, times = [], []
    last = (len(audio) - _ONSET_NPERSEG) // hop  # the last column that needs no padding
    for first in range(0, last + 1, _LINES_CHUNK_COLUMNS):
        until = min(first + _LINES_CHUNK_COLUMNS, last + 1)
        # The final chunk takes the buffer's tail too, which stft pads into
        # one more column, as it does for a whole buffer.
        stop = len(audio) if until == last + 1 else (until - 1) * hop + _ONSET_NPERSEG
        _f, t, z = stft(
            audio[first * hop : stop],
            fs=sr,
            nperseg=_ONSET_NPERSEG,
            noverlap=_ONSET_NPERSEG - hop,
            boundary=None,
        )
        sub = np.abs(z[keep[0] - k : keep[-1] + k + 1]).astype(np.float32)
        neigh = median_filter(sub, footprint=footprint, mode="nearest")[k : k + keep.size]
        line = np.maximum(np.maximum(sub[:-2], sub[1:-1]), sub[2:])[k - 1 : k - 1 + keep.size]
        ratios.append(line / (neigh + 1e-12))
        times.append(t + first * hop / sr)
    ratio = np.concatenate(ratios, axis=1)
    t = np.concatenate(times)
    present = ratio > _LINE_PROMINENCE
    n = max(1, int(round(_LINES_SUSTAIN_S / _ONSET_HOP_S)))
    if present.shape[1] <= n:
        return []
    csum = np.concatenate([np.zeros((keep.size, 1), dtype=np.int32), np.cumsum(present, axis=1)], axis=1)
    share = (csum[:, n:] - csum[:, :-n]) / n  # of the n columns from each one on
    held = present[:, : share.shape[1]] & (share >= _ONSET_SHARE)
    starts: list[tuple[float, float, float, float]] = []  # start, strength, hz, duration
    for row in np.flatnonzero(held.any(axis=1)):
        cols = np.flatnonzero(held[row])
        for i in cols[np.concatenate([[True], np.diff(cols) > n])]:
            j = int(i)
            while j < share.shape[1] and share[row, j] >= 0.5:
                j += 1
            starts.append(
                (
                    # The tone entered the first window holding the line about
                    # a quarter window before its centre (as _line_onset).
                    float(t[i]) - _ONSET_NPERSEG / (4 * sr),
                    float(np.median(ratio[row, i : i + n])),
                    float(f[keep[row]]),
                    (j - int(i)) * _ONSET_HOP_S + _LINES_SUSTAIN_S / 2,
                )
            )
    starts.sort()
    groups: list[list[tuple[float, float, float, float]]] = []
    for s in starts:
        if groups and s[0] - groups[-1][-1][0] <= _ONSET_KEEP_S:
            groups[-1].append(s)
        else:
            groups.append([s])
    found = []
    for g in groups:
        best = max(g, key=lambda s: s[1])
        found.append(
            ToneLine(
                start_s=max(0.0, best[0]), hz=best[2], duration_s=max(s[3] for s in g), prominence=best[1]
            )
        )
    # A line that starts while one at least as prominent is sounding is a
    # partial joining that tone (the beep-test timer's 1.9 kHz line comes in
    # 60 ms after its 3.1 kHz one), not a new sound. A beep that starts
    # during a weaker line (a voice, a ring) stays.
    return [
        b
        for b in found
        if not any(
            a is not b and a.start_s < b.start_s <= a.start_s + a.duration_s and a.prominence >= b.prominence
            for a in found
        )
    ]


def band_pass(audio: np.ndarray, sr: int, lo_hz: float, hi_hz: float) -> np.ndarray:
    """Zero-phase 4th-order Butterworth band-pass: zero phase, because a
    phase shift would move the rise this exists to find."""
    hi = min(hi_hz, sr / 2 * 0.99)
    sos = butter(4, [lo_hz, hi], btype="band", fs=sr, output="sos")
    return sosfiltfilt(sos, np.asarray(audio, dtype=np.float64)).astype(np.float32)


def _window(audio: np.ndarray, sr: int, start_s: float, end_s: float) -> tuple[np.ndarray, float]:
    lo = min(len(audio), max(0, int(round(start_s * sr))))
    hi = min(len(audio), max(lo, int(round(end_s * sr))))
    return audio[lo:hi], lo / sr


def tone_offset_ms(
    audio: np.ndarray, sr: int, beep_s: float, band: tuple[float, float] | None
) -> float | None:
    """The beep's distance from its tone's start, ms; positive when the beep
    is before the tone. ``band`` None is the full range.

    The start is the earliest moment within ``reach_s`` of the beep where
    the level rises above the floor and stays up for most of the next
    ``_SUSTAIN_S``: a timer tone lasts 300 to 500 ms, so a short transient
    alone does not qualify. Not Snap's rule (the nearest peak, walked back),
    which lands mid-tone on a tone that wavers and peaks late (Little
    Trouble 1, Bofors 5, 2026-10-17). None when nothing within reach stays up.

    Meaningful only where a timer tone is near the beep: anywhere sustained
    sound lies within reach (a steel ring, reverb, a voice) it reads that
    sound. A review measured 78 of 92 isolated shots giving a number. On
    confirmed beeps it agreed with the audited one within 6 ms on 57 of 66."""
    win, start = _window(audio, sr, beep_s - _CFG.window_s, beep_s + _CFG.window_s)
    if win.size == 0:
        return None
    sig = band_pass(win, sr, *band) if band is not None else win
    peaks, duration = rise_foot.peak_envelope(sig, sr)
    p = np.asarray(peaks, dtype=np.float64)
    if p.size == 0 or duration <= 0:
        return None
    bin_s = duration / p.size
    beep = beep_s - start

    def at(t: float) -> int:
        return min(p.size, max(0, int(round(t / bin_s))))

    pre = p[: at(beep - _CFG.reach_s - 0.05)]
    floor = float(np.percentile(pre, 20)) if pre.size else 0.0
    ref_win = p[at(beep - _CFG.reach_s) : at(beep + _CFG.reach_s + _SUSTAIN_S)]
    if ref_win.size == 0:
        return None
    ref = float(np.percentile(ref_win, 90))
    threshold = max(4 * floor, _LEVEL_FRAC * ref)
    if threshold <= 0:
        return None
    above = p >= threshold
    n = max(1, at(_SUSTAIN_S))
    # Share of each bin's next n bins that are above, by a running sum.
    csum = np.concatenate([[0], np.cumsum(above)])
    for i in range(at(beep - _CFG.reach_s), at(beep + _CFG.reach_s)):
        if i + n > p.size:
            break
        if above[i] and (csum[i + n] - csum[i]) >= _SUSTAIN_SHARE * n:
            # Back to the foot of the rise, a few bins at most.
            j = i
            while (
                j > 0 and i - j < at(0.01) and p[j - 1] >= max(2 * floor, 0.5 * threshold) and p[j - 1] < p[j]
            ):
                j -= 1
            return round((j * bin_s - beep) * 1000, 1)
    return None


def spectrogram(audio: np.ndarray, sr: int, start_s: float, end_s: float) -> Spectrogram:
    win, start = _window(audio, sr, start_s, min(end_s, start_s + _CFG.max_window_s))
    hop = max(1, int(round(_COLUMN_S * sr)))
    if win.size < _NPERSEG:
        win = np.pad(win, (0, _NPERSEG - win.size))
    freqs, _times, z = stft(
        win, fs=sr, nperseg=_NPERSEG, noverlap=_NPERSEG - hop, boundary="even", padded=False
    )
    keep = freqs <= _CFG.max_hz
    mag = np.abs(z[keep])
    ref = float(mag.max()) or 1.0
    db = 20 * np.log10(np.maximum(mag, ref * 10 ** (-_DB_RANGE / 20)) / ref)
    grid = np.round((db + _DB_RANGE) / _DB_RANGE * 255).astype(np.uint8)
    cols = grid.T.copy()  # column-major: one row per time column
    return Spectrogram(
        start=start,
        duration=len(win) / sr if win.size else 0.0,
        hz=[float(f) for f in freqs[keep]],
        columns=int(cols.shape[0]),
        data=base64.b64encode(cols.tobytes()).decode("ascii"),
    )
