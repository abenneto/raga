"""F0 估计在合成音上的精度测试。"""

from __future__ import annotations

import numpy as np
import pytest

from raga import pitch, theory


@pytest.mark.parametrize("method", ["yin", "autocorrelation"])
@pytest.mark.parametrize("freq", [110.0, 220.0, 440.0])
def test_f0_on_pure_tone(sine_wave, sample_rate, method, freq) -> None:
    signal = sine_wave(freq, duration=0.5)
    f0 = pitch.estimate_f0(signal, sample_rate, method=method)
    voiced = f0[f0 > 0]
    assert voiced.size > 0
    # 取中位数抵御边界帧，允许 3% 的相对误差。
    assert np.median(voiced) == pytest.approx(freq, rel=0.03)


def test_silence_is_unvoiced(sample_rate) -> None:
    silence = np.zeros(sample_rate // 2, dtype=np.float64)
    f0 = pitch.estimate_f0(silence, sample_rate, method="yin")
    assert np.all(f0 == 0.0)


def test_voiced_flags(sine_wave, sample_rate) -> None:
    f0 = pitch.estimate_f0(sine_wave(220.0, 0.3), sample_rate)
    flags = pitch.voiced_flags(f0)
    assert flags.dtype == np.bool_
    assert flags.any()


def test_f0_to_midi_quantized(sine_wave, sample_rate) -> None:
    f0 = pitch.estimate_f0(sine_wave(440.0, 0.5), sample_rate)
    midi = pitch.f0_to_midi(f0, quantize=True)
    voiced = midi[~np.isnan(midi)]
    # A4 的 MIDI 音高是 69。
    assert np.median(voiced) == pytest.approx(theory.A4_MIDI, abs=0.5)


def test_unknown_method_raises(sine_wave, sample_rate) -> None:
    from raga.exceptions import InvalidParameterError

    with pytest.raises(InvalidParameterError):
        pitch.estimate_f0(sine_wave(440.0, 0.1), sample_rate, method="magic")
