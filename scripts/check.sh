#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TARGET="${1:-$REPO_ROOT/skills}"
DEEP=0
[[ "${1:-}" == "--deep" ]] && { TARGET="$REPO_ROOT/skills"; DEEP=1; }
[[ "${2:-}" == "--deep" ]] && DEEP=1

EXPECTED=(
  browser-cdp
  china-novel china-novel-cover china-novel-deslop china-novel-import
  china-novel-long-analyze china-novel-long-scan china-novel-long-write
  china-novel-publish china-novel-review china-novel-setup
  china-novel-short-analyze china-novel-short-scan china-novel-short-write
  china-drama china-drama-assets china-drama-breakdown china-drama-develop
  china-drama-edit china-drama-image-prompts china-drama-novel-analyze
  china-drama-produce china-drama-review china-drama-storyboard
  china-drama-video-prompts china-drama-write
)

errors=0
for name in "${EXPECTED[@]}"; do
  skill="$TARGET/$name"
  if [[ ! -d "$skill" ]]; then
    echo "✗ 缺失目录: $name"
    errors=$((errors + 1))
    continue
  fi
  if [[ ! -f "$skill/SKILL.md" ]]; then
    echo "✗ 缺失 SKILL.md: $name"
    errors=$((errors + 1))
    continue
  fi
  if ! grep -q "^name: *$name" "$skill/SKILL.md"; then
    echo "✗ SKILL.md 的 name 不匹配: $name"
    errors=$((errors + 1))
    continue
  fi
  echo "✓ $name"
done

# 关键模板 / 启动文件（改名后易断裂，单独守住）
for f in \
  "$TARGET/china-drama/assets/project-template/china-drama.json" \
  "$TARGET/china-novel-setup/references/zcode/commands/china-novel.md" \
  "$TARGET/china-novel-setup/scripts/generate-opencode-assets.mjs" \
  "$TARGET/china-novel-setup/scripts/deploy-antigravity-skills.js" \
  "$TARGET/china-novel-long-scan/scripts/cdp-utils.js"
do
  if [[ ! -f "$f" ]]; then
    echo "✗ 缺失关键文件: ${f#$TARGET/}"
    errors=$((errors + 1))
  fi
done

# 命名一致性：不应再有「story」作为技能名被引用（英文语义/上游插件卸载说明除外）
if grep -rnE '^skills: *story\b|^name: *story\b|"story"|\bstory\*\b' \
  "$TARGET/china-novel-setup/scripts" \
  "$TARGET/china-novel-setup/references/zcode/commands" \
  "$TARGET/china-novel-setup/references/templates/hooks" \
  "$TARGET/china-novel/SKILL.md" 2>/dev/null | grep -v '^Binary' >/dev/null; then
  echo "✗ 发现旧技能名 story 的残留引用"
  errors=$((errors + 1))
fi

# china-publisher 核心文件
PUBLISHER="$REPO_ROOT/tools/china-publisher"
for f in china_publisher.py china_publisher_gui.py start.sh start.bat requirements.txt LICENSE USAGE.md \
  qidian_publisher.py qidian_gui.py start-qidian.sh start-qidian.bat QIDIAN-USAGE.md \
  platforms/qidian.py \
  tools/clean_drafts/clean_drafts.py tools/keep_ahead/keep_ahead.py tools/remap/remap.py; do
  if [[ ! -f "$PUBLISHER/$f" ]]; then
    echo "✗ 缺失 china-publisher 文件: $f"
    errors=$((errors + 1))
  fi
done
if grep -rn "bash run.sh\|run.bat / run.sh" "$PUBLISHER" --exclude-dir=__pycache__ 2>/dev/null | grep -q .; then
  echo "✗ china-publisher 仍有旧启动脚本名提示"
  errors=$((errors + 1))
fi
if ! grep -q 'qidian)' "$PUBLISHER/start.sh" 2>/dev/null || ! grep -q 'fanqie|番茄' "$PUBLISHER/start.sh" 2>/dev/null; then
  echo "✗ start.sh 缺少番茄/起点平台选择入口"
  errors=$((errors + 1))
fi

# 可执行权限
for f in "$REPO_ROOT/scripts/install.sh" "$REPO_ROOT/scripts/check.sh" \
         "$PUBLISHER/start.sh" "$PUBLISHER/start-qidian.sh"; do
  if [[ ! -x "$f" ]]; then
    echo "✗ 缺少可执行权限: ${f#$REPO_ROOT/}"
    errors=$((errors + 1))
  fi
done

if [[ -f "$TARGET/china-novel/VERSION" ]]; then
  echo "小说套件（原 oh-story）版本: $(cat "$TARGET/china-novel/VERSION")"
fi

# 深度校验：全量脚本语法
if [[ $DEEP -eq 1 ]]; then
  echo "--- 深度语法检查 ---"
  while IFS= read -r -d '' f; do
    node --check "$f" || { echo "✗ JS 语法错误: $f"; errors=$((errors + 1)); }
  done < <(find "$TARGET" -type f \( -name '*.js' -o -name '*.mjs' \) -print0)
  while IFS= read -r -d '' f; do
    python3 -m py_compile "$f" || { echo "✗ Python 语法错误: $f"; errors=$((errors + 1)); }
  done < <(find "$TARGET" "$PUBLISHER" -type f -name '*.py' -print0)
  while IFS= read -r -d '' f; do
    bash -n "$f" || { echo "✗ Shell 语法错误: $f"; errors=$((errors + 1)); }
  done < <(find "$TARGET" "$PUBLISHER" -type f -name '*.sh' -print0)
  find "$TARGET" "$PUBLISHER" -type d -name '__pycache__' -exec rm -rf {} + 2>/dev/null || true
fi

if [[ $errors -gt 0 ]]; then
  echo "校验失败：$errors 项异常" >&2
  exit 1
fi
echo "校验通过：${#EXPECTED[@]}/${#EXPECTED[@]} 个 skill 齐全，china-publisher 与关键模板正常。"
