# 漫剧创作流程速记（我的 `china-drama*` 套件）

> 基于上游 drama-skills 0.14.3 的官方工作流，按我的 `china-*` 命名整理。完整细节见各 skill 的 `SKILL.md`。

## 核心思路

**五份 Markdown 记录创作决定**，按需逐步创建，不预先堆空文件：

```
点子 / 原著 / 现成剧本
   │  （可选）china-drama-novel-analyze 拆原著
   │  （可选）china-drama-breakdown 拆对标成片测节奏
   ▼
china-drama-develop  → 改编方案 / 分集大纲
   ▼
china-drama-write    → 剧本.md
   ▼
china-drama-assets   → 视觉设定.md（人物/场景/道具/声线 + 连戏锁）
   ├───────────────────┐
   ▼                   ▼
china-drama-image-prompts      china-drama-storyboard
→ 图片提示词.md                → 分镜.md
                                  ▼
                             china-drama-video-prompts
                             → 视频提示词.md（静态漫剧可跳过）
   └──────────┬────────────────┘
              ▼
   预览 → 明确确认 → china-drama-produce（才花钱生成）
              ▼
   china-drama-edit → 剪辑单.md → 渲染导出成片
              ▼
   china-drama-review（独立审查 / 连戏核查 / 归因）
```

五份核心文档默认在 `剧集/<EP>/` 下：`剧本.md`、`视觉设定.md`、`分镜.md`、`图片提示词.md`、`视频提示词.md`，剪辑时加 `剪辑单.md`。

## 三条要记住的规矩

1. **连戏锁与锁定词**：跨镜不变的穿着造型写成可原样贴入提示词的固定短语，每镜首帧写明出场设定，检查脚本自动核对跨文档引用。
2. **先预览、确认后再花钱**：图片/视频/配音/配乐任务先出整批预览清单（数量、内容、参考图、参数），明确确认后才用 `china-drama-produce` 批量调用；密钥留在项目外。
3. **审查只出单、不改稿**：`china-drama-review` 负责跨场/跨镜连戏（轴线、站位、视线、持物、状态、接缝）与出片问题归因，返修交回对应环节。

## 常用口令

```
/china-drama                 # 立项、改配置、看进度、开创作台、导出打包
/china-drama-novel-analyze   # 拆小说原著、评估改编价值
/china-drama-breakdown       # 拆对标视频、量节奏、反推剧本
/china-drama-develop         # 改编方案、导演阐述、分集大纲
/china-drama-write           # 写/改单集剧本
/china-drama-assets          # 视觉设定与连戏锁
/china-drama-storyboard      # 拆分镜、写首尾帧提示词
/china-drama-image-prompts   # 静态图片提示词
/china-drama-video-prompts   # 视频动作与配乐提示词
/china-drama-produce         # 确认后生成图/视频/配音/配乐
/china-drama-edit            # 剪辑成片、字幕、响度
/china-drama-review          # 独立审查
```
