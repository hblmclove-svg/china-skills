# 安装 / 恢复 / 更新

## 一、WorkBuddy 一键还原（最常用）

```bash
bash scripts/install.sh
bash scripts/check.sh
```

`install.sh` 只复制/覆盖这 26 个 skill（25 个 `china-*` + `browser-cdp`）到 `~/.workbuddy/skills/`，不会删除其他 skill，也不会动小说/漫剧项目目录，装完自动运行校验；重启 WorkBuddy 生效。

手动等价命令：`cp -R skills/. ~/.workbuddy/skills/`。

> 注意：本机若仍装着改名前旧的 `story*`、`short-drama*` 目录，会得到两套同名能力。想彻底切换成 `china-*` 时，把旧的 `story*` / `short-drama*` 移走即可（本脚本不会自动删除）。

## 二、项目级部署

- **小说（`china-novel*`）**：进入小说项目目录，说「按 `@skill:china-novel-setup` 部署」；会生成项目本地 `skills/`、`AGENTS.md`、`.story-deployed`（记录 `agents_version`、`setup_skill_version`、`target_cli`）。长篇连载推荐这种方式。
- **漫剧（`china-drama*`）**：入口 `china-drama` 负责立项与路由，项目内按阶段维护 `剧本.md`、`视觉设定.md`、`分镜.md`、`图片提示词.md`、`视频提示词.md`（剪辑时加 `剪辑单.md`）。
- **`browser-cdp`**：`china-novel-long-scan` / `china-novel-short-scan` 的 CDP 模式前置依赖，也是 `china-novel-setup` 的 14 个已知 skill 之一。

## 三、其他 Agent 宿主

- **Claude Code / OpenCode**：把 `skills/` 下对应目录复制到 `~/.claude/skills/` 或 `~/.config/opencode/skills/`。
- **Codex CLI / ZCode / Antigravity / OpenClaw**：参考 `skills/china-novel-setup/UPGRADING.md` 与 `skills/china-novel-setup/references/deploy-*.md`。调用前缀随宿主变化：`/china-novel-*`、`$china-novel-*`、`/skill china-novel-*` 等。
- **漫剧套件运行依赖**：带脚本的 7 个技能需 Python 3.9+；`china-drama-edit`（剪辑）与 `china-drama-breakdown`（对标视频测量/反推）另需 `ffmpeg` / `ffprobe`；可选 Remotion 复杂字幕另需 Node.js/npm/npx。

## 四、批量上传工具（china-publisher：番茄 + 起点）

位于 `tools/china-publisher/`，与 skill 分开存放，不需要装进 `~/.workbuddy/skills/`：

```bash
cd tools/china-publisher
bash start.sh          # 统一入口：启动时选择番茄 / 起点；Windows 双击 start.bat 弹窗选择
bash start.sh qidian   # 直达起点（也可 bash start.sh qidian login 透传 CLI）
bash start.sh fanqie   # 直达番茄
```

首次运行自动装 `playwright` 与 Chromium 内核（需 Python 3.10+ 带 tkinter）。完整用法见 [tools/china-publisher/USAGE.md](tools/china-publisher/USAGE.md)（番茄）与 [tools/china-publisher/QIDIAN-USAGE.md](tools/china-publisher/QIDIAN-USAGE.md)（起点）。登录会话 `.auth_*.json` / `.auth_qidian.json`、分发记录 `.qidian-distribute.json`、配置 `config.json` 与日志均不入库。

## 五、校验

```bash
bash scripts/check.sh            # 快速校验
bash scripts/check.sh --deep     # 追加全量 JS / Python / Shell 语法检查
```

检查 26 个 skill 目录、`SKILL.md` 的 `name` 字段、关键模板文件、旧 `story` 技能名残留、china-publisher 核心文件与脚本可执行权限。也可传目录校验安装结果：`bash scripts/check.sh ~/.workbuddy/skills`。

## 六、后续更新上游

本仓库是**当时在用版本的定制快照**，不会自动同步上游。更新方法：

| 套件 | 当前快照 | 更新方式 |
| --- | --- | --- |
| 小说（原 oh-story） | `china-novel/VERSION` = `0.14.0`；setup `1.3.19`；`agents_version: 51` | 上游 `https://github.com/zenstory-ai/oh-story` 看 Releases，取新版后按同样的 `china-novel*` 命名规则改名并同步引用 |
| 漫剧（原 drama-skills） | 上游 `0.14.3` | 上游 `https://github.com/zenstory-ai/drama-skills`，取新版后按 `china-drama*` 规则改名 |
| `browser-cdp`（oh-story 内置依赖） | 随小说套件快照 | 上游 `https://github.com/zenstory-ai/oh-story`，保持原名 |

> 改名速查：`story` → `china-novel`，`story-<x>` → `china-novel-<x>`，`short-drama` → `china-drama`，`short-drama-<x>` → `china-drama-<x>`。
