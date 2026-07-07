"""短时傅里叶变换及其派生的功率 / 幅度谱。"""

from __future__ import annotations

import numpy as np

from raga.framing import apply_window, frame_signal
from raga.utils import FloatArray, as_float_array, check_positive

#: 复数谱数组的类型别名（元素为 ``complex128``）。
ComplexArray = np.ndarray


def stft(
    signal: FloatArray,
    n_fft: int = 2048,
    hop_length: int | None = None,
    win_length: int | None = None,
    window: str = "hann",
) -> ComplexArray:
    """计算短时傅里叶变换，返回 ``(n_frames, n_fft // 2 + 1)`` 的复数谱。

    只保留非负频率（``rfft``）。当 ``win_length < n_fft`` 时，加窗后的帧补零到
    ``n_fft`` 再做 FFT，从而在不牺牲时间分辨率的情况下细化频率栅格。默认 ``hop`` 为
    ``n_fft // 4``，对乐音信号是常见的四分之三重叠。
    """
    check_positive("n_fft", n_fft)
    hop = hop_length if hop_length is not None else n_fft // 4
    win = win_length if win_length is not None else n_fft
    if win > n_fft:
        raise ValueError("win_length 不能大于 n_fft")

    x = as_float_array(signal)
    frames = frame_signal(x, frame_length=win, hop_length=hop)
    windowed = apply_window(frames, window=window)
    if win < n_fft:
        pad = n_fft - win
        windowed = np.pad(windowed, ((0, 0), (0, pad)))
    return np.fft.rfft(windowed, n=n_fft, axis=1)


def magnitude_spectrum(complex_spec: ComplexArray) -> FloatArray:
    """复数谱的幅度 ``|X|``。"""
    return np.abs(complex_spec).astype(np.float64)


def power_spectrum(complex_spec: ComplexArray) -> FloatArray:
    """复数谱的功率 ``|X|**2``。"""
    mag = np.abs(complex_spec)
    return (mag * mag).astype(np.float64)


def spectrogram(
    signal: FloatArray,
    n_fft: int = 2048,
    hop_length: int | None = None,
    win_length: int | None = None,
    window: str = "hann",
    power: float = 2.0,
) -> FloatArray:
    """一步得到（功率或幅度）谱图。

    ``power=1`` 返回幅度谱，``power=2`` 返回功率谱。它只是 :func:`stft` 与
    :func:`power_spectrum` / :func:`magnitude_spectrum` 的组合封装。
    """
    spec = stft(signal, n_fft=n_fft, hop_length=hop_length, win_length=win_length, window=window)
    if power == 1.0:
        return magnitude_spectrum(spec)
    if power == 2.0:
        return power_spectrum(spec)
    return np.abs(spec).astype(np.float64) ** power


def fft_frequencies(sample_rate: int, n_fft: int) -> FloatArray:
    """返回 ``rfft`` 各频点对应的物理频率（Hz）。"""
    return np.fft.rfftfreq(n_fft, d=1.0 / sample_rate).astype(np.float64)
