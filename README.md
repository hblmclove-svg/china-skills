# china-skills · 我的创作 Skill 工具箱

> 个人定制版与备份手册 · 整理日期：2026-12-29 · 统一前缀 `china`

把本机实际在用的两套创作 skill 归档，并把 `story-*`、`short-drama-*` 全部改名为 **`china-*` 专属命名空间**（内部引用已同步重写），另补齐扫榜所需的 `browser-cdp` 依赖，配上「怎么装、怎么选、怎么按流程写」的说明，换设备或隔久了都能一键还原。

## 目录概览

| 路径 | 内容 | 数量 / 版本 |
| --- | --- | --- |
| `skills/china-novel*` | 小说工具箱（原 oh-story 套件）：路由、长/短篇写作、拆文、扫榜、审稿、去 AI 味、封面、发布资料、导入、环境部署 | 13 个，上游 `0.14.0` |
| `skills/china-drama*` | 漫剧/短剧工具箱（原 drama-skills 套件）：立项路由、原著分析、对标拆解、开发、剧本、视觉设定、分镜、图片/视频提示词、生产、剪辑、审查 | 12 个，上游 `0.14.3` |
| `skills/browser-cdp` | Chrome CDP 登录态复用（扫榜脚本与 setup 的 14 个已知 skill 之一，保持原名） | 1 个 |
| `tools/china-publisher` | 番茄 + 起点章节批量上传工具（个人改名版）：定时/立即/草稿/改内容/改排期、逐章核对、缺口体检；起点逐章自动化与 ccid 回写 | 上游 `fanqie-publisher`，详见 [USAGE.md](tools/china-publisher/USAGE.md) 与 [QIDIAN-USAGE.md](tools/china-publisher/QIDIAN-USAGE.md) |
| `MY-WORKFLOW.md` | 我自己的小说写作 SOP 与踩坑记录 | — |
| `MY-DRAMA-WORKFLOW.md` | 漫剧全流程速记（五份 Markdown + 连戏锁 + 确认后生产） | — |
| `INSTALL.md` | 一键恢复 / 安装 / 校验 / 更新上游 | — |
| `SOURCES.md` | 上游来源、原作者署名与许可 | — |
| `CHANGELOG.md` | 整理与改名记录 | — |
| `scripts/install.sh` | 一键还原 26 个 skill 到 WorkBuddy，装完自动校验 | — |
| `scripts/check.sh` | 校验 26 个 skill、`name` 字段、关键模板、启动脚本与权限；`--deep` 追加全量语法检查 | — |

## 30 秒恢复

```bash
bash scripts/install.sh          # 自动安装并校验
bash scripts/check.sh --deep     # 需要时做全量脚本语法检查
```

重启 WorkBuddy 后，直接说「用 `china-novel-long-write` 继续写」或「用 `china-drama` 开个漫剧项目」。

批量上传工具在 `tools/china-publisher/`，**统一入口 `bash tools/china-publisher/start.sh`**（原 `run.sh`），启动时选「番茄 / 起点」；也可直接 `bash start.sh qidian` 跳过菜单。番茄用法见 [USAGE.md](tools/china-publisher/USAGE.md)，起点用法见 [QIDIAN-USAGE.md](tools/china-publisher/QIDIAN-USAGE.md)。

## 命名对照（改名前后）

| 原名 | 我的名字 |
| --- | --- |
| `story` / `story-setup` / `story-long-write` … | `china-novel` / `china-novel-setup` / `china-novel-long-write` … |
| `short-drama` / `short-drama-write` / `short-drama-storyboard` … | `china-drama` / `china-drama-write` / `china-drama-storyboard` … |

> 改名范围包括目录名、`SKILL.md` 的 `name` 字段、ZCode 命令文件名、文档与脚本里的调用名（`/story-*` → `/china-novel-*`、`$short-drama-*` → `$china-drama-*` 等）；上游出处链接、项目状态目录 `.story-deployed`、内部脚本/代理文件名与英文语义词保持原样，避免破坏兼容。`browser-cdp` 为上游通用依赖，保持原名。

## 小说套件速查（13 个）

| 我的技能名 | 一句话用途 |
| --- | --- |
| `china-novel` | 小说工具箱总入口，按需求自动路由，可开 Dashboard |
| `china-novel-setup` | 部署/检查项目写作环境（hooks / agents / AGENTS.md） |
| `china-novel-long-write` | 长篇立项、设定、大纲、细纲、逐章正文与追踪 |
| `china-novel-short-write` | 商业短篇从选题到清算一站完成 |
| `china-novel-review` | 总编审稿（只诊不改），查卖点、毒点、OOC、跨章一致性 |
| `china-novel-deslop` | 去 AI 味与文字精修（默认改稿，保护已定剧情） |
| `china-novel-long-analyze` | 长篇拆文：黄金三章体检、逐章事实、节奏与语感切片 |
| `china-novel-short-analyze` | 短篇拆文：故事核、五段节奏、付费卡点与竖屏网感 |
| `china-novel-long-scan` | 长篇榜单扫描（起点、番茄、晋江、七猫） |
| `china-novel-short-scan` | 短篇榜单扫描（番茄短故事、盐言等） |
| `china-novel-import` | 逆向导入已有小说成可续写工程 |
| `china-novel-cover` | 封面提示词与封面图生成 |
| `china-novel-publish` | 按平台整理建书资料（书名/笔名/分类/标签/简介） |

## 漫剧套件速查（12 个）

| 我的技能名 | 一句话用途 |
| --- | --- |
| `china-drama` | 漫剧项目创建、全局配置、制作形态选型、Lookdev 统筹、阶段路由、Dashboard |
| `china-drama-novel-analyze` | 拆解长篇原著，评估改编价值、情节/爽点与分集候选 |
| `china-drama-breakdown` | 拆解对标成片，量集长/镜长/对白密度/留钩节奏，或反推剧本 |
| `china-drama-develop` | 改编方案、立项简报、导演阐述、核心冲突与分集大纲 |
| `china-drama-write` | 编写/修订/格式化可拍摄的单集 Markdown 剧本 |
| `china-drama-assets` | 人物、造型、场景、道具、声线设定与跨场连戏锁 →《视觉设定.md》 |
| `china-drama-storyboard` | 剧本+视觉设定拆成分镜与首尾帧提示词 |
| `china-drama-image-prompts` | 设定图、定调测试图、首尾帧静图的静态图片提示词 |
| `china-drama-video-prompts` | 分镜动作、运镜、表演与配乐的视频提示词 |
| `china-drama-produce` | 用户明确确认后批量调用接口生成图/视频/配音/配乐 |
| `china-drama-edit` | 剪辑单、字幕、响度与成片渲染导出 |
| `china-drama-review` | 独立审查跨场/跨镜连戏与出片问题归因（只出单不改稿） |

## 来源与许可

本仓库是**个人定制备份**，skill 本体来自开源项目，非本人原创，已保留上游出处与许可文件。详见 [SOURCES.md](SOURCES.md)。

- oh-story（小说）：`https://github.com/zenstory-ai/oh-story`
- drama-skills（漫剧）：`https://github.com/zenstory-ai/drama-skills`（MIT）
