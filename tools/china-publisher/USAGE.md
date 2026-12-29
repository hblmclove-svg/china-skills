# china-publisher 使用说明（我的番茄批量上传工具）

> 个人定制版 · 上游：`rockbenben/fanqie-publisher`（MIT，见 `LICENSE`）· 改名与整理日期：2026-12-29
>
> **起点批量上传已支持**：见 [QIDIAN-USAGE.md](QIDIAN-USAGE.md)；番茄与起点已合并为**同一个启动入口** `start.sh` / `start.bat`，启动时选择平台即可，番茄原功能不变。

把本地章节（`.md` / `.txt`）批量发到番茄小说「作家助手」网页版：自动识别章号、清洗 Markdown、按时间表逐章发布，并**每发一章回平台核对是否真的发出去**。

## 一、改名对照（我的版本）

| 原文件 / 名称 | 我的名称 |
| --- | --- |
| `fanqie_upload.py` | `china_publisher.py` |
| `fanqie_gui.py` | `china_publisher_gui.py` |
| `run.sh` / `run.bat` | `start.sh` / `start.bat` |
| `fanqie_error.log` | `china_publisher_error.log`（运行时生成，不入库） |
| `FANQIE_PYTHON` / `FANQIE_PW_MIRROR` | `CHINA_PUBLISHER_PYTHON` / `CHINA_PUBLISHER_PW_MIRROR` |
| GUI 标题「番茄作家 · 连载发布工作台」 | 「china-publisher · 连载发布工作台」 |

内部 `import`、工具模块加载、启动脚本、日志名与临时文件名已全部同步改名；`tools/clean_drafts/`、`tools/keep_ahead/`、`tools/remap/` 三个辅助工具保留原功能目录名。平台域名 `fanqienovel.com` 与会话文件名 `.auth_*.json` 保持不变。

## 二、环境准备（只需一次）

- Python **3.10+**，且带 `tkinter`（macOS 可用 `brew install python@3.12 python-tk@3.12`）
- 首次启动会自动安装 `playwright` 和 Chromium 内核；也可手动：

```bash
python3 -m pip install -r requirements.txt
python3 -m playwright install chromium
```

国内下载 Chromium 慢时可用镜像：`CHINA_PUBLISHER_PW_MIRROR=1 bash start.sh`；macOS 若自动挑错解释器，用 `CHINA_PUBLISHER_PYTHON=/path/to/python3 bash start.sh` 指定。

## 三、启动（统一入口，番茄 / 起点二选一）

```bash
# macOS / Linux
cd tools/china-publisher
bash start.sh                 # 弹菜单选 1 番茄 / 2 起点，回车默认番茄
bash start.sh fanqie          # 直接进番茄 GUI
bash start.sh qidian          # 直接进起点 GUI
bash start.sh qidian login    # 跳过菜单，直接执行起点 CLI（参数原样透传）
bash start.sh fanqie --help   # 跳过菜单，直接执行番茄 CLI

# Windows
双击 start.bat（弹窗选「是」番茄 /「否」起点，环境就绪时不弹命令行窗口）
命令行指定平台：start.bat qidian
运行异常想看控制台：start.bat debug 或 start.bat qidian debug

# 非交互环境 / 脚本里指定默认平台
CHINA_PUBLISHER_PLATFORM=qidian bash start.sh
```

`start-qidian.sh` / `start-qidian.bat` 保留为起点快捷入口（兼容旧用法），其中 `start-qidian.sh` 已简化为转发到 `start.sh qidian "$@"`。

## 四、日常四步（GUI）

1. 点「**登录 / 新建**」→ 填一个本地账号名（只用于区分账号，不是番茄笔名）→ 浏览器登录番茄 → **先点绿色「登录完成，保存会话」再关浏览器**。
2. 点「**刷新作品列表**」→ 选作品（多账号会在顶部下拉切换，各自记住上次作品）。
3. 选**章节文件夹**（`.md` / `.txt`，支持子文件夹；本级在前，再按文件夹名和文件名自然排序）。
4. 选模式 → 预览确认 → 点底部红底「**开始上传**」；中途用「停止」中断。

### 章节文件命名（决定读者看到的顺序）

```markdown
# 第 39 章 安定期

正文……
```

