"""乐谱容器与 MIDI 往返的测试。"""

from __future__ import annotations

import pytest

from raga.exceptions import InvalidParameterError
from raga.score import Note, Score, Track, midi_to_score, read_score, score_to_midi, write_midi


def test_note_validates_duration() -> None:
    with pytest.raises(InvalidParameterError):
        Note(pitch=60, start=1.0, end=1.0)


def test_note_name_and_duration() -> None:
    note = Note(pitch=60, start=0.0, end=0.5)
    assert note.name == "C4"
    assert note.duration == pytest.approx(0.5)


def test_track_duration() -> None:
    track = Track(name="lead")
    track.add(60, 0.0, 0.5)
    track.add(62, 0.5, 1.25)
    assert track.duration == pytest.approx(1.25)


def test_score_midi_roundtrip(tmp_path) -> None:
    track = Track(name="lead")
    track.add(60, 0.0, 0.5)
    track.add(64, 0.5, 1.0)
    track.add(67, 1.0, 2.0)
    score = Score(tempo_bpm=120.0, tracks=[track])

    path = tmp_path / "s.mid"
    write_midi(score, path)
    restored = read_score(path)

    assert restored.tempo_bpm == pytest.approx(120.0, abs=1.0)
    pitches = [n.pitch for n in restored.tracks[0].notes]
    assert pitches == [60, 64, 67]
    # 时间往返到毫秒级别应当接近。
    first = restored.tracks[0].notes[0]
    assert first.start == pytest.approx(0.0, abs=0.02)
    assert first.end == pytest.approx(0.5, abs=0.02)


def test_score_to_midi_uses_tempo() -> None:
    track = Track()
    track.add(60, 0.0, 1.0)  # 120 bpm 下 1 秒 = 2 拍 = 960 tick
    midi = score_to_midi(Score(tempo_bpm=120.0, tracks=[track]), ticks_per_beat=480)
    note = midi.tracks[0].notes[0]
    assert note.duration_tick == 960


def test_midi_to_score_empty() -> None:
    from raga.midi.writer import MidiFile, MidiTrack

    empty = MidiFile(tracks=[MidiTrack(name="x")])
    score = midi_to_score(empty)
    assert score.tracks[0].notes == []
