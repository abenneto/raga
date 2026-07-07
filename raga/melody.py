"""旋律音符切分：把逐帧 F0 轨迹整理成离散音符。

流程分两步：先把 F0 量化到最近的半音（MIDI 整数），再把连续、同音高的帧合并成音符，并按
最短时长过滤掉毛刺，得到 ``(音高, 起, 止)`` 的音符序列。这是从连续音高走向符号表示的桥。
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from raga.theory import hz_to_midi
from raga.utils import FloatArray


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
