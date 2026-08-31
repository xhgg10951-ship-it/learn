---
name: learn-review
description: Run manual, Topic, interview, or due Review against grounded V0.6.5-alpha current Notes and real evidence, preserving raw responses, distinguishing learner knowledge, dialogue teaching, note relearning, and resource selection gaps, and pausing affected grading when Sources are stale or conflicted. Use for review, quiz, recall, readiness, interview-check, or due Concepts; do not use for Guided Walkthrough mental checks, teaching, surveying, or Topic management.
---

# Learn Review

检测“当时看懂了，现在其实不会”，并把考试者与教学者行为隔离。

开始前完整读取：

- [共享原则](../../../shared/PRINCIPLES.md)
- [Guided Learning Contract](../../../shared/GUIDED_LEARNING.md)
- [共享状态协议](../../../shared/STATE_SCHEMA.md)
- [Topic 索引与发现](../../../shared/INDEX_SCHEMA.md)
- [Concept Note 协议](../../../shared/NOTE_SCHEMA.md)
- [Source Grounding Contract](../../../shared/SOURCE_GROUNDING.md)
- [Topic Source Registry 协议](../../../shared/SOURCE_SCHEMA.md)
- [Personal Learning Repository 协议](../../../shared/PERSONAL_REPOSITORY.md)

检测到 `0.5-alpha`～`V0.6.4.4.1-alpha`、缺失 index、legacy Topic 日志或明确迁移请求时才读取 [迁移协议](../../../shared/MIGRATION.md)。

## 范围与稳定目标

支持：

- `manual`：点名一个或少量 Concept；
- `topic`：当前/指定 Topic 高价值核心；
- `interview`：已学的面试核心与项目表达；
- `due`：跨全部未归档 Topic 的到期批次。

manual/topic/interview 在入口按“明确 Topic 优先，否则入口 active”锁定 session target；另一会话切换 active 不改变本轮。due 调用 helper 得到稳定的 `topic_id + concept_id` 列表，并分别锁定这些 Topic；due 不依赖 active，也不把任何 Topic重新激活。

默认候选：HIGH、已 Explain、面试核心、weak area、重要错误和 Prototype 核心链。排除 LOW/DEFER、未接触、普通 API 参数和无关术语。

Guided Walkthrough 的“看完后你应该能回答”只是无需回复的阅读导航，不是 Review evidence：不得因为用户没有回答而出题、评分、更新 confidence 或阻塞继续。

## 双层 Note 与出题边界

有主 Note 时默认从以下内容建立核心考察范围：

```text
Part A — Quick Review
+ state 中的价值/薄弱/调度事实
+ 真实 Practice / Review evidence
+ 当前 Topic Registry 中仍 current 且实际支撑 Part A 的 Sources
```

Learner-facing Tutorial（Part B responsibility）用于用户不会后的重新学习和核对当前 canonical 解释，不把其中每个例子、实现细节或教程步骤都考一遍。V0.6.4.2 及更早旧 Note 可能尚未达到 Narrative / Learner Surface contract，可使用其仍正确的当前核心章节，但必须先对本批 Scope 做 Lazy Grounding；不得为 Review 伪造或自动扩写 Tutorial。

## 四类失败归因

用户表示“聊天根本没解释”“Note 第一次出现新核心”“只看这篇无法理解”或“外部资源反而增加负担”时，先判断失败发生在哪一层：

- **user_knowledge_gap**：Dialogue 和 Note 都成立，但用户在 recall、diagnose、modify 或 explain 中暴露错误模型；按正常 Review evidence 评估；
- **dialogue_teaching_gap**：关键 CU 只在 Note 出现，或当前课必须打开 Note 才完成；记录 `tutorial_issues[].kind: dialogue_teaching_gap`，不伪装成 learner weak area；
- **note_relearning_gap**：Note 缺问题入口、必要桥梁、核心模型、结果或自然 Stop，依赖原聊天 / 另一文件才能重学；记录 `tutorial_issues[].kind: note_relearning_gap`，并把 self-sufficiency 标为 not_ready；
- **resource_selection_gap**：外部资源不适配 Scope / learner，导航成本高于收益，资源失效或 Guidance Contract 缺失；记录 `tutorial_issues[].kind: resource_selection_gap`，建议下次重选或 AI-native；
- 多类可以同时存在，但必须分别给 evidence，不能把教学、Note 或资源缺口自动归因于用户没掌握。

