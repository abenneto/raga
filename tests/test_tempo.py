"""速度估计与节拍跟踪的测试。"""

from __future__ import annotations

import numpy as np

from raga import tempo


def test_estimate_tempo_on_click_train(click_train, sample_rate) -> None:
    sig = click_train(120.0, duration=6.0)
    bpm = tempo.estimate_tempo(sig, sample_rate)
    # 允许整/半拍的八度歧义，落在 120 或 60/240 附近都算合理。
    assert bpm > 0
    ratios = [abs(bpm / 120.0 - r) for r in (1.0, 0.5, 2.0)]
    assert min(ratios) < 0.06


def test_tempo_zero_on_silence(sample_rate) -> None:
    silence = np.zeros(sample_rate * 2, dtype=np.float64)
    assert tempo.estimate_tempo(silence, sample_rate) == 0.0


def test_track_beats_returns_times(click_train, sample_rate) -> None:
    sig = click_train(100.0, duration=6.0)
    beats, bpm = tempo.track_beats(sig, sample_rate)
    assert bpm > 0
    assert beats.ndim == 1
    assert beats.size >= 4
    assert np.all(np.diff(beats) > 0)


def test_beat_period_matches_tempo(click_train, sample_rate) -> None:
    sig = click_train(100.0, duration=6.0)
    beats, bpm = tempo.track_beats(sig, sample_rate)
    median_gap = float(np.median(np.diff(beats)))
    expected = 60.0 / bpm
    np.testing.assert_allclose(median_gap, expected, rtol=0.2)


def test_silence_has_no_beats(sample_rate) -> None:
    beats, bpm = tempo.track_beats(np.zeros(sample_rate * 2, dtype=np.float64), sample_rate)
    assert beats.size == 0
    assert bpm == 0.0
