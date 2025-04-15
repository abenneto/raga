"""受调式约束的随机游走旋律生成。

在给定调式的音阶音上做有偏随机游走：优先小音程移动、偶尔跳进，音高越界则反弹回音域内。
节奏从一组常见时值里带权采样。给定种子即可复现同一条旋律。
"""

from __future__ import annotations

import numpy as np

from raga.exceptions import InvalidParameterError
from raga.generate.scales import build_scale
from raga.score import Score, Track

# 允许的相邻音程（以音阶级数计）及其相对权重：偏好级进，允许小跳。
_STEP_CHOICES = np.array([-4, -3, -2, -1, 0, 1, 2, 3, 4], dtype=np.int64)
_STEP_WEIGHTS = np.array([0.5, 1.0, 2.0, 4.0, 1.0, 4.0, 2.0, 1.0, 0.5], dtype=np.float64)

# 以四分音符为单位的候选时值及权重。
_DURATION_CHOICES = np.array([0.25, 0.5, 1.0], dtype=np.float64)
_DURATION_WEIGHTS = np.array([1.0, 3.0, 1.5], dtype=np.float64)


def random_walk_melody(
    tonic: int = 0,
    scale: str = "major",
    n_notes: int = 16,
    tempo_bpm: float = 100.0,
    seed: int | None = None,
    low: int = 55,
    high: int = 79,
) -> Score:
    """生成一条随机游走旋律，返回单声部的 :class:`~raga.score.Score`。

    ``tonic`` 为主音音级，``scale`` 为调式名，``n_notes`` 为音符数。相同的 ``seed`` 总是
    产出完全相同的旋律。
    """
    if n_notes <= 0:
        raise InvalidParameterError("n_notes 必须为正")
    pitches = build_scale(tonic, scale, low=low, high=high)
    if not pitches:
        raise InvalidParameterError("给定音域内没有可用的音阶音")

    rng = np.random.default_rng(seed)
    step_p = _STEP_WEIGHTS / _STEP_WEIGHTS.sum()
    dur_p = _DURATION_WEIGHTS / _DURATION_WEIGHTS.sum()
    seconds_per_beat = 60.0 / tempo_bpm

    track = Track(name="melody")
    idx = len(pitches) // 2  # 从音域中部起步
    time = 0.0
    for _ in range(n_notes):
        pitch = pitches[idx]
        beats = float(rng.choice(_DURATION_CHOICES, p=dur_p))
        dur = beats * seconds_per_beat
        track.add(pitch, time, time + dur)
        time += dur
        step = int(rng.choice(_STEP_CHOICES, p=step_p))
        idx += step
        # 越界反弹，保持在音阶音索引范围内。
        if idx < 0 or idx >= len(pitches):
            idx = int(np.clip(idx, 0, len(pitches) - 1))
            idx -= step // 2 if step else 0
            idx = int(np.clip(idx, 0, len(pitches) - 1))
    return Score(tempo_bpm=tempo_bpm, tracks=[track])
