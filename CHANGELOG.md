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

## 2026-12-29 — china-publisher 支持起点批量上传

- 新增起点适配层 `tools/china-publisher/platforms/qidian.py`：面向阅文作家专区 `write.qq.com`，复用主程序的章节解析、筛选、字数/时间筛选与 0600 权限会话保存；独立 `.auth_qidian.json` 会话与 `.qidian-distribute.json` 分发记录。
- 支持 `login`（人工过滑块）、`books`、`check`（本地预检）、`upload`（存草稿/立即发布、章节/时间筛选、作家的话、灰度 `--max`、断点续跑与修改模式）、`status`；新增轻量 GUI `qidian_gui.py` 与 `start-qidian.sh/.bat`。
- 标题按起点规范 `第{章号}章 {标题}` 自动组装（兼容三级编号与中文数字），单章 1–20000 字、首章 ≥1000 字、作家的话 ≤500 字预检；保存后反查 `#ccid=` 并回写分发记录，拿不到 ID 标「部分成功」，安全验证/书名不符按致命错误停止。
- 新增 `QIDIAN-USAGE.md`，更新 `USAGE.md`、根 `README.md`、`INSTALL.md`、`SOURCES.md`、`CHANGELOG.md` 与校验脚本；模拟编辑页端到端测试（新建/修改/ccid 回写）、标题规范化单测与离线 CLI 全通过。番茄原流程未改动。

## 2026-12-29 — 番茄/起点合并为单一启动入口

- `start.sh`（原 `run.sh` 改名而来）改为统一入口：无参数时交互选择「1 番茄 / 2 起点」，也支持 `bash start.sh fanqie|qidian` 直达，或 `bash start.sh qidian login` 透传 CLI；非交互环境支持 `CHINA_PUBLISHER_PLATFORM` 指定默认平台。
- `start.bat` 同步支持双击弹窗选择平台（是=番茄 / 否=起点 / 取消=退出）及 `start.bat qidian`、`start.bat qidian debug` 参数；`start-qidian.sh` 简化为转发 `start.sh qidian "$@"`，保留旧快捷方式兼容。
- 同步更新 `USAGE.md`、`QIDIAN-USAGE.md`、根 `README.md`、`INSTALL.md` 与 `scripts/check.sh`。
