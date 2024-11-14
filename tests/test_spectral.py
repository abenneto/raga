"""STFT 与谱图的测试。"""

from __future__ import annotations

import numpy as np

from raga import spectral


def test_stft_shape(a4_tone) -> None:
    n_fft = 1024
    hop = 256
    spec = spectral.stft(a4_tone, n_fft=n_fft, hop_length=hop)
    assert spec.shape[1] == n_fft // 2 + 1
    assert spec.dtype == np.complex128


def test_spectrogram_peak_at_tone(a4_tone, sample_rate) -> None:
    n_fft = 4096
    spec = spectral.spectrogram(a4_tone, n_fft=n_fft, hop_length=1024, power=2.0)
    freqs = spectral.fft_frequencies(sample_rate, n_fft)
    # 平均功率谱的峰值应落在 440 Hz 附近。
    avg = spec.mean(axis=0)
    peak_hz = freqs[int(np.argmax(avg))]
    assert abs(peak_hz - 440.0) < sample_rate / n_fft


def test_power_is_magnitude_squared(a4_tone) -> None:
    c = spectral.stft(a4_tone, n_fft=512, hop_length=256)
    mag = spectral.magnitude_spectrum(c)
    pw = spectral.power_spectrum(c)
    assert np.allclose(pw, mag**2, rtol=1e-6)


def test_fft_frequencies_endpoints(sample_rate) -> None:
    freqs = spectral.fft_frequencies(sample_rate, 2048)
    assert freqs[0] == 0.0
    assert np.isclose(freqs[-1], sample_rate / 2)
