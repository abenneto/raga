"""MIDI 底层字节编解码：变长量（VLQ）与基础事件。

SMF 用“变长量”存储时间增量与部分长度字段：每字节低 7 位有效，最高位为 1 表示后面还有
字节。这里把编码 / 解码与事件构造集中在一处，供 writer / reader 复用。
"""

from __future__ import annotations

from raga.exceptions import MidiError


def encode_varlen(value: int) -> bytes:
    """把非负整数编码成 MIDI 变长量。"""
    if value < 0:
        raise MidiError(f"变长量不能为负：{value}")
    buffer = [value & 0x7F]
    value >>= 7
    while value:
        buffer.append((value & 0x7F) | 0x80)
        value >>= 7
    return bytes(reversed(buffer))


def decode_varlen(data: bytes, offset: int = 0) -> tuple[int, int]:
    """从 ``data[offset:]`` 解码一个变长量，返回 ``(value, next_offset)``。"""
    value = 0
    pos = offset
    while True:
        if pos >= len(data):
            raise MidiError("变长量在数据结束前未终止")
        byte = data[pos]
        value = (value << 7) | (byte & 0x7F)
        pos += 1
        if not byte & 0x80:
            break
    return value, pos


# 通道声音消息与 meta 事件的状态字节。
NOTE_OFF = 0x80
NOTE_ON = 0x90
META = 0xFF
META_TRACK_NAME = 0x03
META_SET_TEMPO = 0x51
META_END_OF_TRACK = 0x2F


def _clamp7(value: int) -> int:
    """把音高 / 力度夹到合法的 7 位范围 ``[0, 127]``。"""
    return max(0, min(127, int(value)))


def note_on(channel: int, pitch: int, velocity: int) -> bytes:
    """构造 Note On 的状态 + 数据字节（不含前置的时间增量）。"""
    return bytes([NOTE_ON | (channel & 0x0F), _clamp7(pitch), _clamp7(velocity)])


def note_off(channel: int, pitch: int, velocity: int = 0) -> bytes:
    """构造 Note Off 的状态 + 数据字节。"""
    return bytes([NOTE_OFF | (channel & 0x0F), _clamp7(pitch), _clamp7(velocity)])


def meta_event(kind: int, payload: bytes) -> bytes:
    """构造一个 meta 事件：``FF <kind> <len> <payload>``。"""
    return bytes([META, kind]) + encode_varlen(len(payload)) + payload


def set_tempo(microseconds_per_beat: int) -> bytes:
    """速度 meta 事件；参数是每四分音符的微秒数（``60_000_000 / bpm``）。"""
    us = int(microseconds_per_beat)
    payload = us.to_bytes(3, "big")
    return meta_event(META_SET_TEMPO, payload)


def track_name(name: str) -> bytes:
    """轨道名 meta 事件。"""
    return meta_event(META_TRACK_NAME, name.encode("utf-8"))


def end_of_track() -> bytes:
    """轨道结束 meta 事件（每条轨道必须以它收尾）。"""
    return meta_event(META_END_OF_TRACK, b"")
