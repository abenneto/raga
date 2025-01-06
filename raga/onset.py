"""起始点（onset）检测。

用谱通量（spectral flux）刻画“能量突然增加”的时刻，再做自适应峰值挑选，得到起始点的帧
索引。它是节拍跟踪与音符切分的公共前端。
"""

from __future__ import annotations

import numpy as np

from raga.spectral import stft
from raga.utils import FloatArray, as_float_array, frame_times


def spectral_flux(
    signal: FloatArray,
    n_fft: int = 2048,
    hop_length: int = 512,
    log_compression: float = 1.0,
) -> FloatArray:
    """计算谱通量包络。

    对幅度谱做 ``log(1 + gamma * |X|)`` 压缩后，累加相邻帧之间的正向差分（半波整流）。
    只保留能量上升部分，因此对“音符起奏”敏感、对衰减不敏感。返回长度为帧数的一维包络。
    """
    mag = np.abs(stft(as_float_array(signal), n_fft=n_fft, hop_length=hop_length))
    if log_compression > 0:
        mag = np.log1p(log_compression * mag)
    diff = np.diff(mag, axis=0, prepend=mag[:1])
    flux = np.maximum(diff, 0.0).sum(axis=1)
    peak = float(flux.max())
    if peak > 0:
        flux = flux / peak
    return flux


def _local_mean(envelope: FloatArray, window: int) -> FloatArray:
    """滑动平均，作为峰值挑选的自适应阈值基线。窗口用反射填充避免端点塌陷。"""
    if window <= 1:
        return np.zeros_like(envelope)
    pad = window // 2
    padded = np.pad(envelope, pad, mode="reflect")
    kernel = np.ones(window, dtype=np.float64) / window
    smoothed = np.convolve(padded, kernel, mode="same")
    return smoothed[pad : pad + envelope.size]


def pick_peaks(
    envelope: FloatArray,
    delta: float = 0.05,
    pre_avg: int = 8,
    wait: int = 3,
) -> FloatArray:
    """从包络里挑选峰值，返回峰值帧索引（升序）。

    判据有三条：严格大于左右邻点、超过“局部均值 + delta”、且与上一个已选峰至少间隔
    ``wait`` 帧。三者共同抑制颤动与紧挨着的重复触发。
    """
    env = np.asarray(envelope, dtype=np.float64)
    if env.size < 3:
        return np.empty(0, dtype=np.int64)
    threshold = _local_mean(env, pre_avg) + delta

    peaks: list[int] = []
    last = -wait - 1
    for i in range(1, env.size - 1):
        if env[i] < threshold[i]:
            continue
        if env[i] > env[i - 1] and env[i] >= env[i + 1] and (i - last) > wait:
            peaks.append(i)
            last = i
    return np.asarray(peaks, dtype=np.int64)


def detect_onsets(
    signal: FloatArray,
    sample_rate: int,
    n_fft: int = 2048,
    hop_length: int = 512,
    delta: float = 0.05,
) -> tuple[FloatArray, FloatArray]:
    """端到端的起始点检测，返回 ``(times_seconds, envelope)``。

    ``times_seconds`` 为各起始点对应的时间（秒），``envelope`` 为对应的谱通量包络，
    便于调用方自行可视化或复用同一条包络做节拍分析。
    """
    envelope = spectral_flux(signal, n_fft=n_fft, hop_length=hop_length)
    peaks = pick_peaks(envelope, delta=delta)
    times = frame_times(envelope.size, hop_length, sample_rate)[peaks]
    return times, envelope
