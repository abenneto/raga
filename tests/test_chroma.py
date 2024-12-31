"""色度特征的测试。"""

from __future__ import annotations

import numpy as np

from raga import chroma, theory


def test_chromagram_shape(a4_tone, sample_rate) -> None:
    c = chroma.chromagram(a4_tone, sample_rate, n_fft=4096, hop_length=1024)
    assert c.shape[1] == 12
    assert c.shape[0] > 0


def test_pure_tone_peaks_at_its_class(sine_wave, sample_rate) -> None:
    # C5 ≈ 523.25 Hz，音级应为 C（0）。
    freq = theory.midi_to_hz(72)
    c = chroma.chromagram(sine_wave(float(freq), 1.0), sample_rate, n_fft=8192, hop_length=2048)
    avg = c.mean(axis=0)
    assert int(np.argmax(avg)) == 0


def test_normalize_l1_sums_to_one(a4_tone, sample_rate) -> None:
    c = chroma.chromagram(a4_tone, sample_rate)
    norm = chroma.normalize_chroma(c, norm="l1")
    sums = norm.sum(axis=1)
    # 非静音帧的和应为 1；允许全零帧留 0。
    assert np.all((np.isclose(sums, 1.0)) | (np.isclose(sums, 0.0)))


def test_mean_chroma_length(a4_tone, sample_rate) -> None:
    c = chroma.chromagram(a4_tone, sample_rate)
    assert chroma.mean_chroma(c).shape == (12,)


def test_bad_norm_raises(a4_tone, sample_rate) -> None:
    import pytest

    from raga.exceptions import InvalidParameterError

    c = chroma.chromagram(a4_tone, sample_rate)
    with pytest.raises(InvalidParameterError):
        chroma.normalize_chroma(c, norm="l3")
