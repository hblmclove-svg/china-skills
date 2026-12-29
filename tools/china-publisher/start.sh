#!/usr/bin/env bash
# china-publisher 统一启动入口 (macOS / Linux)
# 由原 fanqie-publisher 的 run.sh 改名并扩展而来：启动时选择番茄 / 起点。
#
# 用法：
#   bash start.sh                    # 交互式选择平台，然后打开对应 GUI
#   bash start.sh fanqie             # 直接打开番茄 GUI
#   bash start.sh qidian             # 直接打开起点 GUI
#   bash start.sh qidian login       # 直接调用起点 CLI（后续参数原样透传）
#   bash start.sh fanqie --help      # 直接调用番茄 CLI（后续参数原样透传）
# 环境变量：
#   CHINA_PUBLISHER_PLATFORM=fanqie|qidian  # 非交互时指定平台，跳过菜单
#   CHINA_PUBLISHER_PYTHON=/path/to/python3 # 手动指定 Python 解释器
#   CHINA_PUBLISHER_PW_MIRROR=1             # 使用国内镜像下载 Chromium
cd "$(dirname "$0")" || exit 1

# --- 1) 解析平台参数 -------------------------------------------------------
PLATFORM=""
if [ $# -gt 0 ]; then
    case "$1" in
        fanqie|番茄|f|-f)
            PLATFORM="fanqie"; shift ;;
        qidian|起点|q|-q)
            PLATFORM="qidian"; shift ;;
    esac
fi

if [ -z "$PLATFORM" ]; then
    PLATFORM="${CHINA_PUBLISHER_PLATFORM:-}"
fi

if [ -z "$PLATFORM" ]; then
    if [ -t 0 ]; then
        echo "=========================================="
        echo "  china-publisher · 批量上传工具"
        echo "=========================================="
        echo "  1) 番茄小说  (fanqie)"
        echo "  2) 起点中文网 (qidian)"
        echo "  0) 退出"
        echo
        printf "请选择平台 [1/2，回车默认 1]: "
        IFS= read -r choice || choice=""
        case "$choice" in
            2|qidian|起点|Q|q) PLATFORM="qidian" ;;
            0|exit) echo "已退出。"; exit 0 ;;
            *) PLATFORM="fanqie" ;;
        esac
    else
        # 非交互环境（脚本/双击无终端）默认番茄，避免卡住
        PLATFORM="fanqie"
        echo "[*] 非交互环境，默认使用番茄平台；可用 CHINA_PUBLISHER_PLATFORM=qidian 或 bash start.sh qidian 指定。"
    fi
fi

case "$PLATFORM" in
    fanqie|qidian) ;;
    *)
        echo "[!] 未知平台：$PLATFORM（可选 fanqie / qidian）"
        exit 1 ;;
esac

# --- 2) 挑选 Python >= 3.10 且带 tkinter 的解释器 --------------------------
# macOS 自带的 /usr/bin/python3 通常是 3.9.6，这里不能只看 PATH 里的 python3。
CANDIDATES=()
if [ -n "$CHINA_PUBLISHER_PYTHON" ]; then
    CANDIDATES+=("$CHINA_PUBLISHER_PYTHON")
fi

# 1) PATH 中的常规命令名（高版本优先；3.10 以下会被下面的校验淘汰）
for name in python3.13 python3.12 python3.11 python3.10 python3 python; do
    p="$(command -v "$name" 2>/dev/null)" && CANDIDATES+=("$p")
done

# 2) Homebrew
if command -v brew &>/dev/null; then
    brew_prefix="$(brew --prefix 2>/dev/null)"
    for v in 3.13 3.12 3.11 3.10; do
        [ -x "$brew_prefix/bin/python$v" ] && CANDIDATES+=("$brew_prefix/bin/python$v")
    done
    [ -x "$brew_prefix/bin/python3" ] && CANDIDATES+=("$brew_prefix/bin/python3")
fi

# 3) python.org 官方安装包 / pyenv / WorkBuddy 内置解释器
for v in 3.13 3.12 3.11 3.10; do
    [ -x "/Library/Frameworks/Python.framework/Versions/$v/bin/python3" ] && \
        CANDIDATES+=("/Library/Frameworks/Python.framework/Versions/$v/bin/python3")
done
[ -x "$HOME/.pyenv/shims/python3" ] && CANDIDATES+=("$HOME/.pyenv/shims/python3")
for p in "$HOME"/.workbuddy/binaries/python/versions/*/bin/python3; do
    [ -x "$p" ] && CANDIDATES+=("$p")
done

# 必须同时满足：版本 >= 3.10（代码用了 PEP 604 的 X | None 标注）且 tkinter 可用（GUI 依赖）
PY=""
for p in "${CANDIDATES[@]}"; do
    [ -x "$p" ] || continue
    "$p" -c "import sys, tkinter; sys.exit(0 if sys.version_info >= (3, 10) else 1)" &>/dev/null || continue
    PY="$p"
    break
done

if [ -z "$PY" ]; then
    echo "[!] 未找到 Python 3.10+（且带 tkinter）的解释器。当前 PATH 中的 python3："
    python3 --version 2>/dev/null || echo "    (python3 不存在)"
    echo
    echo "[*] 安装方式（任选其一）："
    echo "    macOS:  brew install python@3.12 python-tk@3.12"
    echo "    macOS:  或到 https://www.python.org/downloads/ 下载 3.12 安装包"
    echo "    Linux:  sudo apt install python3-tk   （并确保 python3 >= 3.10）"
    echo
    echo "[*] 装好后重新运行 bash start.sh；若已装但未被找到，可直接指定："
    echo "    CHINA_PUBLISHER_PYTHON=/path/to/python3 bash start.sh"
    exit 1
fi

echo "[*] Python: $PY ($("$PY" --version 2>&1))"
echo "[*] 平台: $PLATFORM"

# --- 3) 依赖与浏览器内核（幂等） -------------------------------------------
# 国内网络下载浏览器内核慢时可用镜像加速：CHINA_PUBLISHER_PW_MIRROR=1 bash start.sh
# （也可自行 export PLAYWRIGHT_DOWNLOAD_HOST=... 覆盖）
if [ "$CHINA_PUBLISHER_PW_MIRROR" = "1" ] && [ -z "$PLAYWRIGHT_DOWNLOAD_HOST" ]; then
    export PLAYWRIGHT_DOWNLOAD_HOST="https://cdn.npmmirror.com/binaries/playwright"
    echo "[*] Browser mirror: $PLAYWRIGHT_DOWNLOAD_HOST"
fi

if ! "$PY" -c "import playwright" &>/dev/null; then
    echo "[*] Installing dependencies..."
    "$PY" -m pip install -r requirements.txt || { echo "[!] pip install failed"; exit 1; }
fi

# 幂等：浏览器版本已对则秒退，不对/缺失则自动下载
# 解决 Playwright 升级后浏览器没同步的"Executable doesn't exist"问题
"$PY" -m playwright install chromium || { echo "[!] Browser engine install failed"; exit 1; }

# --- 4) 启动 GUI 或透传 CLI ------------------------------------------------
if [ "$PLATFORM" = "qidian" ]; then
    if [ $# -eq 0 ]; then
        exec "$PY" qidian_gui.py
    else
        exec "$PY" qidian_publisher.py "$@"
    fi
else
    if [ $# -eq 0 ]; then
        exec "$PY" china_publisher_gui.py
    else
        exec "$PY" china_publisher.py "$@"
    fi
fi
