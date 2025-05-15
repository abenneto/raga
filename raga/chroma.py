"""色度（chroma）特征：把频谱能量折叠到 12 个音级。

色度图丢弃八度信息，只保留“音名”维度，是调性、和弦等和声分析的常用中间表示。这里基于
STFT 幅度谱，把每个频点按其最近的十二平均律音级累加。
"""

from __future__ import annotations

import numpy as np

from raga.exceptions import InvalidParameterError
from raga.spectral import fft_frequencies, stft
from raga.theory import SEMITONES_PER_OCTAVE, hz_to_midi
from raga.utils import EPS, FloatArray, as_float_array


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


def chromagram(
    signal: FloatArray,
    sample_rate: int,
    n_fft: int = 4096,
    hop_length: int = 1024,
    fmin: float = 55.0,
    power: float = 2.0,
    min_energy: float = 1e-8,
) -> FloatArray:
    """计算色度图，返回 ``(n_frames, 12)`` 的矩阵，列对应 C, C#, ..., B。

    每帧把功率谱按频点音级累加到 12 个桶里。``n_fft`` 默认取得较大，以便在低音区把相邻
    半音分开——频率分辨率 ``sr / n_fft`` 需要小于最低音附近的半音间隔。能量低于
    ``min_energy`` 的帧（静音 / 底噪）整帧置零，避免噪声被归一化放大成虚假音级。
    """
    spec = np.abs(stft(as_float_array(signal), n_fft=n_fft, hop_length=hop_length)) ** power
    classes = pitch_class_map(sample_rate, n_fft, fmin=fmin)

    n_frames = spec.shape[0]
    chroma = np.zeros((n_frames, SEMITONES_PER_OCTAVE), dtype=np.float64)
    for pc in range(SEMITONES_PER_OCTAVE):
        cols = classes == pc
        if np.any(cols):
            chroma[:, pc] = spec[:, cols].sum(axis=1)

    silent = chroma.sum(axis=1) < min_energy
    chroma[silent] = 0.0
    return chroma


def normalize_chroma(chroma: FloatArray, norm: str = "l1") -> FloatArray:
    """逐帧归一化色度向量。

    ``"l1"`` 让每帧 12 维之和为 1（近似“音级能量分布”），``"l2"`` 归一到单位长度，
    ``"max"`` 把每帧最大值缩放到 1。近乎静音的帧（范数接近 0）保持为零，不会放大噪声。
    """
    vecs = np.asarray(chroma, dtype=np.float64)
    if norm == "l1":
        denom = np.sum(np.abs(vecs), axis=1, keepdims=True)
    elif norm == "l2":
        denom = np.linalg.norm(vecs, axis=1, keepdims=True)
    elif norm == "max":
        denom = np.max(np.abs(vecs), axis=1, keepdims=True)
    else:
        raise InvalidParameterError(f"未知的归一化方式：{norm!r}")
    return vecs / np.maximum(denom, EPS)


def mean_chroma(chroma: FloatArray) -> FloatArray:
    """把整段的色度图沿时间取平均，得到一个 12 维的音级分布，便于估计整体调性。"""
    return np.asarray(chroma, dtype=np.float64).mean(axis=0)
