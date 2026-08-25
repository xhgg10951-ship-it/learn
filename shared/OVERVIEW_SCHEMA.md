# V0.6.1-alpha Topic Living Overview 协议

## 角色与位置

每个 Topic 长期维护一份人类可读总览：

```text
<learn-root>/topics/<topic-id>/OVERVIEW.md
```

它回答“几个月后重新打开这个 Topic，它是什么、解决什么问题、核心链是什么、我已深入到哪里”。它不是聊天记录、Session 日志、Concept Note 拼接、Review 历史或 `state.json` 的 Markdown 副本。

数据职责保持分离：

```text
index.json                         → Topic 索引
topics/<topic-id>/state.json       → 进度、调度、next action 与路径
topics/<topic-id>/OVERVIEW.md      → 人类可读 Topic 当前总览
topics/<topic-id>/notes/*.md       → 人类可读 Concept 当前深入知识
practice/、reviews/                → 原始或可复现证据
```

OVERVIEW 不得维护权威的 `learning_status`、`confidence`、`current_mode`、`next_action`、`next_review_on` 或 due 数量。可以写“已深入 State”并链接 Note，但是否掌握仍以 `state.json` 为准。

## 紧凑结构

只创建有真实内容的章节，不为填模板编造内容：

```markdown
# <Topic Name>

## 一句话理解

## 为什么需要 / 解决什么问题

## 核心链路

## 当前最小 Prototype / Authentic Example

## 核心知识地图

## 高价值知识

## 已深入内容

## 重要变化 / 当前版本说明

## Change Log

## Sources
```

- **核心链路**：使用紧凑数据流、关系图或适合该 Topic 的结构；非技术 Topic 不强迫使用代码流程。
- **当前最小 Prototype / Authentic Example**：只写它是什么、相对 `.learn/` 的路径和它验证了什么；不复制完整代码或证据正文。
- **核心知识地图**：只保留主要领域与核心 Concept，每项一句人话说明；不是完整课程目录。
- **高价值知识**：只列当前最值得掌握的少量 Concept 及原因，不复制 Triage 的机器字段。
- **已深入内容**：只列实际存在的 Living Note，并从 `OVERVIEW.md` 使用相对链接，例如 `[State](notes/state.md)`；不复制 Note 正文。
- **重要变化 / 当前版本说明**：仅在版本、核心架构、推荐入口或适用条件确有重要变化时出现。
- **Change Log**：只记录会解释当前总览为何变化的简短迁移事实，不保存完整旧课程。
- **Sources**：只列真正支撑当前总览的权威来源。快速变化内容在实际核验时记录真实日期，例如 `verified 2026-08-25`；不得用文件更新时间冒充来源核验时间。

## 新 Topic 的创建时机

有效 Survey 至少完成 Conceptual Preload、Prototype / Authentic Example、Knowledge Map 与 Value Triage；Prototype 可以是 `passed`、有明确外部阻塞的 `blocked`，或合理的 `not_applicable`。

`learn-start` 必须先一次性交付完整的面向用户 START 主流程，再在阶段收尾中：

1. 根据本轮已经交付且有证据的内容创建或最小更新 `OVERVIEW.md`；
2. 写入成功后，在同一次 Topic state 更新中把 `overview_path` 设为 `topics/<topic-id>/OVERVIEW.md`；
3. 最后同步 index。

不得执行“讲一点 → 写 Overview → 再讲一点 → 再写 Overview”。START 每轮最多写一次 Overview；生成 Overview 不增加教学轮次，也不为地图批量创建 Concept Notes。

## V0.6 历史 Topic 的 Lazy Backfill

0.6 → 0.6.1 迁移只把 `overview_path` 初始化为 `null`，不批量生成文档。已完成 Survey、但 Overview 不存在的 Topic，在下一次由 `learn-hub` 恢复、`learn-start` 恢复、`learn-explain` 进入，或用户明确要求总览时，才创建一次最小 Overview。

Backfill 只能使用当前仍存在的证据：

- `state.json` 中的 Target、Survey、Concept 人话说明、Triage 与 Sources；
- 已存在 Prototype / Authentic Example 的路径及可验证说明；
- 实际存在的 Concept Note 路径；
- 其他实际存在且明确相关的来源或证据。

不得根据已经不存在的聊天记录补写当时学过什么，也不得仅凭 Topic 名称扩写百科内容。没有证据的章节省略；必要时可以简短标明“现有持久证据未记录该部分”，但不能把猜测写成知识。

旧 `source_verification.checked_at` 不自动等于“今天仍然正确”。对快速变化且会影响当前核心链的事实，Backfill 只有在现有官方来源仍能直接支持时才写为当前结论；需要时做一次最小官方核验，否则省略或明确记录最后可验证的适用范围。不得借 Backfill 批量刷新 Notes，也不得在无新证据时宣称原知识已过时。

Hub 的 Backfill 是一次基础设施维护：只读取上述最小证据，不教学、不改变 Concept 学习判断，也不预读全部 Note 正文。写入成功后只设置 `overview_path` 和必要时间，再同步 index。

## Living Update

以下实质变化可以触发阶段结束时的一次最小更新：

- 出现新的高价值核心 Concept；
- 新的 Living Note 已实际创建，需要加入“已深入内容”；
- 当前核心链或官方推荐入口经权威来源证实发生变化；
- Prototype / Authentic Example 被有效升级，并改变了它验证的核心内容。

普通 Practice、小措辞变化、一次 Review 结果或单纯进度变化不触发 Overview 全文重写。更新时必须：

1. 先读取现有文件并按章节合并；
2. 保留仍正确的内容；
3. 原样保留用户手写段落、未知章节和不属于本轮的内容；
4. 只修改有新证据的最小章节；
5. 始终更新同一个 `OVERVIEW.md`，不得创建 `OVERVIEW-2.md` 或 Session 版本；
6. 不把 Concept Note 正文同步进总览。

## Current Knowledge First

OVERVIEW 与主 Concept Note 一样，默认代表现在应该理解和复习的当前知识。核心架构、推荐入口或 Prototype 发生经核验的重要变化时，直接把相应主章节更新为当前正确内容。

旧内容只保留为简短 `Change Log`；若旧版本仍有真实维护价值，把详细历史放入相关 Concept 的 `notes/_archive/<concept-id>/`，并在 Change Log 使用相对链接。不得让 Overview 同时并列多个时代的默认核心架构。

判定过时、同时有效方案、归档条件和来源核验规则统一遵循 [Concept Note 协议](NOTE_SCHEMA.md)。

## 状态字段

Topic state 只保存：

```json
"overview_path": "topics/langgraph/OVERVIEW.md"
```

文件尚未创建时为 `null`。非空时必须是 `.learn/` 内安全相对路径、固定指向该 Topic 的 `OVERVIEW.md`，并且文件真实存在。

V0.6.1 不增加 `freshness_score` 或自动衰减状态。没有新一次官方来源核验时，任何 `current / stale` 标签都可能成为新的错误事实源；真实核验日期只在对应文档的 Sources / Change Log 中记录，并采用 Lazy Refresh。
