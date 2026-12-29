#!/usr/bin/env bash
# 起点快捷入口（兼容旧用法）：等价于 bash start.sh qidian "$@"
# 统一入口为 start.sh，启动时可选择番茄 / 起点。
cd "$(dirname "$0")" || exit 1
exec bash start.sh qidian "$@"
