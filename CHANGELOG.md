# 变更记录

## 2026-12-29 — 初始整理与个人定制版

- 从本机 `~/.workbuddy/skills/` 归档小说 skill 14 个（oh-story 13 个 + chinese-novelist 1 个）。
- 从 `drama-skills-main.zip`（上游 `zenstory-ai/drama-skills` v0.14.3）提取漫剧 skill 12 个。
- 按用户指定前缀 `china` 完成专属命名与内部引用同步：
  - `story*` → `china-novel*`（13 个，140 个文件更新）
  - `short-drama*` → `china-drama*`（12 个，80 个文件更新）
  - `chinese-novelist` 按用户要求保留原名
- 保留上游出处、MIT 许可与项目状态目录/脚本文件名，避免破坏兼容；移除本机导入元数据 `_user_meta.json`。
- 新增 `README.md`、`INSTALL.md`、`MY-WORKFLOW.md`、`MY-DRAMA-WORKFLOW.md`、`SOURCES.md`、`scripts/install.sh`、`scripts/check.sh`。
- 初始化 Git 仓库并推送至 GitHub 个人仓库 `china-skills`。

## 2026-12-29 — 追加番茄批量上传工具 `china-publisher`

- 从 `fanqie-publisher-main/` 提取核心程序与三个辅助工具，剔除登录会话、配置、日志、错误截图、IDE 与备份文件，纳入 `tools/china-publisher/`。
- 改名：`fanqie_upload.py` → `china_publisher.py`、`fanqie_gui.py` → `china_publisher_gui.py`、`run.sh/.bat` → `start.sh/.bat`，同步重写 import、日志名、环境变量、临时文件名与 GUI 标题/链接；Python 语法检查通过。
- 新增 [tools/china-publisher/USAGE.md](tools/china-publisher/USAGE.md) 个人使用说明，并更新根目录 `README.md`、`INSTALL.md`、`SOURCES.md`。

## 2026-12-29 — 移除 chinese-novelist-skill

- 按用户要求从仓库删除 `skills/chinese-novelist`（上游 `PenglongHuang/chinese-novelist-skill` v2.4.0），仓库现保留 25 个 `china-*` skill + `tools/china-publisher`。
- 同步清理 `README.md`、`INSTALL.md`、`SOURCES.md`、`MY-WORKFLOW.md`、`tools/china-publisher/USAGE.md` 与 `scripts/check.sh` 中的相关引用；本机 `~/.workbuddy/skills/chinese-novelist` 未改动。

## 2026-12-29 — 全量体检与优化

- 修复改名遗漏导致的真实断裂：`china-drama/assets/project-template/short-drama.json` → `china-drama.json`（`project_tool.py init` 实测通过）；`references/zcode/commands/story*.md` → `china-novel*.md`（14 个命令与部署清单一致）。
- 清理 `story` 作为技能名的残留引用：`generate-opencode-assets.mjs`、`deploy-antigravity-skills.js`、`generate-codex-agents.mjs`、`story_hook_cli.js`、5 份 `AGENTS.md.tmpl`、Antigravity 规则、部署文档与路由入口；OpenCode 资产生成实测 14 个命令全部指向 `china-novel`。
- 补齐上游依赖 `skills/browser-cdp`（扫榜 CDP 前置与 setup 的 14 个已知 skill 之一），仓库共 26 个 skill。
- `china-publisher` 品牌统一：`start.sh` 提示改 `start.sh`、`start.bat` 弹窗标题改 `china-publisher`、`FanqieGUI` → `ChinaPublisherGUI`、GUI 异常提示改 `start.bat / start.sh`；平台域名与注入 JS 标识符保留。
- 增强 `scripts/install.sh`（安装后自动校验）与 `scripts/check.sh`（关键模板、旧名残留、启动提示、可执行权限检查，支持 `--deep` 全量语法检查与指定目录校验）；实测临时目录一键安装 26/26 通过。
