"""标准 MIDI 文件写出。

以 ``(音高, 起拍, 时值, 力度)`` 描述音符，内部转成绝对 tick 的 Note On/Off 事件，排序后按
时间增量写成一条或多条轨道，最终拼成 format 0（单轨）或 format 1（多轨）的 SMF 字节流。
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from raga.exceptions import MidiError
from raga.midi.message import (
    encode_varlen,
    end_of_track,
    note_off,
    note_on,
    set_tempo,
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


def _chunk(tag: bytes, body: bytes) -> bytes:
    """把 ``body`` 包成 ``<tag><uint32 长度><body>`` 的 SMF 块。"""
    return tag + len(body).to_bytes(4, "big") + body


@dataclass
class MidiFile:
    """一个 SMF 文件：若干轨道 + 全局速度与分辨率。"""

    ticks_per_beat: int = 480
    tempo_bpm: float = 120.0
    tracks: list[MidiTrack] = field(default_factory=list)

    def add_track(self, track: MidiTrack) -> None:
        self.tracks.append(track)

    def to_bytes(self) -> bytes:
        """序列化成完整的 SMF 字节流。

        单轨用 format 0，多轨用 format 1。速度事件写在第一条轨道开头，作用于整曲。
        """
        if not self.tracks:
            raise MidiError("至少需要一条轨道")
        fmt = 0 if len(self.tracks) == 1 else 1
        header = (
            fmt.to_bytes(2, "big")
            + len(self.tracks).to_bytes(2, "big")
            + self.ticks_per_beat.to_bytes(2, "big")
        )
        out = _chunk(b"MThd", header)

        tempo_prefix = encode_varlen(0) + set_tempo(int(round(60_000_000 / self.tempo_bpm)))
        for i, track in enumerate(self.tracks):
            body = track._encode()
            if i == 0:
                body = tempo_prefix + body
            out += _chunk(b"MTrk", body)
        return out

    def save(self, path: str | Path) -> None:
        """写出到磁盘。"""
        Path(path).write_bytes(self.to_bytes())
