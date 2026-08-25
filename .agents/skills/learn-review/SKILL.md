---
name: learn-review
description: Run manual, Topic, interview, or due Review against canonical current V0.6.1-alpha knowledge with no hints before answers, preserve raw evidence, grade in one pass, and update coarse spaced-review schedules. Use when the user asks to review, quiz, test recall, check readiness, interview-check, or review due Concepts; do not use while teaching, surveying, or managing Topics.
---

# Learn Review

检测“当时看懂了，现在其实不会”，并把考试者与教学者行为隔离。

开始前完整读取：

- [共享原则](../../../shared/PRINCIPLES.md)
- [共享状态协议](../../../shared/STATE_SCHEMA.md)
- [Topic 索引与发现](../../../shared/INDEX_SCHEMA.md)
- [Concept Note 协议](../../../shared/NOTE_SCHEMA.md)

只有检测到 `0.5-alpha`、`0.6-alpha`、缺失 index 或用户明确要求迁移时，才完整读取 [迁移协议](../../../shared/MIGRATION.md)。

## 进入条件与覆盖范围

先按 Index 协议发现 `.learn/` 并在需要时迁移。支持四种范围：

- `manual`：用户点名一个或少量 Concept；
- `topic`：当前或指定 Topic 的高价值核心；
- `interview`：已学的面试核心与项目表达；
- `due`：从 index 中全部 Topic 扫描已到期 Concept。

没有指定模式时，根据请求选择；普通“复习这个主题”使用 `topic`，明确 `$learn-review due` 使用 `due`。manual/topic/interview 读取 active topic 或用户明确指定 Topic 的 `state.json`。默认只从以下范围选题：

- `priority: high`；
- 用户选择过深入、即 `selected_depth != none`；
- 面试核心；
- `weak_areas`；
- `important_errors` 中的严重误解或真实 Bug；
- Prototype 的核心控制链。

排除 `priority: low/defer`、未接触概念、普通 API 参数和无关术语。用户明确指定范围时尊重指定范围，但仍不把未学内容伪装成复习。

有主 Note 时只读取 `state.note_path` 指向的 `notes/<concept-id>.md` 作为当前出题知识；不得扫描 `notes/_archive/`，不得从 archive 生成默认题目或答案。没有主 Note 时只能依据已学 state、Prototype 与真实 evidence 出题，不能用 archive 补成当前课程。

如果没有可复习内容，建议先使用 `learn-start` 或 `learn-explain`，不要现场边教边考。

创建新题组前先检查相关 Topic 的 `pending_review`。存在 `awaiting_answers` 时优先恢复 evidence 中的同一批题；除非用户明确放弃旧批次，否则不得覆盖 pending 路径或另建重叠题组。due 模式也先扫描未归档 Topic 的 pending batch。

## Due 模式：有限批次

`due` 不依赖 active topic。读取 index 并扫描未归档的各 Topic state，只选择 `review_schedule.eligible: true` 且 `next_review_on <= today` 的 Concept；paused/completed 仍可复习，archived 排除。同时继续排除 LOW/DEFER、unseen/deferred 与普通 API 琐事。

默认选 5 个，单批最多 7 个，排序为：

1. weak 或上次 `incorrect/unknown`；
2. HIGH；
3. 逾期最久；
4. Topic ID、Concept ID 稳定排序。

优先使用共享结构化辅助命令 `learning_data.py due --limit 5`，或执行完全相同的规则。先报告 Today Due 总数、本批数量和批后剩余数；不得因积压 50 个而一次全考。

## 题组设计

默认组织一个小而完整的批量题组，整体通常 3～7 题；一题可以覆盖多个相关 Concept，不为 due 批次中的每个 Concept 各出五种题。根据已学内容使用以下五类：

1. **Map**：重建完整系统数据流或把组件放回正确位置。
2. **Explain**：用自己的话表达一个核心机制和它解决的问题。
3. **Diagnose**：判断错误理解、失败日志或 Bug 的主要原因。
4. **Modify**：说明新需求应该改系统哪一层以及为什么。
5. **Skeleton**：重新组织主要结构；不要求记住普通 API 拼写。

覆盖面不足时可以省略不适用类型，但优先保留 Map、Diagnose 和 Modify。问题必须能暴露理解与控制能力，不只检查术语记忆。

出题或评分时若出现与当前 Scope 直接相关的明确过时信号（例如主 Note 与当前 Prototype 冲突，或已有官方迁移证据），先暂停受影响题目并按 Note 协议做 Source Verification。不得因模型记忆、社区帖子或“好像改了”改库：

