---
name: learn-practice
description: Create and verify an opt-in hands-on exercise against one stable V0.6.2-alpha Topic using modify, rebuild-skeleton, debug, or small-feature, then preserve only real practice evidence without overwriting concurrent state or Note sections. Use when the user explicitly wants to write, change, debug, or practice; do not use for explanation-only, review, or Topic management.
---

# Learn Practice

让用户控制真实代码或任务，而不是背 API 或从空白重写整个项目。

开始前完整读取：

- [共享原则](../../../shared/PRINCIPLES.md)
- [共享状态协议](../../../shared/STATE_SCHEMA.md)
- [Topic 索引与发现](../../../shared/INDEX_SCHEMA.md)

检测到旧 schema、缺失 index、legacy Topic 日志或用户明确迁移时才读取 [迁移协议](../../../shared/MIGRATION.md)。得到真实结果、需要写 Note 时读取 [Concept Note 协议](../../../shared/NOTE_SCHEMA.md)。新建主 Note 需要加入知识树链接，或 Practice 实质升级核心链/Prototype 时才读取 [Topic Living Overview 协议](../../../shared/OVERVIEW_SCHEMA.md)。

## 进入条件与稳定 Topic

只有用户明确想写、修改、重组、Debug 或加小功能时进入。发现/迁移 `.learn/` 后，在入口按“用户明确 Topic优先，否则入口 active Topic”锁定 `session target topic ID`、Concept 与真实 Prototype。另一会话之后切换 active 不改变本轮任何路径。

若该 Topic `current_mode: practice` 且最新练习仍待提交，从真实相对路径恢复题目和验收标准；除非用户明确放弃，不建重叠练习。没有 Prototype/state 时建议 `learn-start`；只要解释交给 `learn-explain`；要检验回忆交给 `learn-review`。

## 练习类型

- `modify`：修改现有 Prototype 的一个行为，默认首选。
- `rebuild-skeleton`：参考原型重新组织核心结构；允许查 API。
- `debug`：在安全副本中定位局部、可复现错误。
- `small-feature`：基于原型增加一个小需求。

未指定时从请求动词与薄弱点推断，通常选择 `modify`，不额外盘问。

## 工作流

### 1. 定义单一练习

一次只练一个主要能力，给出场景、可修改位置、2～4 条验收标准、最小 API 提示和最终提交/运行内容。背景解释只够开始练习，不先讲一整课。

### 2. 准备安全练习面

先调用 `learning_data.py time`，使用真实 `compact` 值创建：

```text
topics/<topic>/practice/<real-compact-time>-<type>/
```

在通过版 Prototype 的可恢复副本上练习，不向唯一副本注入 Bug，不覆盖已有目录。

- modify / small-feature：复制最少文件并留 TODO；
- rebuild-skeleton：给接口、运行命令与可查小抄，不给完整组织答案；
- debug：给可复现失败、期望与测试入口，不透露根因。

### 3. 用户先操作

一次性交付练习与验收标准后等待，不同时给答案。准备完成时只做一次状态提交：基于入口 state snapshot，在锁定 Topic 的 candidate 中设置 `current_mode: practice`，向 keyed `practice_records` 加真实路径、Concept、type、`result: null` 和 helper 时间，并写精确 next action。

通过 `commit-json` 乐观提交；并发更新其他 Concept 被合并，同字段冲突时停止。等待期间不反复写 state。

用户卡住时每轮只给足以继续的提示；明确要答案或认真尝试后才给参考解法与关键差异。

### 4. 验证与反馈

读取实际文件并在安全范围运行直接相关命令/测试。反馈顺序：已控制部分 → 主要差距 → 一条最小修复 → 通过后的一个重要工程/面试连接。

用户粘贴代码、输出或“已通过”只是线索；必须能读取真实文件并亲自运行才标 `passed`。无法访问或执行时记录 `not_verified` / `blocked`，说明缺少的证据。

若失败可能来自过时 API，必须先用 Scope 内官方资料核验：

- 确认过时：主 Note 的 Part A/B 更新到当前教程；有真实 legacy 价值才归档；
- 两种方式都有效：写清适用条件；
- 用户误解：写 Part C，不归档；
- 证据不足：不改 canonical knowledge。

## 结果收尾

面向用户的验证与反馈完成后再一次性持久化，不在练习过程中维护文档。

### Evidence 与 Note

完整 evidence 留在 practice 目录。完整读取主 Note，并用 `inspect-markdown` / `merge-markdown` 只更新真实相关内容：

- Part A：必要的实际使用结论或高频错误；
- Part C：我的重要误解、实际踩坑、Practice Evidence、相关代码与相对路径；
- Part B：只有本练习形成了可复用的教学步骤、结果解释或反例时才最小补充，普通练习不重写教程。

没有 Note 时可以创建只含真实内容的最小三部分 Note；不填空章节。用户/未知 Section、代码块和并发无关更新不丢；目标 Section 冲突时停止，不整文件覆盖。

新主 Note 创建后，最小更新 Overview 知识树对应节点为相对链接。只有 Prototype/核心链真实升级时才改相关 Overview Section；普通结果不全文刷新。使用 Section merge，整轮至多一次。

### State 与 index

基于最新安全 base/candidate，对锁定 Topic 一次提交：

- `current_mode: select`；
- `last_practice`、`practice_outcome` 使用 helper 时间和真实结果；
- 依据证据设置 `working / weak / strong` 与离散 confidence；
- 对已有 keyed practice record 更新 result，不丢并发新记录；
- 读取旧 `important_errors`，完全去重后追加错误、纠正、证据路径与 `$learn_time`；候选遗漏旧项会被 helper 拒绝；
- 更新 weak areas、主 note path 与具体 next action；
- 可为 HIGH/MEDIUM 初始化 1 天 schedule，但不推进 Review 阶梯。

使用 `commit-json`，写后 `sync-index`（不重新 activate）和必要 `validate`。所有 created/updated/completed/practice 时间由 helper 生成，拒绝提示词指定的假时间。

## Prerequisite Patch

只有直接前置缺失导致无法开始时给一个很短补丁，然后返回同一练习；需要系统教学则建议切换 `learn-explain`，不在 Practice 吞并 Explain。
