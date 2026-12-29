#!/usr/bin/env bash
# china-publisher 起点批量上传 launcher (macOS / Linux)
# 复用 start.sh 的 Python 3.10+ / tkinter 探测规则，不改动番茄入口。
cd "$(dirname "$0")" || exit 1

CANDIDATES=()
if [ -n "$CHINA_PUBLISHER_PYTHON" ]; then
    CANDIDATES+=("$CHINA_PUBLISHER_PYTHON")
fi
for name in python3.13 python3.12 python3.11 python3.10 python3; do
    p="$(command -v "$name" 2>/dev/null)" && CANDIDATES+=("$p")
done
if command -v brew &>/dev/null; then
    brew_prefix="$(brew --prefix 2>/dev/null)"
    for v in 3.13 3.12 3.11 3.10; do
        [ -x "$brew_prefix/bin/python$v" ] && CANDIDATES+=("$brew_prefix/bin/python$v")
    done
    [ -x "$brew_prefix/bin/python3" ] && CANDIDATES+=("$brew_prefix/bin/python3")
fi
for v in 3.13 3.12 3.11 3.10; do
    [ -x "/Library/Frameworks/Python.framework/Versions/$v/bin/python3" ] && \
        CANDIDATES+=("/Library/Frameworks/Python.framework/Versions/$v/bin/python3")
done
for p in "$HOME"/.workbuddy/binaries/python/versions/*/bin/python3; do
    [ -x "$p" ] && CANDIDATES+=("$p")
done

PY=""
for p in "${CANDIDATES[@]}"; do
    [ -x "$p" ] || continue
    "$p" -c "import sys, tkinter; sys.exit(0 if sys.version_info >= (3, 10) else 1)" &>/dev/null || continue
    PY="$p"
    break
done

if [ -z "$PY" ]; then
    echo "[!] 未找到 Python 3.10+（且带 tkinter）的解释器。请先运行 bash start.sh 完成环境准备。"
    exit 1
fi

if ! "$PY" -c "import playwright" &>/dev/null; then
    echo "[*] 安装依赖..."
    "$PY" -m pip install -r requirements.txt || exit 1
fi
if [ "$CHINA_PUBLISHER_PW_MIRROR" = "1" ] && [ -z "$PLAYWRIGHT_DOWNLOAD_HOST" ]; then
    export PLAYWRIGHT_DOWNLOAD_HOST="https://cdn.npmmirror.com/binaries/playwright"
fi
"$PY" -m playwright install chromium || { echo "[!] 浏览器内核安装失败"; exit 1; }

# 无参数直接启动 GUI；传子命令则转给 CLI（如 bash start-qidian.sh check ./chapters）
if [ $# -eq 0 ]; then
    exec "$PY" qidian_gui.py
else
    exec "$PY" qidian_publisher.py "$@"
fi
