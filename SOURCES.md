# 来源、署名与许可

本仓库是**个人定制备份**，其中 `skills/` 下的 skill 均来自开源项目，**非本人原创**。此处完整保留上游出处、原作者署名与许可文件，便于溯源和合规使用；本人只做了 `china-*` 命名空间改名与内部引用同步，以及配套文档和脚本。

## 1. oh-story（小说套件，13 个，已改名 `china-novel*`）

- 上游：`https://github.com/zenstory-ai/oh-story`
- 本机快照版本：`china-novel/VERSION` = `0.14.0`；`china-novel-setup` = `1.3.19`；`agents_version: 51`
- 改名映射：`story` → `china-novel`，`story-<x>` → `china-novel-<x>`
- 归属：各 `SKILL.md` 的 `metadata.openclaw.source` 仍指向上游地址
- 许可：以 `zenstory-ai/oh-story` 仓库声明为准；本仓库仅作个人备份，不主张著作权

## 2. drama-skills（漫剧套件，12 个，已改名 `china-drama*`）

- 上游：`https://github.com/zenstory-ai/drama-skills`，v`0.14.3`
- 许可：MIT，见 `skills/china-drama/LICENSE`（Copyright (c) 2026 drama-skills contributors）
- 改名映射：`short-drama` → `china-drama`，`short-drama-<x>` → `china-drama-<x>`
- 说明：从 `drama-skills-main.zip` 解压提取 `skills/` 下 12 个 skill；丢弃上游仓库的评测样例、示例输出、CI 与测试目录，保留各 skill 完整目录与 MIT 许可

## 3. chinese-novelist-skill（1 个，按用户要求保留原名）

- 上游：`https://github.com/PenglongHuang/chinese-novelist-skill`
- 本机快照版本：`2.4.0`
- 许可：MIT，见 `skills/chinese-novelist/LICENSE`（Copyright (c) 2026 PenglongHuang）
- 说明：归档时移除了 WorkBuddy 本机导入元数据 `_user_meta.json`，其余文件原样保留

## 4. fanqie-publisher（番茄批量上传工具，个人改名版，位于 `tools/china-publisher/`）

- 上游：`https://github.com/rockbenben/fanqie-publisher`
- 许可：MIT，见 `tools/china-publisher/LICENSE`（Copyright (c) 2026 rockbenben）
- 本人改动：`fanqie_upload.py` → `china_publisher.py`、`fanqie_gui.py` → `china_publisher_gui.py`、`run.sh/.bat` → `start.sh/.bat`、日志与环境变量同步改名、GUI 标题与项目链接改为本仓库；新增 `USAGE.md` 使用说明；剔除登录会话、配置、日志、错误截图、IDE 与示例备份等个人/运行文件

## 5. 本仓库新增内容

`README.md`、`INSTALL.md`、`MY-WORKFLOW.md`、`MY-DRAMA-WORKFLOW.md`、`SOURCES.md`、`CHANGELOG.md`、`scripts/install.sh`、`scripts/check.sh` 为本人整理编写的使用说明与辅助脚本，可自由使用。

## 6. 隐私检查

归档前已扫描全部文件，未发现 API Key、Token 或账号密码等敏感凭据；`china-novel-cover` 需要 `GPT_IMAGE_API_KEY` 仅作环境变量声明，实际密钥不入库。番茄上传工具的 `.auth_*.json` / `.auth_state.json`（含登录 Cookie）、`config.json`（含本地章节路径）、日志与错误截图均已排除并加入 `.gitignore`。
