"""符号生成的测试：调式约束、可复现性、和声。"""

from __future__ import annotations

import pytest

from raga.exceptions import InvalidParameterError
from raga.generate import (
    MarkovMelody,
    build_scale,
    chord_progression,
    random_walk_melody,
    scale_intervals,
    snap_to_scale,
)


def test_build_scale_c_major() -> None:
    pitches = build_scale(0, "major", low=60, high=72)
    # C 大调白键：C D E F G A B C。
    assert pitches == [60, 62, 64, 65, 67, 69, 71, 72]


def test_snap_to_scale() -> None:
    # C# (61) 不在 C 大调，最近的音阶音是 C(60) 或 D(62)，取较近的 C。
    assert snap_to_scale(61, 0, "major") in {60, 62}
    assert snap_to_scale(64, 0, "major") == 64


def test_random_walk_stays_in_scale() -> None:
    score = random_walk_melody(tonic=2, scale="dorian", n_notes=32, seed=7)
    allowed = set(scale_intervals("dorian"))
    for note in score.tracks[0].notes:
        assert (note.pitch - 2) % 12 in allowed


def test_random_walk_is_reproducible() -> None:
    a = random_walk_melody(tonic=0, scale="major", n_notes=20, seed=42)
    b = random_walk_melody(tonic=0, scale="major", n_notes=20, seed=42)
    assert [n.pitch for n in a.tracks[0].notes] == [n.pitch for n in b.tracks[0].notes]


def test_random_walk_note_count() -> None:
    score = random_walk_melody(n_notes=12, seed=1)
    assert len(score.tracks[0].notes) == 12


def test_markov_learns_and_generates() -> None:
    model = MarkovMelody().fit([60, 62, 64, 65, 67, 65, 64, 62, 60])
    assert set(model.states) <= {60, 62, 64, 65, 67}
    score = model.generate(n_notes=16, seed=3)
    assert len(score.tracks[0].notes) == 16
    # 生成的音都来自训练集里出现过的状态。
    for note in score.tracks[0].notes:
        assert note.pitch in model.states


def test_markov_needs_two_notes() -> None:
    with pytest.raises(InvalidParameterError):
        MarkovMelody().fit([60])


def test_chord_progression_starts_on_tonic() -> None:
    score = chord_progression(tonic=0, scale="major", n_chords=4, seed=5)
    notes = score.tracks[0].notes
    assert notes
    # 第一个和弦应包含主音音级 C（0）。
    first_chord_pitches = [n.pitch % 12 for n in notes if n.start == 0.0]
    assert 0 in first_chord_pitches


def test_unknown_scale_raises() -> None:
    with pytest.raises(InvalidParameterError):
        build_scale(0, "bebop-super-locrian")
