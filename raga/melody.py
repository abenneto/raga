"""旋律音符切分：把逐帧 F0 轨迹整理成离散音符。

流程分两步：先把 F0 量化到最近的半音（MIDI 整数），再把连续、同音高的帧合并成音符，并按
最短时长过滤掉毛刺，得到 ``(音高, 起, 止)`` 的音符序列。这是从连续音高走向符号表示的桥。
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from raga.pitch import estimate_f0
from raga.theory import hz_to_midi
from raga.utils import FloatArray, frame_times


@dataclass(frozen=True)
class MelodyNote:
    """一个旋律音符：MIDI 音高与起止时间（秒）。"""

    pitch: int
    start: float
    end: float

    @property
    def duration(self) -> float:
        return self.end - self.start


def quantize_f0(f0: FloatArray) -> np.ndarray:
    """把 F0（Hz）逐帧量化到最近的 MIDI 半音；无基音帧记为 ``-1``。"""
    f0 = np.asarray(f0, dtype=np.float64)
    pitches = np.full(f0.shape, -1, dtype=np.int64)
    voiced = f0 > 0
    pitches[voiced] = np.round(hz_to_midi(f0[voiced])).astype(np.int64)
    return pitches


def notes_from_pitches(
    pitches: np.ndarray,
    hop_length: int,
    sample_rate: int,
    min_duration: float = 0.05,
) -> list[MelodyNote]:
    """把逐帧量化音高合并成音符，并过滤掉短于 ``min_duration`` 的毛刺。

    连续且音高相同的帧归为一个音符；``-1``（无基音）作为分隔。合并后再按最短时长过滤，
    抑制 F0 抖动造成的一两帧的假音符。
    """
    times = frame_times(len(pitches), hop_length, sample_rate)
    frame_dur = hop_length / sample_rate
    notes: list[MelodyNote] = []
    start_idx = 0
    for i in range(1, len(pitches) + 1):
        changed = i == len(pitches) or pitches[i] != pitches[start_idx]
        if not changed:
            continue
        pitch = int(pitches[start_idx])
        if pitch >= 0:
            start = float(times[start_idx])
            end = float(times[i - 1] + frame_dur)
            if end - start >= min_duration:
                notes.append(MelodyNote(pitch=pitch, start=start, end=end))
        start_idx = i
    return notes


def extract_melody(
    signal: FloatArray,
    sample_rate: int,
    hop_length: int = 512,
    method: str = "yin",
    min_duration: float = 0.05,
) -> list[MelodyNote]:
    """从单声部音频提取旋律音符序列。

    先用 :func:`raga.pitch.estimate_f0` 估计 F0，再量化、合并成音符。适用于哼唱、独奏等
    单声部素材；多声部内容会得到不可靠的结果。
    """
    f0 = estimate_f0(signal, sample_rate, method=method, hop_length=hop_length)
    pitches = quantize_f0(f0)
    return notes_from_pitches(pitches, hop_length, sample_rate, min_duration=min_duration)
