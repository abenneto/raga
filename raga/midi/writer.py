"""标准 MIDI 文件写出。

以 ``(音高, 起拍, 时值, 力度)`` 描述音符，内部转成绝对 tick 的 Note On/Off 事件，排序后按
时间增量写成一条或多条轨道，最终拼成 format 0（单轨）或 format 1（多轨）的 SMF 字节流。
"""

from __future__ import annotations

from dataclasses import dataclass, field

from raga.exceptions import MidiError
from raga.midi.message import (
    encode_varlen,
    end_of_track,
    note_off,
    note_on,
    track_name,
)


@dataclass
class NoteEvent:
    """一个待写出的音符：时间以 tick 计（每四分音符 ``ticks_per_beat`` 个 tick）。"""

    pitch: int
    start_tick: int
    duration_tick: int
    velocity: int = 80
    channel: int = 0

    def __post_init__(self) -> None:
        if self.duration_tick <= 0:
            raise MidiError("音符时值必须为正")
        if self.start_tick < 0:
            raise MidiError("音符起始 tick 不能为负")


@dataclass
class MidiTrack:
    """一条轨道：一组音符加可选的轨道名。"""

    name: str = ""
    notes: list[NoteEvent] = field(default_factory=list)

    def add_note(
        self, pitch: int, start_tick: int, duration_tick: int, velocity: int = 80
    ) -> None:
        self.notes.append(NoteEvent(pitch, start_tick, duration_tick, velocity))

    def _encode(self) -> bytes:
        """把本轨道编码成不含头部的事件字节流（含结尾 meta）。"""
        events: list[tuple[int, int, bytes]] = []
        # 次序键：同一 tick 上先关后开，避免同音重叠时被提前掐断。
        for note in self.notes:
            events.append((note.start_tick, 1, note_on(note.channel, note.pitch, note.velocity)))
            off_tick = note.start_tick + note.duration_tick
            events.append((off_tick, 0, note_off(note.channel, note.pitch)))
        events.sort(key=lambda e: (e[0], e[1]))

        stream = bytearray()
        if self.name:
            stream += encode_varlen(0) + track_name(self.name)
        prev_tick = 0
        for tick, _, payload in events:
            stream += encode_varlen(tick - prev_tick) + payload
            prev_tick = tick
        stream += encode_varlen(0) + end_of_track()
        return bytes(stream)