首行 `# 标题` 用于提取章号和标题；没有则从文件名提取。支持 `001_标题.md`、`第27章_标题.md`、`第十六章 标题.txt`、`chapter-039.md` 等。**上传顺序 = 番茄目录顺序**，所以本地文件名要按章号自然排序，别混进番外/设定文件（无章号文件也会被发布，可用章节号筛选排除）。

### 五种模式

| 模式 | 做什么 | 需要本地文件 |
| --- | --- | --- |
| 定时发布 | 按起始日期、每天章数、时间点自动排期 | 是 |
| 立即发布 | 上传后直接发布 | 是 |
| 存草稿 | 上传后存草稿，手动逐章发布 | 是 |
| 修改内容 | 按章号匹配已有章节替换正文，不动发布时间 | 是 |
| 修改排期 | 批量改「待发布」章节的日期/时间，不动正文 | 否 |

定时发布 / 立即发布 / 修改内容可勾「稿件使用了AI创作」，按实际情况如实勾选。

## 五、命令行速查（进阶）

```bash
python3 china_publisher.py login
python3 china_publisher.py books
python3 china_publisher.py upload ./chapters --book-id <ID> --schedule 2026-12-30 --per-day 2 --time 08:00,12:00,20:00
python3 china_publisher.py upload ./chapters --book-id <ID> --publish          # 立即发布
python3 china_publisher.py upload ./chapters --book-id <ID> --edit             # 改已有章节正文
python3 china_publisher.py upload ./chapters --book-id <ID> --chapters 79-114  # 补传失败章节号
python3 china_publisher.py upload ./chapters --book-id <ID> --auto-continue --days-ahead 7
python3 china_publisher.py reschedule --book-id <ID> --schedule 2026-12-30 --per-day 6
python3 china_publisher.py audit                                              # 缺口体检（只读）
python3 china_publisher.py remap                                              # 重排预览（只读）
python3 china_publisher.py remap --run                                        # 真的改写
python3 china_publisher.py clean-drafts --run                                 # 清空草稿箱（先预览）
```

`--book-id` 默认取 `.gui_state.json`，`--content-dir` 默认取 `config.json`。**挂定时任务时请显式传 `--book-id` 和 `--content-dir`**，否则 GUI 里切一次作品就会换目标。全部参数见 `python3 china_publisher.py -h`。

## 六、和我写小说流程怎么接

1. 用 `china-novel-long-write` 定稿章节正文，导出为 `第N章_标题.md` 放到同一个章节文件夹。
2. 上传前先 `audit` 或在 GUI 点「检查缺口」，确认位置与章号一致。
3. 新书用「定时发布 / 接着上次往后排」；改稿用「修改内容」；只挪时间用「修改排期」。
4. 每天排几章按账号字数额度倒推：`每天章数 × 30 × 章均字数`，留 1–2 成余量（撞月度上限只能等下月）。

## 七、必须记住的三条红线

1. **漏发一章补不回原位**：番茄目录顺序 = 创建追加顺序，不是标题里的「第N章」。所以新建类模式一旦确认不到就**中止整批**，按汇总给的章节号补传；千万别跳过继续发。
2. **先查后修**：点「检查缺口」出报告再决定用「修复排期…」（只改时间）还是「章节重排…」（改写内容）；已公开段错位超过手机 App 的 3 天移动窗口后，只能靠改写内容修。
3. **审核卡队列**：某章没过审核，后面所有章都会停在「审核中」且不会自己好；用「修改内容」把被卡那章改掉重提。

## 八、运行文件（均不入库）

| 文件 | 说明 |
| --- | --- |
| `config.json` | 首次运行自动生成，GUI 会写回设置（含 `chapters_dir` 本地路径） |
| `.auth_账号名.json` / `.auth_state.json` | 登录会话与 Cookie，**绝对不要提交到 Git** |
| `.gui_state.json` | 上次账号、作品与界面状态 |
| `china_publisher_error.log` / `error_*.png` / `tools/*/logs/` | 运行日志与失败截图 |

更多故障排查（审核卡队列、重复标题、闭环重排、字数上限）见原项目文档思路：先看结尾汇总 → 日志里的「页面提示: 」→ 错误截图 → 运行日志。
