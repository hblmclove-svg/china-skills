#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TARGET="${1:-$REPO_ROOT/skills}"

EXPECTED=(
  china-novel china-novel-cover china-novel-deslop china-novel-import
  china-novel-long-analyze china-novel-long-scan china-novel-long-write
  china-novel-publish china-novel-review china-novel-setup
  china-novel-short-analyze china-novel-short-scan china-novel-short-write
  china-drama china-drama-assets china-drama-breakdown china-drama-develop
  china-drama-edit china-drama-image-prompts china-drama-novel-analyze
  china-drama-produce china-drama-review china-drama-storyboard
  china-drama-video-prompts china-drama-write
  chinese-novelist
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

if [[ -f "$TARGET/china-novel/VERSION" ]]; then
  echo "小说套件（原 oh-story）版本: $(cat "$TARGET/china-novel/VERSION")"
fi

PUBLISHER="$REPO_ROOT/tools/china-publisher"
for f in china_publisher.py china_publisher_gui.py start.sh start.bat requirements.txt LICENSE USAGE.md; do
  if [[ ! -f "$PUBLISHER/$f" ]]; then
    echo "✗ 缺失 china-publisher 文件: $f"
    errors=$((errors + 1))
  fi
done
[[ $errors -eq 0 ]] && echo "✓ china-publisher（番茄批量上传工具）齐全"

if [[ $errors -gt 0 ]]; then
  echo "校验失败：$errors 项异常" >&2
  exit 1
fi
echo "校验通过：${#EXPECTED[@]}/${#EXPECTED[@]} 个 skill 齐全。"