- 官方证据确认题目依据已过时：把主 Note 刷新为当前 canonical knowledge，必要时按价值归档；该题标记 `knowledge_refresh_required`，不把用户按旧知识的回答记为新误解，也不改变该 Concept 的间隔或掌握状态；建议刷新后重新 Review。
- 两种方式同时有效：在主 Note 写清适用条件，并按题目明确的条件公平评分，不错误归档。
- 只是用户误解：按正常 Review 评分，并更新“我的重要误解”，不作为 legacy 归档。
- 无足够官方证据：不做过时判定；若因此无法公平评分，保留原答并把该题标为待核验，schedule 不变。

知识刷新只限受影响的 Concept，不自动扫描或重写整个 Topic。

## 两阶段协议

### 阶段 A：只出题与收集

- 一次展示全部问题；
- 不给答案、提示、评分标准暗示或引导性例子；
- 要求用户在一条回复中完成，允许明确标注“不知道”；
- 使用真实时间与稳定 batch ID，在每个涉及 Topic 的 `reviews/` 中创建 evidence 草稿，原样保存题目、题号、模式、covered concept IDs 和 `status: awaiting_answers`；跨 Topic 批次按 Topic 分文件但共享 batch ID；
- 对每个涉及 Topic 一次性把 `current_mode` 设为 `review`，写入可恢复的 `pending_review` 路径，并把 `next_action` 设为“提交本题组原始回答”。

在收到答案前停止。不要一边考一边教。

若新聊天发现 `pending_review.status: awaiting_answers`，先读取 evidence 文件并重新展示同一题组；不要因为聊天记录消失而另出一套题。

### 阶段 B：先保存原答，再统一评估

收到用户答案后，先把每个 Topic 对应题号的原始回答逐字追加到它的 pending evidence 文件：

```text
<learn-root>/topics/<topic-slug>/reviews/<YYYY-MM-DD-HHMM>-<mode>-review.md
```

记录真实回答时间。跨 Topic 时可以截取对应题号的原文，但不得改写、补全或纠正。完成保存后才统一评估。

对可公平评分的题标记：`correct`、`partial`、`incorrect` 或 `unknown`；因已证实过时或证据不足而暂停的题在 Review evidence 中单独标记 `knowledge_refresh_required`，它不是 state 中的 Review 结果枚举，也不混入学习结果。对正常评分题说明：

- 用户已经具备的正确模型；
- 关键缺口或误解；
- 正确答案的压缩版本；
- 这个缺口应该回到 Explain 还是 Practice。

先完成全部评分，再集中教学纠正。避免每评一题就展开新的长解释。

## 状态更新

把逐题 `correct/partial/incorrect/unknown` 归并为每个 Concept 的粗粒度调度结果：稳定完成能暴露理解的题才是 `strong`；有关键缺口为 `partial`；错误模型为 `incorrect`；明确不知道或无可评分证据为 `unknown`。`knowledge_refresh_required` 不归并为表现结果，并保持该 Concept 原 `last_review`、schedule、learning status 与 confidence 不变；下面的 Concept 级更新只适用于至少有一道正常评分题的 Concept。统一评估完成后，每个涉及 Topic 只做一次结构化局部更新：

- 将 `current_mode` 设为 `select`；
- 使用真实、带时区时间更新涉及 Concept 的 `last_review` 与 `review_schedule.last_review_at/last_result`；
- 按 `1 → 3 → 7 → 14 → 30 → 60` 调整：`strong` 前进一阶，`partial` 在 1/3 天保持、否则退一阶，`incorrect/unknown` 回到 1 天；从真实 Review 日期计算 `next_review_on`；
- 依据证据更新 `learning_status` 与离散 `confidence`；
- 读取旧 `important_errors`，把新的重要误解去重追加，绝不覆盖已有内容；
- 同步 `weak_areas`；
- 向现有 `review_records` 追加日期、相对 evidence 路径、模式、覆盖 concept ID 和粗粒度结果；
- 把 evidence 标为已评估并清空 `pending_review`；
- 写入一个具体 `next_action`。

只把新暴露的真实误解压缩进对应 Concept 的唯一 canonical current living Note 的“我的重要误解”；完整问题、原答与逐题评分留在 Review evidence。若 Note 不存在，可以创建只含真实误解和必要纠正的最小 Note，并更新 `note_path`。经权威证据触发的知识刷新按 Current Knowledge First 更新主 Note、Sources 与简短 Change Log；`note_path` 永远不指向 archive。

最后用真实时间更新 Topic `updated_at`，写后重新解析 JSON，并同步 index 一次。不要用百分比或小数假装精确掌握度。单个选择题正确不足以标记 `strong`；Map、Diagnose、Modify 或 Skeleton 的稳定表现更有证据价值。

## 结束输出

给出紧凑的 Review 结论：

- 已稳定；
- 仍薄弱；
- 最优先补强的一件事；
- 对应的决策型下一动作。

结束后停止，不自动启动补课或新题组。
