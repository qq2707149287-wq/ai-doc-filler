#!/bin/bash
# deploy.sh - Python 命令兼容入口脚本
# 自动探测 python3 / python，避免不同环境命令名不同导致启动失败

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

for cmd in python3 python; do
    if command -v "$cmd" &>/dev/null; then
        exec "$cmd" "$SCRIPT_DIR/deploy.py" "$@"
    fi
done

echo "❌ 未找到 python3 或 python，请先安装 Python 3"
exit 1