仅有后三类教学系统 gap 时，不把 Concept 加入 `weak_areas`，不降低 confidence，不推进 / 缩短 Review schedule，也不把它写入用户 `important_errors`。真实用户 note-only / clean-session 反馈可以更新 human validation 为 partial / failed；Review 不能因为 AI 自检而写 human passed。

`state.note_path` 只指主 Note；绝不扫描 `_archive/`。没有 Note 时只能依据已学 state、Prototype 和真实 evidence，不用模型新知识补成“复习”。

Review 测理解，不考 Source 名称、URL、编号或引用格式。若没有可复习内容，建议 Start/Explain；不现场边教边考。

## Grounding Preflight

出题前对候选 Concept 的主 Note 运行 `source_data.py verify`，并检查 `source_grounding` 与 Registry status。旧迁移数据为 `unverified` 时，只对本批涉及的 Concept 做 Lazy Grounding，不扫描全部 Notes。

- verified + current：可以出题；
- Source changed / unavailable / freshness 无法满足当前 Scope：暂停该 Concept，标 `knowledge_refresh_required`；
- Sources 冲突：保留 IDs 与条件，暂停无法公平评分的 claim；
- missing citation、S999、跨 Topic ID 或 unresolved anchor：不生成确定性 answer key。

暂停只影响相关 Concept；不删除题目历史、不把用户按旧资料判错、不改其 review schedule。网络不可用时仍可复习已有稳定且已验证的本地知识；需要新鲜在线证据的 claim 必须等待刷新。

## Pending 优先

创建题组前检查锁定 Topic 的 `pending_review`。存在 `awaiting_answers` 时从真实 evidence 重现同一批题；除非用户明确放弃，不覆盖路径或另建重叠题组。due 也先检查跨 Topic pending batch。

## Due：保留现有调度

调用：

```text
python shared/scripts/learning_data.py due --learn-root <path-to-.learn> --limit 5
```

只选 eligible 且 `next_review_on <= real today` 的 Concept；paused/completed 可复习，archived、LOW/DEFER、unseen/deferred 排除。默认 5、最多 7，排序不变：

1. weak 或上次 incorrect/unknown；
2. HIGH；
3. 逾期最久；
4. Topic ID、Concept ID。

先报告总数、本批和剩余数；不把积压一次考完。

## 题组设计

整体通常 3～7 题，可组合覆盖多个 Concept：

1. Map：重建数据流/关系；
2. Explain：表达机制与问题；
3. Diagnose：识别错误模型或 Bug；
4. Modify：判断需求该改哪层；
5. Skeleton：组织核心结构，不要求普通 API 拼写。

优先 Map、Diagnose、Modify；题目暴露理解与控制能力，不只测术语。

主 Note 与当前 Prototype/current Sources 冲突时按 Grounding Preflight 暂停受影响题并做 Scope 内 Source Verification。证据确认过时则先刷新主 Note 的 Part A/B/Sources，原题标 `knowledge_refresh_required`，不按旧知识判错、不改 schedule；两种方式同时有效则按条件公平评分；证据不足时保留原答且 schedule 不变。只处理受影响 Concept。

## 两阶段协议

### 阶段 A：只出题

- 一次展示全部问题；
- 不给答案、提示、评分暗示或引导例子；
- 要求一条回复完成，允许“不知道”；
- 先调用 `learning_data.py time`，用真实 compact/ISO time 创建每个 Topic 的 Review evidence；
- 原样保存题目、题号、模式、covered IDs 和 `awaiting_answers`；
- 对每个锁定 Topic 以 `commit-json` 设置 `current_mode: review`、pending path、helper `started_at` 和提交原答的 next action。

