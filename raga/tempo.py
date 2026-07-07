"""速度（tempo）估计与节拍（beat）跟踪。

以起始点强度包络为输入：先用自相关找到主导的节拍周期，得到 BPM；再用动态规划在包络上
布置一串既贴合起始点、又尽量等间隔的节拍。
"""

from __future__ import annotations

import numpy as np

from raga.onset import spectral_flux
from raga.utils import FloatArray, as_float_array, frame_times

# 常见音乐速度的搜索范围（BPM）。
DEFAULT_MIN_BPM = 40.0
DEFAULT_MAX_BPM = 240.0


def _tempo_period_range(
    sample_rate: int, hop_length: int, min_bpm: float, max_bpm: float
) -> tuple[int, int]:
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
    bpm = 60.0 * frames_per_sec / best_lag
    # 亚滞后与边界效应偶尔会把 BPM 顶出搜索区间，夹回来保证结果始终自洽。
    return float(np.clip(bpm, min_bpm, max_bpm))


def _beat_track_envelope(envelope: FloatArray, period: float, tightness: float) -> FloatArray:
    """Ellis 动态规划节拍跟踪的核心：在包络上找一条最优节拍序列的帧索引。

    目标函数在“落在起始点强的位置”与“相邻节拍间隔接近 ``period``”之间折中，后者用一个
    对数偏离惩罚 ``-tightness * (log(gap / period))^2`` 表达。先前向累积最优得分并记录回溯
    指针，再从得分最高的帧回溯出整条序列。
    """
    n = envelope.size
    score = envelope.copy()
    backlink = np.full(n, -1, dtype=np.int64)
    lo = int(np.floor(period / 2))
    hi = int(np.ceil(period * 2))

    for i in range(n):
        start = max(0, i - hi)
        end = i - lo
        if end < start:
            continue
        js = np.arange(start, end + 1)
        gap = i - js
        penalty = -tightness * (np.log(gap / period)) ** 2
        candidate = score[js] + penalty
        k = int(np.argmax(candidate))
        best = candidate[k]
        if best > 0:
            score[i] += best
            backlink[i] = js[k]

    # 回溯：从末段得分最高处往回串起整条节拍链。
    tail = int(np.argmax(score))
    beats: list[int] = []
    cur = tail
    while cur >= 0:
        beats.append(cur)
        cur = int(backlink[cur])
    beats.reverse()
    return np.asarray(beats, dtype=np.int64)


def track_beats(
    signal: FloatArray,
    sample_rate: int,
    hop_length: int = 512,
    min_bpm: float = DEFAULT_MIN_BPM,
    max_bpm: float = DEFAULT_MAX_BPM,
    tightness: float = 100.0,
) -> tuple[FloatArray, float]:
    """跟踪节拍，返回 ``(beat_times_seconds, tempo_bpm)``。

    先用 :func:`estimate_tempo` 得到全局速度，再用动态规划在起始点包络上排布节拍。速度
    估计为 0（无明显周期）时返回空节拍序列。
    """
    tempo = estimate_tempo(
        signal, sample_rate, hop_length=hop_length, min_bpm=min_bpm, max_bpm=max_bpm
    )
    envelope = spectral_flux(as_float_array(signal), hop_length=hop_length)
    if tempo <= 0.0:
        return np.empty(0, dtype=np.float64), 0.0

    frames_per_sec = sample_rate / hop_length
    period = frames_per_sec * 60.0 / tempo
    beat_frames = _beat_track_envelope(envelope, period, tightness)
    beat_times = frame_times(envelope.size, hop_length, sample_rate)[beat_frames]
    return beat_times, tempo
