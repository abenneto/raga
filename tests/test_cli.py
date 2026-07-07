"""命令行接口的测试。"""

from __future__ import annotations

import numpy as np

from raga.cli import main
from raga.io import write_wav
from raga.theory import midi_to_hz


def _write_tone(path, midi, sr=22050, duration=1.0) -> None:
    t = np.arange(int(duration * sr), dtype=np.float64) / sr
    sig = 0.5 * np.sin(2.0 * np.pi * float(midi_to_hz(midi)) * t)
    write_wav(path, sig, sr)


def test_version(capsys) -> None:
    assert main(["--version"]) == 0
    assert "raga" in capsys.readouterr().out


def test_no_command_prints_help() -> None:
    assert main([]) == 1


def test_pitch_on_tone(tmp_path, capsys) -> None:
    wav = tmp_path / "a4.wav"
    _write_tone(wav, 69)
    out_csv = tmp_path / "f0.csv"
    assert main(["pitch", str(wav), "-o", str(out_csv)]) == 0
    assert out_csv.is_file()
    assert "浊音占比" in capsys.readouterr().out


def test_gen_writes_midi(tmp_path, capsys) -> None:
    out = tmp_path / "tune.mid"
    args = ["gen", "-o", str(out), "--tonic", "C", "--scale", "major", "--notes", "8"]
    code = main([*args, "--seed", "0"])
    assert code == 0
    assert out.is_file()
    assert out.read_bytes()[:4] == b"MThd"


def test_key_on_tone(tmp_path, capsys) -> None:
    wav = tmp_path / "c.wav"
    _write_tone(wav, 60)
    assert main(["key", str(wav)]) == 0
    assert "调性" in capsys.readouterr().out


def test_missing_file_returns_error(tmp_path) -> None:
    # RagaError 会向上冒泡；这里确认它确实被抛出。
    import pytest

    from raga.exceptions import RagaError

    with pytest.raises(RagaError):
        main(["pitch", str(tmp_path / "nope.wav")])
