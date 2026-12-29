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
