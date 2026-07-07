"""标准 MIDI 文件读入。

解析 MThd / MTrk 块，把 Note On/Off 配对还原成 ``NoteEvent`` 音符，并读出速度与分辨率。
只支持写出侧用到的事件子集；遇到未知的通道消息会按其数据长度跳过。
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from raga.exceptions import MidiError
from raga.midi.message import META, META_SET_TEMPO, NOTE_OFF, NOTE_ON, decode_varlen
from raga.midi.writer import MidiFile, MidiTrack, NoteEvent


@dataclass
class _RunningNote:
    start_tick: int
    velocity: int


def _read_chunk(data: bytes, offset: int) -> tuple[bytes, bytes, int]:
    """读一个块，返回 ``(tag, body, next_offset)``。"""
    if offset + 8 > len(data):
        raise MidiError("文件在块头处意外结束")
    tag = data[offset : offset + 4]
    length = int.from_bytes(data[offset + 4 : offset + 8], "big")
    start = offset + 8
    end = start + length
    if end > len(data):
        raise MidiError(f"{tag!r} 块长度越界")
    return tag, data[start:end], end


def _parse_header(body: bytes) -> tuple[int, int]:
    """解析 MThd，返回 ``(format, ticks_per_beat)``。"""
    if len(body) < 6:
        raise MidiError("MThd 块过短")
    fmt = int.from_bytes(body[0:2], "big")
    ticks = int.from_bytes(body[4:6], "big")
    return fmt, ticks


def _parse_track(body: bytes) -> tuple[MidiTrack, int | None]:
    """解析一条 MTrk，返回 ``(track, tempo_us_or_None)``。"""
    track = MidiTrack()
    tempo_us: int | None = None
    pending: dict[tuple[int, int], _RunningNote] = {}
    pos = 0
    abs_tick = 0
    status = 0

    while pos < len(body):
        delta, pos = decode_varlen(body, pos)
        abs_tick += delta
        if pos >= len(body):
            break
        byte = body[pos]
        if byte & 0x80:
            status = byte
            pos += 1
        # 若 byte 无高位，则沿用上一状态（running status），不消费该字节。

        event = status & 0xF0
        channel = status & 0x0F
        if status == META:
            kind = body[pos]
            length, pos = decode_varlen(body, pos + 1)
            payload = body[pos : pos + length]
            pos += length
            if kind == META_SET_TEMPO and length == 3:
                tempo_us = int.from_bytes(payload, "big")
        elif event in (NOTE_ON, NOTE_OFF):
            pitch = body[pos]
            velocity = body[pos + 1]
            pos += 2
            _handle_note(track, pending, event, channel, pitch, velocity, abs_tick)
        else:
            # 其它通道消息：Program Change (0xC0) 与 Channel Pressure (0xD0) 只有 1 个数据
            # 字节，其余（控制器、弯音等）有 2 个。按 1 字节跳过会错位，需分别处理。
            pos += 1 if event in (0xC0, 0xD0) else 2

    return track, tempo_us


def _handle_note(
    track: MidiTrack,
    pending: dict[tuple[int, int], _RunningNote],
    event: int,
    channel: int,
    pitch: int,
    velocity: int,
    abs_tick: int,
) -> None:
    """把 Note On/Off 配对成音符；力度为 0 的 Note On 视作 Note Off。"""
    key = (channel, pitch)
    if event == NOTE_ON and velocity > 0:
        pending[key] = _RunningNote(start_tick=abs_tick, velocity=velocity)
    else:
        started = pending.pop(key, None)
        if started is not None:
            duration = max(1, abs_tick - started.start_tick)
            track.notes.append(
                NoteEvent(pitch, started.start_tick, duration, started.velocity, channel)
            )


def read_midi(path: str | Path) -> MidiFile:
    """读取一个 SMF 文件，返回 :class:`~raga.midi.writer.MidiFile`。"""
    data = Path(path).read_bytes()
    tag, header, pos = _read_chunk(data, 0)
    if tag != b"MThd":
        raise MidiError("不是有效的 SMF：缺少 MThd")
    _, ticks_per_beat = _parse_header(header)

    midi = MidiFile(ticks_per_beat=ticks_per_beat, tracks=[])
    while pos < len(data):
        tag, body, pos = _read_chunk(data, pos)
        if tag != b"MTrk":
            continue
        track, tempo_us = _parse_track(body)
        if tempo_us:
            midi.tempo_bpm = 60_000_000 / tempo_us
        midi.tracks.append(track)
    return midi
