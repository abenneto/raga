"""速度（tempo）估计与节拍（beat）跟踪。

以起始点强度包络为输入：先用自相关找到主导的节拍周期，得到 BPM；再用动态规划在包络上
布置一串既贴合起始点、又尽量等间隔的节拍。
"""

from __future__ import annotations

import numpy as np

from raga.onset import spectral_flux
from raga.utils import FloatArray, as_float_array

# 常见音乐速度的搜索范围（BPM）。
DEFAULT_MIN_BPM = 40.0
DEFAULT_MAX_BPM = 240.0


def _tempo_period_range(sample_rate: int, hop_length: int, min_bpm: float, max_bpm: float):
    """把 BPM 范围换算成包络上的滞后（帧）范围。"""
    frames_per_sec = sample_rate / hop_length
    min_lag = int(np.floor(frames_per_sec * 60.0 / max_bpm))
    max_lag = int(np.ceil(frames_per_sec * 60.0 / min_bpm))
    return max(min_lag, 1), max(max_lag, min_lag + 1)


def estimate_tempo(
    signal: FloatArray,
    sample_rate: int,
    hop_length: int = 512,
    min_bpm: float = DEFAULT_MIN_BPM,
    max_bpm: float = DEFAULT_MAX_BPM,
) -> float:
    """估计整体速度（BPM）。

    对起始点包络做自相关，在 ``[min_bpm, max_bpm]`` 对应的滞后区间里取峰值滞后，换算成
    每分钟拍数。信号里没有明显周期性时返回 ``0.0``。
    """
    envelope = spectral_flux(as_float_array(signal), hop_length=hop_length)
    envelope = envelope - envelope.mean()
    ac = np.correlate(envelope, envelope, mode="full")[envelope.size - 1 :]

    min_lag, max_lag = _tempo_period_range(sample_rate, hop_length, min_bpm, max_bpm)
    max_lag = min(max_lag, ac.size - 1)
    if max_lag <= min_lag:
        return 0.0

    segment = ac[min_lag : max_lag + 1]
    if not np.any(segment > 0):
        return 0.0
    best_lag = int(np.argmax(segment)) + min_lag
    frames_per_sec = sample_rate / hop_length
    return float(60.0 * frames_per_sec / best_lag)
