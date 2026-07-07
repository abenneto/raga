"""符号乐谱的高层容器。

:class:`Note` / :class:`Track` / :class:`Score` 以“秒 + MIDI 音高”描述音乐，比底层以 tick
计的 MIDI 事件更贴近使用者；与 :mod:`raga.midi` 之间可双向转换。
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from raga.exceptions import InvalidParameterError
from raga.midi.reader import read_midi as _read_midi_file
from raga.midi.writer import MidiFile, MidiTrack
from raga.theory import midi_to_note_name


@dataclass(frozen=True)
class Note:
    """一个音符：MIDI 音高、起止时间（秒）与力度。"""

    pitch: int
    start: float
    end: float
    velocity: int = 80

    def __post_init__(self) -> None:
        if self.end <= self.start:
            raise InvalidParameterError("音符结束时间必须晚于开始时间")

    @property
    def duration(self) -> float:
        return self.end - self.start

    @property
    def name(self) -> str:
        """音符的音名，如 ``"C4"``。"""
        return midi_to_note_name(self.pitch)


@dataclass
class Track:
    """一条声部：一组音符加名字与音色号（program）。"""

    name: str = ""
    program: int = 0
    notes: list[Note] = field(default_factory=list)

    def add(self, pitch: int, start: float, end: float, velocity: int = 80) -> Note:
        """便捷地追加一个音符并返回它。"""
        note = Note(pitch=pitch, start=start, end=end, velocity=velocity)
        self.notes.append(note)
        return note

    @property
    def duration(self) -> float:
        """声部时长：最晚音符的结束时间。"""
        return max((n.end for n in self.notes), default=0.0)


@dataclass
class Score:
    """一支乐曲：若干声部加全局速度。"""

    tempo_bpm: float = 120.0
    tracks: list[Track] = field(default_factory=list)

    def add_track(self, track: Track) -> None:
        self.tracks.append(track)

    @property
    def duration(self) -> float:
        return max((t.duration for t in self.tracks), default=0.0)


def _seconds_to_ticks(seconds: float, tempo_bpm: float, ticks_per_beat: int) -> int:
    """把秒换算成 tick：``秒 * (bpm/60) * ticks_per_beat``。"""
    return int(round(seconds * (tempo_bpm / 60.0) * ticks_per_beat))


def score_to_midi(score: Score, ticks_per_beat: int = 480) -> MidiFile:
    """把 :class:`Score` 转成可写出的 :class:`~raga.midi.writer.MidiFile`。

    时间按全局速度从秒换算为 tick。零时长音符（换算后 <1 tick）会被抬到 1 tick，避免
    :class:`~raga.midi.writer.NoteEvent` 因非正时值报错。
    """
    midi = MidiFile(ticks_per_beat=ticks_per_beat, tempo_bpm=score.tempo_bpm, tracks=[])
    for track in score.tracks:
        mtrack = MidiTrack(name=track.name)
        for note in track.notes:
            start = _seconds_to_ticks(note.start, score.tempo_bpm, ticks_per_beat)
            dur = _seconds_to_ticks(note.duration, score.tempo_bpm, ticks_per_beat)
            mtrack.add_note(note.pitch, start, max(1, dur), velocity=note.velocity)
        midi.add_track(mtrack)
    return midi


def midi_to_score(midi: MidiFile) -> Score:
    """把 :class:`~raga.midi.writer.MidiFile` 还原成 :class:`Score`（tick -> 秒）。"""
    ticks_per_beat = midi.ticks_per_beat
    tempo = midi.tempo_bpm
    seconds_per_tick = 60.0 / (tempo * ticks_per_beat)
    score = Score(tempo_bpm=tempo, tracks=[])
    for mtrack in midi.tracks:
        track = Track(name=mtrack.name)
        for note in mtrack.notes:
            start = note.start_tick * seconds_per_tick
            end = (note.start_tick + note.duration_tick) * seconds_per_tick
            track.notes.append(Note(note.pitch, start, end, velocity=note.velocity))
        score.add_track(track)
    return score


def write_midi(score: Score, path: str | Path, ticks_per_beat: int = 480) -> None:
    """把乐谱写成 ``.mid`` 文件的便捷函数。"""
    score_to_midi(score, ticks_per_beat=ticks_per_beat).save(path)


def read_score(path: str | Path) -> Score:
    """读取 ``.mid`` 文件并转成 :class:`Score` 的便捷函数。"""
    return midi_to_score(_read_midi_file(path))
