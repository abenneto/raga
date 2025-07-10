#!/usr/bin/env bash
# 本地一键跑齐 CI 里的全部检查：静态检查、风格、类型、测试。
set -euo pipefail

echo "==> ruff check"
ruff check .

echo "==> ruff format --check"
ruff format --check .

echo "==> mypy"
mypy

echo "==> pytest"
pytest --cov=raga --cov-report=term-missing

echo "全部通过 ✅"
