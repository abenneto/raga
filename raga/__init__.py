"""raga：音乐信息检索与符号生成工具箱。

顶层重新导出最常用的接口，因此大多数场景下 ``import raga`` 即可：

>>> import raga
>>> signal, sr = raga.read_wav("solo.wav")
>>> f0 = raga.estimate_f0(signal, sr)                 # 逐帧基频
>>> tempo, beats = raga.estimate_tempo(signal, sr), raga.track_beats(signal, sr)
>>> chords = raga.recognize_chords(signal, sr)        # 和弦进行
>>> score = raga.random_walk_melody(tonic=0, scale="major", seed=0)
>>> raga.write_midi(score, "tune.mid")

更细的功能仍可从各子模块导入。
"""

from __future__ import annotations

from raga.chords import ChordSegment, recognize_chords
from raga.chroma import chromagram
from raga.generate import MarkovMelody, chord_progression, random_walk_melody
from raga.io import read_wav, write_wav
from raga.key import KeyResult, estimate_key
from raga.melody import MelodyNote, extract_melody
from raga.onset import detect_onsets, spectral_flux
from raga.pitch import estimate_f0, f0_to_midi, voiced_flags
from raga.score import Note, Score, Track, read_score, write_midi
from raga.spectral import spectrogram, stft
from raga.tempo import estimate_tempo, track_beats
from raga.theory import hz_to_midi, midi_to_hz, midi_to_note_name, note_name_to_midi

__version__ = "0.0.1"

__all__ = [
    "ChordSegment",
    "KeyResult",
    "MarkovMelody",
    "MelodyNote",
    "Note",
    "Score",
    "Track",
    "__version__",
    "chord_progression",
    "chromagram",
    "detect_onsets",
    "estimate_f0",
    "estimate_key",
    "estimate_tempo",
    "extract_melody",
    "f0_to_midi",
    "hz_to_midi",
    "midi_to_hz",
    "midi_to_note_name",
    "note_name_to_midi",
    "random_walk_melody",
    "read_score",
    "read_wav",
    "recognize_chords",
    "spectral_flux",
    "spectrogram",
    "stft",
    "track_beats",
    "voiced_flags",
    "write_midi",
    "write_wav",
]
