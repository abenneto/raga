"""起始点检测的测试。"""

from __future__ import annotations

import numpy as np

from raga import onset


def _clicks_at(times_s, sr, duration=2.0):
    sig = np.zeros(int(duration * sr), dtype=np.float64)
    for t in times_s:
        idx = int(t * sr)
        if 0 <= idx < sig.size:
            sig[idx] = 1.0
    return sig


def test_flux_is_normalized(a4_tone) -> None:
    flux = onset.spectral_flux(a4_tone)
    assert flux.ndim == 1
    assert flux.max() <= 1.0 + 1e-9
    assert flux.min() >= 0.0


def test_detects_click_count(sample_rate) -> None:
    click_times = [0.3, 0.7, 1.1, 1.5]
    sig = _clicks_at(click_times, sample_rate)
    times, env = onset.detect_onsets(sig, sample_rate, delta=0.05)
    # 至少检出大部分点击，且不出现大量虚警。
    assert len(times) >= len(click_times) - 1
    assert len(times) <= len(click_times) + 2


def test_onset_times_are_ordered(sample_rate) -> None:
    sig = _clicks_at([0.2, 0.6, 1.0, 1.4, 1.8], sample_rate)
    times, _ = onset.detect_onsets(sig, sample_rate)
    assert np.all(np.diff(times) > 0)


def test_silence_has_no_onsets(sample_rate) -> None:
    times, _ = onset.detect_onsets(np.zeros(sample_rate, dtype=np.float64), sample_rate)
    assert len(times) == 0
