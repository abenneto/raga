"""极简的标准 MIDI 文件（SMF）读写，纯 Python 实现、零依赖。

只覆盖符号音乐生成 / 分析真正需要的子集：单 / 多轨（format 0/1）、音符开关、以及速度与
轨道名等常用 meta 事件。刻意不追求覆盖 SMF 规范的全部边角，以保持代码简单可读。
"""

from __future__ import annotations
