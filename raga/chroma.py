"""色度（chroma）特征：把频谱能量折叠到 12 个音级。

色度图丢弃八度信息，只保留“音名”维度，是调性、和弦等和声分析的常用中间表示。这里基于
STFT 幅度谱，把每个频点按其最近的十二平均律音级累加。
"""

from __future__ import annotations

import numpy as np

from raga.spectral import fft_frequencies
from raga.theory import SEMITONES_PER_OCTAVE, hz_to_midi
from raga.utils import FloatArray


def pitch_class_map(sample_rate: int, n_fft: int, fmin: float = 55.0) -> np.ndarray:
    """返回长度为 ``n_fft // 2 + 1`` 的整数数组，给出每个 FFT 频点的音级。

    低于 ``fmin`` 的频点（含直流）标记为 ``-1``，在折叠时会被忽略——它们要么没有明确
    音高，要么落在乐器音域之外，计入只会污染色度向量。
    """
    freqs = fft_frequencies(sample_rate, n_fft)
    classes = np.full(freqs.shape, -1, dtype=np.int64)
    valid = freqs >= fmin
    midi = np.round(hz_to_midi(freqs[valid])).astype(np.int64)
    classes[valid] = np.mod(midi, SEMITONES_PER_OCTAVE)
    return classes
