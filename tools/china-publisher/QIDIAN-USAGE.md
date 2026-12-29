# 起点批量上传使用说明（china-publisher 起点版）

> 基于 `china-publisher`（个人改名版）扩展，复用其章节解析、筛选与会话安全机制；起点页面适配独立在 `platforms/qidian.py`，番茄流程完全不受影响。

## 一、先弄清起点和番茄的区别

| 项 | 番茄（原工具） | 起点（本扩展） |
| --- | --- | --- |
| 作者后台 | `fanqienovel.com` | 阅文作家专区 `write.qq.com`（`za.qidian.com` 已不可用） |
| 批量能力 | 网页端逐章 + 定时队列 | 无公开批量导入 API；网页端「批量上传」可能是会员权益，本工具走**逐章自动化**，每章保存后回读 `#ccid=` |
| 章节编号 | 全书连续章号 | **卷内相对章号**，标题规范 `第{章号}章 {标题}`（阿拉伯数字、一个空格） |
| 会话文件 | `.auth_state.json` | `.auth_qidian.json`（独立，0600 权限） |
| 分发记录 | 无 | `.qidian-distribute.json`（`书籍ID|卷名|章号|章名 → ccid`，支持断点续跑与修改模式） |
| 定时发布 | 支持 | **不支持**，请用起点后台自带的定时发布 |

起点官方规则（务必遵守）：单章正文 1–20000 字（建议 2000–6000 字）；新书正文分卷首章需满 1000 字且必须放在正文分卷；「作家的话」上限 500 字；章节顺序无法直接调整，所以**发前必须核对章号与文件顺序**。

## 二、准备与登录（只需一次）

```bash
cd tools/china-publisher
bash start.sh qidian login       # 统一入口；等价 bash start-qidian.sh login / python3 qidian_publisher.py login
```

会打开可见浏览器到 `https://write.qq.com/portal/dashboard/books`：

1. 手动登录（遇到滑块 / 手机验证 / 实名提示必须人工完成，工具不会绕过）。
2. 登录成功后回到终端按 **Enter**，会话保存到 `.auth_qidian.json`。
3. 若用 GUI：`bash start.sh`（菜单选「2 起点」）或 `bash start.sh qidian` → 点「1 登录起点」→ 在浏览器登录 → 点「登录完成并保存」。

**账号密码不写入任何文件**；会话文件与分发记录均不入库（已加入 `.gitignore`）。

## 三、四步安全上传

```bash
# 1) 查看作品与书籍 ID（以页面实际显示为准，也可在作品管理手工核对）
python3 qidian_publisher.py books

# 2) 本地预检：标题规范、字数、首章 1000 字、撞号（不联网）
python3 qidian_publisher.py check ./chapters

# 3) 灰度试传：先只传 1 章，确认草稿与 ccid 回写正确
python3 qidian_publisher.py upload ./chapters --book-id 123456 \
    --title "我的书名" --volume "正文卷" --max 1

# 4) 确认无误后批量传（默认存为草稿）
python3 qidian_publisher.py upload ./chapters --book-id 123456 \
    --title "我的书名" --volume "正文卷" --delay 2
```

常用参数：

| 参数 | 作用 |
| --- | --- |
| `--publish` | 直接发布（默认存为草稿） |
| `--chapters 1-10` / `≥30` | 按章节号筛选，与番茄工具同一套语法 |
| `--modified-after` / `--modified-before` | 按文件修改时间筛选 |
| `--author-note "xxx"` 或 `@note.txt` | 每章「作家的话」（≤500 字） |
| `--max N` | 本次最多处理 N 章，灰度试传很实用 |
| `--delay N` | 章节间等待秒数（默认 2，建议别设太快） |
| `--dry-run` | 只列出将传章节，不联网 |
| `--headless` | 无头模式（冷启动登录不建议开） |

GUI 方式：`bash start.sh` 选「2 起点」或 `bash start.sh qidian`（Windows 双击 `start.bat` 选「否」，或直接 `start.bat qidian`；旧快捷入口 `start-qidian.bat` 仍可用），填目录、书籍 ID、书名、卷名后点「3 本地预检」→「4 开始上传」，右侧日志实时显示每章状态；「停止」会在当前章结束后退出。

## 四、断点续跑与修改模式

每章保存成功后，工具会反查 `#ccid=` 并写入 `.qidian-distribute.json`：

- 再次运行同一批文件时，已有 ccid 的章节自动进入**修改模式**（`#ccid={章节Id}`），不会重复新建。
- 保存成功但没反查到 ccid 时标为「部分成功」，不会静默算成功；人工核对后可在记录文件补录 ccid。
- 查看已记录章节：`python3 qidian_publisher.py status`。

## 五、页面改版怎么办

选择器集中在 `platforms/qidian.py` 的 `DEFAULT_SELECTORS`，可在 `config.json` 里覆盖，例如：

```json
{
  "qidian": {
    "selectors": {
      "title": ["input[placeholder*=\"章节号\"]"],
      "body": ["[contenteditable=\"true\"]"]
    }
  }
}
```

遇到「未找到标题框或正文编辑器」这类致命提示，说明起点页面改版，更新定位器后重跑即可；已经保存的章节不会丢，凭分发记录续跑。

## 六、三条红线

1. **先 `--max 1` 试传**：起点编辑器与番茄完全不同，首次务必只传 1 章，去草稿箱核对标题、正文、分卷、作家的话。
2. **安全验证一律人工**：滑块 / 短信 / 实名验证出现时工具会立即停止，不尝试绕过；完成验证后重新 `login`。
3. **书名校验必填**：`--title` 强烈建议填，避免把章节传到错误的作品下；分卷名如与页面不一致会给出警告，请核对下拉框。

## 七、已知边界

- 起点页面选择器取自阅文官方帮助中心与公开分发实现经验，**尚未在真实账号上实测**；首次使用请用 `--dry-run` + `--max 1` 验证。
- 定时发布、批量删除/改排期、章节顺序调整均未实现（起点官方也不提供顺序调整 API）。
- 「作家的话」浮层若改版，会报「未找到作家的话入口」；不需要可不传 `--author-note`。
