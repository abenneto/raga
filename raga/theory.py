"""音乐音高与频率之间的换算。

以 A4 = 440 Hz、对应 MIDI 音高 69 为基准，采用十二平均律。所有换算既接受标量也
接受数组，返回值形状与输入一致，方便逐帧处理 F0 轨迹或色度图。
"""

from __future__ import annotations

import numpy as np
from numpy.typing import ArrayLike

from raga.exceptions import InvalidParameterError
from raga.utils import EPS, FloatArray

#: 基准音 A4 的频率（Hz）与其 MIDI 音高。
A4_HZ = 440.0
A4_MIDI = 69

#: 一个八度包含的半音数。
SEMITONES_PER_OCTAVE = 12


def hz_to_midi(frequencies: ArrayLike) -> FloatArray:
    """把频率（Hz）换算成 MIDI 音高（浮点，保留音分偏差）。

    非正频率会被夹到 :data:`~raga.utils.EPS`，避免 ``log2`` 报错；这类值本身没有
    音高意义，调用方应结合清音标记忽略它们。
    """
    freqs = np.asarray(frequencies, dtype=np.float64)
    return A4_MIDI + SEMITONES_PER_OCTAVE * np.log2(np.maximum(freqs, EPS) / A4_HZ)


def midi_to_hz(midi: ArrayLike) -> FloatArray:
    """把 MIDI 音高换算回频率（Hz）。"""
    notes = np.asarray(midi, dtype=np.float64)
    return A4_HZ * 2.0 ** ((notes - A4_MIDI) / SEMITONES_PER_OCTAVE)


def cents_between(f1: ArrayLike, f2: ArrayLike) -> FloatArray:
    """两组频率之间的音分差 ``1200 * log2(f1 / f2)``。"""
    a = np.asarray(f1, dtype=np.float64)
    b = np.asarray(f2, dtype=np.float64)
    return 1200.0 * np.log2(np.maximum(a, EPS) / np.maximum(b, EPS))


def midi_to_pitch_class(midi: ArrayLike) -> FloatArray:
    """MIDI 音高对折到 ``[0, 12)`` 的音级（C=0, C#=1, ...）。"""
    notes = np.asarray(midi, dtype=np.float64)
    return np.mod(np.round(notes), SEMITONES_PER_OCTAVE)


#: 十二音级的名字，分别用升号 / 降号拼写。
NOTE_NAMES_SHARP = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
NOTE_NAMES_FLAT = ["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"]

#: 音名字母到其音级的映射（不含升降号）。
_LETTER_TO_PC = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def pitch_class_name(pitch_class: int, use_flats: bool = False) -> str:
    """把 ``[0, 12)`` 的音级号转成音名（如 ``0 -> "C"``、``6 -> "F#"``）。"""
    names = NOTE_NAMES_FLAT if use_flats else NOTE_NAMES_SHARP
    return names[int(pitch_class) % SEMITONES_PER_OCTAVE]


def midi_to_note_name(midi: int, use_flats: bool = False) -> str:
    """把整数 MIDI 音高转成带八度的音名，采用科学音高记号（C4 = 60）。"""
    note = int(round(midi))
    octave = note // SEMITONES_PER_OCTAVE - 1
    return f"{pitch_class_name(note % SEMITONES_PER_OCTAVE, use_flats)}{octave}"


def note_name_to_midi(name: str) -> int:
    """把音名（如 ``"A4"``、``"C#3"``、``"Bb5"``）解析成整数 MIDI 音高。

    支持 ``#``/``♯`` 表示升、``b``/``♭`` 表示降；八度采用科学音高记号，缺省为 4。
    """
    text = name.strip()
    if not text:
        raise InvalidParameterError("音名不能为空")
    letter = text[0].upper()
    if letter not in _LETTER_TO_PC:
        raise InvalidParameterError(f"无法识别的音名：{name!r}")
    pc = _LETTER_TO_PC[letter]
    idx = 1
    while idx < len(text) and text[idx] in "#♯b♭":
        pc += 1 if text[idx] in "#♯" else -1
        idx += 1
    octave_text = text[idx:]
    try:
        octave = int(octave_text) if octave_text else 4
    except ValueError as exc:
        raise InvalidParameterError(f"无法识别的八度：{name!r}") from exc
    return (octave + 1) * SEMITONES_PER_OCTAVE + pc

