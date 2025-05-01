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

from raga import __version__


def build_parser() -> argparse.ArgumentParser:
    """构造顶层参数解析器及各子命令。"""
    parser = argparse.ArgumentParser(
        prog="raga",
        description="音乐信息检索与符号生成工具箱",
    )
    parser.add_argument("--version", action="store_true", help="打印版本号后退出")
    parser.add_subparsers(dest="command")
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
