"""``raga`` 命令行入口。

子命令：

- ``pitch``   估计基频轨迹
- ``chords``  识别和弦进行
- ``key``     估计整体调性
- ``tempo``   估计速度与节拍点
- ``gen``     生成一条旋律并写成 MIDI

设计上只做参数解析与 I/O，真正的计算都委托给库函数。
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

import numpy as np

from raga import __version__
from raga.chords import recognize_chords
from raga.exceptions import RagaError
from raga.generate import random_walk_melody
from raga.io import read_wav
from raga.key import estimate_key
from raga.pitch import estimate_f0, f0_to_midi
from raga.score import write_midi
from raga.tempo import track_beats
from raga.theory import note_name_to_midi


def _load_input(path: str) -> tuple:
    """读取输入音频，文件不存在时给出清晰的报错而非底层栈信息。"""
    if not Path(path).is_file():
        raise RagaError(f"找不到输入文件：{path}")
    return read_wav(path)


def _cmd_pitch(args: argparse.Namespace) -> int:
    signal, sr = _load_input(args.input)
    f0 = estimate_f0(signal, sr, method=args.method, hop_length=args.hop)
    voiced = float((f0 > 0).mean())
    if args.output:
        midi = f0_to_midi(f0)
        rows = np.column_stack([f0, midi])
        np.savetxt(args.output, rows, delimiter=",", header="f0_hz,midi", comments="")
        print(f"F0 帧数 {f0.size}，浊音占比 {voiced:.1%} -> {args.output}")
    else:
        print(f"F0 帧数 {f0.size}，浊音占比 {voiced:.1%}")
    return 0


def _cmd_chords(args: argparse.Namespace) -> int:
    signal, sr = _load_input(args.input)
    segments = recognize_chords(signal, sr)
    named = [s for s in segments if s.label != "N"]
    print(f"识别到 {len(named)} 个和弦段：")
    for seg in named:
        print(f"  {seg.start:6.2f}s - {seg.end:6.2f}s  {seg.label}")
    return 0


def _cmd_key(args: argparse.Namespace) -> int:
    signal, sr = _load_input(args.input)
    result = estimate_key(signal, sr)
    print(f"调性：{result.name}（相关度 {result.score:.3f}）")
    return 0


def _cmd_tempo(args: argparse.Namespace) -> int:
    signal, sr = _load_input(args.input)
    beats, bpm = track_beats(signal, sr)
    print(f"速度约 {bpm:.1f} BPM，检出 {beats.size} 个节拍点")
    if args.show_beats and beats.size:
        print("  " + ", ".join(f"{t:.2f}" for t in beats))
    return 0


def _cmd_gen(args: argparse.Namespace) -> int:
    tonic = note_name_to_midi(args.tonic) % 12
    score = random_walk_melody(
        tonic=tonic,
        scale=args.scale,
        n_notes=args.notes,
        tempo_bpm=args.tempo,
        seed=args.seed,
    )
    write_midi(score, args.output)
    print(f"已生成 {args.notes} 音符的 {args.tonic} {args.scale} 旋律 -> {args.output}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    """构造顶层参数解析器及各子命令。"""
    parser = argparse.ArgumentParser(
        prog="raga",
        description="音乐信息检索与符号生成工具箱",
    )
    parser.add_argument("--version", action="store_true", help="打印版本号后退出")
    subparsers = parser.add_subparsers(dest="command")

    pitch = subparsers.add_parser("pitch", help="估计基频轨迹")
    pitch.add_argument("input", help="输入 WAV 文件路径")
    pitch.add_argument("-o", "--output", help="把 (f0,midi) 写成 CSV 的路径")
    pitch.add_argument("--method", default="yin", choices=["yin", "autocorrelation"])
    pitch.add_argument("--hop", type=int, default=512, help="帧移（样点）")
    pitch.set_defaults(handler=_cmd_pitch)

    chords = subparsers.add_parser("chords", help="识别和弦进行")
    chords.add_argument("input", help="输入 WAV 文件路径")
    chords.set_defaults(handler=_cmd_chords)

    key = subparsers.add_parser("key", help="估计整体调性")
    key.add_argument("input", help="输入 WAV 文件路径")
    key.set_defaults(handler=_cmd_key)

    tempo = subparsers.add_parser("tempo", help="估计速度与节拍点")
    tempo.add_argument("input", help="输入 WAV 文件路径")
    tempo.add_argument("--show-beats", action="store_true", help="同时打印各节拍时间")
    tempo.set_defaults(handler=_cmd_tempo)

    gen = subparsers.add_parser("gen", help="生成旋律并写成 MIDI")
    gen.add_argument("-o", "--output", default="melody.mid", help="输出 MIDI 路径")
    gen.add_argument("--tonic", default="C", help="主音音名，如 C、A、F#")
    gen.add_argument("--scale", default="major", help="调式名，如 major、dorian、pentatonic_minor")
    gen.add_argument("--notes", type=int, default=16, help="音符数")
    gen.add_argument("--tempo", type=float, default=100.0, help="速度（BPM）")
    gen.add_argument("--seed", type=int, default=None, help="随机种子，用于可复现")
    gen.set_defaults(handler=_cmd_gen)

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """命令行主入口。返回进程退出码。"""
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.version:
        print(f"raga {__version__}")
        return 0

    handler = getattr(args, "handler", None)
    if handler is None:
        parser.print_help()
        return 1
    return int(handler(args))


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
