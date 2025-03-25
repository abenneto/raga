"""MIDI 变长量编解码与 SMF 读写往返的测试。"""

from __future__ import annotations

import pytest

from raga.exceptions import MidiError
from raga.midi.message import decode_varlen, encode_varlen
from raga.midi.reader import read_midi
from raga.midi.writer import MidiFile, MidiTrack, NoteEvent


@pytest.mark.parametrize("value", [0, 1, 127, 128, 8192, 0x0FFFFFFF])
def test_varlen_roundtrip(value) -> None:
    encoded = encode_varlen(value)
    decoded, offset = decode_varlen(encoded)
    assert decoded == value
    assert offset == len(encoded)


def test_varlen_known_encodings() -> None:
    # SMF 规范里的经典样例。
    assert encode_varlen(0x00) == b"\x00"
    assert encode_varlen(0x40) == b"\x40"
    assert encode_varlen(0x80) == b"\x81\x00"
    assert encode_varlen(0x2000) == b"\xc0\x00"


def test_negative_varlen_raises() -> None:
    with pytest.raises(MidiError):
        encode_varlen(-1)


def test_note_event_validates() -> None:
    with pytest.raises(MidiError):
        NoteEvent(pitch=60, start_tick=0, duration_tick=0)


def test_write_read_roundtrip(tmp_path) -> None:
    track = MidiTrack(name="melody")
    track.add_note(60, 0, 480, velocity=90)
    track.add_note(64, 480, 240)
    track.add_note(67, 720, 720)
    midi = MidiFile(ticks_per_beat=480, tempo_bpm=96.0, tracks=[track])

    path = tmp_path / "tune.mid"
    midi.save(path)
    back = read_midi(path)

    assert back.ticks_per_beat == 480
    assert round(back.tempo_bpm) == 96
    notes = sorted(back.tracks[0].notes, key=lambda n: n.start_tick)
    assert [(n.pitch, n.start_tick, n.duration_tick) for n in notes] == [
        (60, 0, 480),
        (64, 480, 240),
        (67, 720, 720),
    ]
    assert notes[0].velocity == 90


def test_multitrack_is_format1(tmp_path) -> None:
    a = MidiTrack(name="a")
    a.add_note(60, 0, 480)
    b = MidiTrack(name="b")
    b.add_note(48, 0, 960)
    midi = MidiFile(tracks=[a, b])
    data = midi.to_bytes()
    # format 在 MThd body 的前两个字节。
    assert data[8:10] == b"\x00\x01"
    back = read_midi_bytes(tmp_path, data)
    assert len(back.tracks) == 2


def read_midi_bytes(tmp_path, data):
    p = tmp_path / "multi.mid"
    p.write_bytes(data)
    return read_midi(p)


def test_reject_non_smf(tmp_path) -> None:
    p = tmp_path / "bad.mid"
    p.write_bytes(b"NOPE" + b"\x00" * 10)
    with pytest.raises(MidiError):
        read_midi(p)
