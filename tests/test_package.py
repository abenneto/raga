"""最基础的冒烟测试：包能被导入且带有版本号。"""

from __future__ import annotations

import raga


def test_has_version() -> None:
    assert isinstance(raga.__version__, str)
    assert raga.__version__.count(".") >= 1