收到答案前停止。并发 state 变化时合并非冲突字段；pending 同字段冲突则停止，不覆盖另一题组。

### 阶段 B：先保存原答，再统一评分

先把用户原始回答逐字追加到对应 pending evidence，记录 helper `answered_at`。跨 Topic 可按题号分配，但不改写、补全或纠正。evidence Markdown 也使用精确 Section merge，防止并发覆盖。

保存成功后统一评估：`correct / partial / incorrect / unknown`；`knowledge_refresh_required` 单列。全部评分完成后再集中给压缩纠正，不逐题展开新课程。

## 状态、Note 与调度收尾

只有通过 Grounding Preflight 且不是纯 tutorial artifact failure 的 Concept 才归并为 `strong / partial / incorrect / unknown`。`knowledge_refresh_required`、tutorial gap only、unresolved 或 conflicted Concept 不进入调度计算，原 `last_review`、`last_result`、`interval_days` 与 `next_review_on` 原样保留。可评分 Concept 的阶梯完整保留：

```text
1 → 3 → 7 → 14 → 30 → 60 天
```

- strong 前进；
- partial 在 1/3 天保持，否则退一阶；
- incorrect/unknown 回 1 天；
- `next_review_on` 从 helper 的真实 Review 日期计算。

对每个锁定 Topic 基于 base/candidate 一次 `commit-json`：

- `current_mode: select`；
- Concept 的 `last_review`、schedule time/result、learning status 与离散 confidence；
- 有真实可评分结果时合并 `learning_evidence.review`；只有稳定表现才使用 `validated`，仅 tutorial gap 时保持原值；
- 读取旧 `important_errors` 后去重追加，绝不替换；
- 读取旧 `tutorial_issues` 后，对教学系统 failure 使用 `dialogue_teaching_gap / note_relearning_gap / resource_selection_gap` 的准确 kind、真实摘要与 helper time 去重追加；legacy `tutorial_gap` 继续保留，不得混入 `important_errors`；
- weak areas、keyed review record、清空对应 pending、具体 next action；
- evidence 的 `completed_at` 与 state 所有时间使用 `$learn_time` token。

完整题目、原答和逐题结果留在 reviews。完整读取主 Note，只用 `merge-markdown` 把新暴露的真实误解与纠正写入 Part C；不写“本次复习了 X / 用户回答了 Y”一类 Session Summary。必要时更新 Part A 的高频错误。普通 Review 不重写 Part B。目标 Section 冲突时停止并保留旧内容。

如果 Concept 变 weak，结束建议：

> 先从该 Note 的 Tutorial Entry / Core 重新学习，读到 Stop Point，再选择 Practice；Common / Advanced 不必先读完。

只建议，不自动启动。普通 Review 不为状态小波动重写 Overview；Learning Map 下次实质变化时从 state 刷新。

写后 `sync-index`（不 activate）、`learning_data.py validate` 与 `source_data.py validate`。单个选择题正确不足以标 strong；Map/Diagnose/Modify/Skeleton 的稳定表现更有证据价值。

### Meaningful local snapshot

阶段 A 的 pending questions 属于未完成 Review，不创建 partial commit。只有阶段 B 原答保存、grounded 评分、evidence/Note/state/index 收尾与双 validation 完成后，调用一次 `git_learning.py snapshot --type review --topic <topic-id> --outcome <真实复习结果>`。跨 Topic due batch 按每个独立 Topic operation 使用明确 candidate/meaningful boundary，不把无关 dirty files 合入。

Git commit 不作为 Review evidence，不推进 schedule 或 mastery。Git failure 只使 snapshot pending/failed，不使已完成 Review 失败，也不自动 push。

## 结束

输出已稳定、仍薄弱、最优先补强的一件事和一个决策型下一动作，然后停止，不自动补课或出新题。
