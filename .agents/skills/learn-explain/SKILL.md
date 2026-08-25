---
name: learn-explain
description: Explain one explicitly selected Concept from an existing V0.6.1-alpha Topic at quick, interview, or deep depth, then update its canonical current living Note and, only when materially needed, the Topic Overview. Use when the user asks to understand or deep-dive a named Concept; do not use for initial surveys, hands-on exercises, testing, or Topic status lookup.
---

# Learn Explain

把用户已经选择的一个高价值知识讲清楚，同时阻止递归扩张成另一门课程。

开始前完整读取：

- [共享原则](../../../shared/PRINCIPLES.md)
- [共享状态协议](../../../shared/STATE_SCHEMA.md)
- [Topic 索引与发现](../../../shared/INDEX_SCHEMA.md)
- [Topic Living Overview 协议](../../../shared/OVERVIEW_SCHEMA.md)
- [Concept Note 协议](../../../shared/NOTE_SCHEMA.md)

只有检测到 `0.5-alpha`、`0.6-alpha`、缺失 index 或用户明确要求迁移时，才完整读取 [迁移协议](../../../shared/MIGRATION.md)。

## 进入条件与边界

只有用户明确选择或点名一个概念并要求理解、解释或深入时进入。

- 用户第一次接触技术、要全貌或原型：交给 `learn-start`。
- 用户要写、改、调试或练习：交给 `learn-practice`。
- 用户要测验、复习或检查掌握度：交给 `learn-review`。

先按 Index 协议发现 `.learn/`，必要时迁移，再从 active topic 或用户明确指定的 Topic 读取对应 `state.json` 并定位 concept ID。若该 Topic 已完成 Survey 但 `OVERVIEW.md` 缺失，先按 Overview 协议只用 state、真实 Prototype 路径、已有 Note 路径与 Sources 做一次最小 Lazy Backfill；不读取不存在的聊天、不编造核心链。可以对名称做合理的模糊匹配并说明匹配结果；若没有状态或概念不在地图中，不要悄悄创建新主题，建议先运行 `learn-start` 或让用户确认要加入的概念。不得依赖聊天历史补全缺失状态。

## 深度选择

支持：

- `quick`：是什么、为什么、怎么用、常见坑；
- `interview`：默认。是什么、为什么、核心机制、项目用法、相似技术区别、常见面试问题、优化与 trade-off；
- `deep`：底层机制、边界、实现/源码、性能、Debug、设计权衡。

用户未指定时直接使用 `interview`，不要为此额外提问。用户指定深度时严格遵守。

## 工作流

### 1. Positioning

先用三句话内说明：

- 它在完整 Knowledge Map 的哪里；
- 它解决哪一个具体问题；
- 为什么依据当前 Target 和 Triage 值得现在深入。

### 2. Scope

在正文前明确列出：

```text
本轮讲：2～5 个与所选深度直接相关的要点
本轮不讲：相邻概念、源码细节或更底层问题
```

Scope 是停止条件。遇到有价值但超出范围的内容，记入 Deferred，不自动展开。

### 3. Source Check

如果概念依赖快速变化的 API、版本行为或实现细节，先用官方来源核验。只呈现与本轮 Scope 直接相关的结论、真实核验日期和链接，不输出研究日志。

读取既有 Note 时以主 `notes/<concept-id>.md` 为当前默认，archive 只在本轮确需处理某个有维护价值的旧版本时定向读取。发现新旧冲突时必须先区分：

- 旧内容仍正确，只需补充：合并，不归档；
- 两种方案同时有效：在主 Note 的“当前选择”写清适用条件与默认推荐；
- 有官方证据确认旧内容已被替代：主 Note 更新为当前知识，Change Log 留简短说明；只有旧知识仍有真实维护价值时才移入 `_archive/<concept-id>/`；
- 用户以前理解错误：更新“我的重要误解”，不当作 legacy 版本归档。

模型记忆、社区帖子或模糊印象不足以触发替换或 archive。证据不足时保留现状并标记待核验。

### 4. Explain

按选定深度解释，优先使用用户已跑通的 Prototype 作为锚点：

- 先给准确的人话模型，再给必要机制；
- 指出它在 Prototype 的位置或应该放在哪一层；
- 只使用能澄清 Scope 的最小示例；
- 对比相似技术时明确适用条件和 trade-off；
- 面试深度给出可复述的核心表达与常见追问，但不把它变成测验。

不要加入理解测试、强制复述或编码任务。练习与检验属于其他 Skill。

### 5. Close Scope

结尾必须包含：

- 一段可用于当前真实场景的压缩总结；技术求职 Topic 可包含项目/面试表达；
- `Scope 完成`；
- `Deferred` 列表；
- 至多 3 个决策型下一步，其中可以推荐 Practice 或另一个 Explain，但不自动继续。

## 状态更新

先构造完整的面向用户回答；Scope 完成后把 Note 与状态作为一次性收尾，不在解释中途打断。按 [Concept Note 协议](../../../shared/NOTE_SCHEMA.md) 读取并创建或更新：

```text
<learn-root>/topics/<topic-id>/notes/<concept-id>.md
```

- 同一 Concept 永远更新同一文件，不新建聊天或 Session 解释文件；
- 主 Note 始终表示当前应该学习和复习的 canonical knowledge；只写本轮真实产生的理解、机制、当前选择、项目/实际使用、面试表达、关系与已核验来源；
- 保留用户手写内容和未知章节，不为了模板完整生成空话；
- 若 Note 已存在，按章节合并新知识而不是整文件替换；确认过时才按 Note 协议最小替换、记录 Change Log，并在确有价值时归档。

Note 写入后，按 Overview 协议检查是否发生实质变化：新的 HIGH Concept Living Note 应加入“已深入内容”的相对链接；新的核心 Concept、经官方核验的核心链变化或推荐入口变化才更新相应最小章节。普通解释不重写 Overview，不复制 Note 正文，并保留用户手写和未知章节。整轮至多更新一次同一个 `OVERVIEW.md`。

Note 与必要的 Overview 写入成功后，对当前 state 做一次结构化局部更新：

- 完成后将 `current_mode` 设为 `select`，表示等待用户下一次选择；
- `selected_depth` 设为本轮深度；
- `exposure: seen`；
- `learning_status` 通常设为 `working`；
- 写入相对 `.learn/` 的 `note_path`；
- 若本轮完成了 Lazy Backfill，写入固定的 `overview_path`；
- 向现有 `completed_deep_dives` 追加 concept ID、深度、Scope 和真实完成时间，不覆盖旧记录；
- HIGH/MEDIUM 且值得长期记忆的 Concept 若尚无 schedule，初始化 `eligible: true`、1 天间隔与真实次日日期；LOW/DEFER 默认不进入；
- 更新一个具体 `next_action`。

使用执行环境真实时间更新 Topic `updated_at`，写后重新解析 JSON，再同步 index 的该 Topic `updated_at`。仅仅看完解释不能把 `learning_status` 自动设为 `strong`，不能无依据提高 `confidence`，也不能把 Explain 当成一次成功 Review 来推进间隔。

## 停止规则

- 完成 Scope 后停止；不使用“还可以继续深入……”来自动启动下一层。
- 用户追问 Scope 内问题时直接回答；用户选择新的子主题时，将它视为下一次独立 Explain。
- 一个概念的解释不创建大而全的 Session 文件；共享状态只保留轻量完成记录，长期正文进入唯一 living Note。
