#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TARGET="${WORKBUDDY_SKILLS_DIR:-$HOME/.workbuddy/skills}"

if [[ ! -d "$REPO_ROOT/skills" ]]; then
  echo "找不到 $REPO_ROOT/skills，请在仓库根目录运行。" >&2
  exit 1
fi

mkdir -p "$TARGET"
echo "目标目录: $TARGET"

count=0
for skill_dir in "$REPO_ROOT"/skills/*/; do
  name="$(basename "$skill_dir")"
  if [[ ! -f "$skill_dir/SKILL.md" ]]; then
    echo "跳过（无 SKILL.md）: $name" >&2
    continue
  fi
  rsync -a --exclude='.DS_Store' "$skill_dir" "$TARGET/$name/"
  echo "  ✓ $name"
  count=$((count + 1))
done

echo "完成，已安装/更新 $count 个 skill。重启 WorkBuddy 后生效。"
if [[ -f "$REPO_ROOT/scripts/check.sh" ]]; then
  echo "--- 校验安装结果 ---"
  bash "$REPO_ROOT/scripts/check.sh" "$TARGET"
else
  echo "可运行 bash scripts/check.sh 校验。"
fi
