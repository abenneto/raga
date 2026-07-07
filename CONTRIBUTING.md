# 贡献指南

感谢有兴趣参与 raga。这是一个偏研究与教学的小项目，欢迎 issue 讨论与 PR。

## 开发环境

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pre-commit install
```

## 提交前自查

请确保以下命令全部通过（CI 也会跑同样的检查）：

```bash
ruff check .            # 静态检查
ruff format --check .   # 代码风格
mypy                    # 类型检查
pytest --cov=raga       # 测试与覆盖率
```

## 代码约定

- 只依赖 NumPy / SciPy；新增第三方依赖需要在 issue 里先讨论。
- 公开函数写类型标注与简短 docstring（中文即可），解释“为什么”而非“做什么”。
- 尽量向量化，避免逐样本的 Python 循环；性能敏感处附一句说明。
- 新增功能请配套测试；数值算法优先用合成信号做可复现的断言。

## 分支与提交

- 从 `main` 切分支，PR 合并回 `main`。
- 提交信息推荐 [Conventional Commits](https://www.conventionalcommits.org/) 风格，例如
  `feat(pitch): ...`、`fix(chords): ...`，但不强制。

## 报告问题

用 issue 模板，尽量给出最小可复现代码、音频的采样率/时长，以及 raga 与 NumPy/SciPy 版本。
