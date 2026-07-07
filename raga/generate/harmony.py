"""基于功能和声的自动和弦进行。

在给定大调 / 自然小调里，用一个简单的功能转移倾向（主 → 下属 / 属 → 主）随机生成级数序列，
再落成每级的三和弦根位音符，得到一条可直接写成 MIDI 的伴奏声部。
"""

from __future__ import annotations

import numpy as np

from raga.exceptions import InvalidParameterError
from raga.generate.scales import build_scale, scale_intervals
from raga.score import Score, Track

# 大调 / 小调里各级（0..6）之间的功能转移倾向（未归一化）。
_MAJOR_TRANSITIONS = {
    0: {1: 1, 2: 1, 3: 2, 4: 3, 5: 2},  # I -> ii/iii/IV/V/vi
    1: {4: 3, 6: 1},  # ii -> V/vii°
    2: {5: 2, 3: 1},  # iii -> vi/IV
    3: {4: 3, 1: 1, 0: 1},  # IV -> V/ii/I
    4: {0: 4, 5: 1},  # V -> I/vi
    5: {3: 2, 1: 2},  # vi -> IV/ii
    6: {0: 3},  # vii° -> I
}


def _degree_sequence(length: int, rng: np.random.Generator) -> list[int]:
    """从主和弦出发，按功能倾向随机游走出一串级数（0-based）。"""
    degrees = [0]
    for _ in range(length - 1):
        options = _MAJOR_TRANSITIONS.get(degrees[-1], {0: 1})
        targets = list(options.keys())
        weights = np.array(list(options.values()), dtype=np.float64)
        degrees.append(int(rng.choice(targets, p=weights / weights.sum())))
    return degrees


def chord_progression(
    tonic: int = 0,
    scale: str = "major",
    n_chords: int = 4,
    tempo_bpm: float = 100.0,
    beats_per_chord: float = 4.0,
    seed: int | None = None,
) -> Score:
    """生成一段和弦进行，返回单声部（每个和弦同时发声）的 :class:`~raga.score.Score`。

    每个和弦取该调式音阶上以该级音为根、跳级叠置的三和弦（根、三度、五度）。相同 ``seed``
    产出相同进行。
    """
    if n_chords <= 0:
        raise InvalidParameterError("n_chords 必须为正")
    pitches = build_scale(tonic, scale, low=48, high=72)
    if len(pitches) < 8:
        raise InvalidParameterError("音域内音阶音过少，无法叠置三和弦")

    rng = np.random.default_rng(seed)
    degrees = _degree_sequence(n_chords, rng)
    seconds_per_beat = 60.0 / tempo_bpm
    chord_dur = beats_per_chord * seconds_per_beat

    track = Track(name="chords")
    time = 0.0
    scale_len = len(scale_intervals(scale))
    for degree in degrees:
        for offset in (0, 2, 4):  # 根、三度、五度（音阶级数）
            note_idx = degree + offset
            octave = note_idx // scale_len
            pitch = pitches[(note_idx % scale_len)] + 12 * octave
            track.add(pitch, time, time + chord_dur, velocity=64)
        time += chord_dur
    return Score(tempo_bpm=tempo_bpm, tracks=[track])
