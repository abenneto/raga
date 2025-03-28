"""符号乐谱的高层容器。

:class:`Note` / :class:`Track` / :class:`Score` 以“秒 + MIDI 音高”描述音乐，比底层以 tick
计的 MIDI 事件更贴近使用者；与 :mod:`raga.midi` 之间可双向转换。
"""

from __future__ import annotations

from dataclasses import dataclass, field

from raga.exceptions import InvalidParameterError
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
