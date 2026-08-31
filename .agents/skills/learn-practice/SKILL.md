---
name: learn-practice
description: Create and verify an opt-in hands-on exercise against one stable V0.6.5-alpha Topic, using Evidence Sources for API facts and real import/compile/run evidence for pass/fail, then preserve real evidence safely. Use when the user explicitly wants to write, change, debug, or practice; do not use for explanation-only, guided resource learning, review, or Topic management.
---

# Learn Practice

让用户控制真实代码或任务，而不是背 API 或从空白重写整个项目。

开始前完整读取：

- [共享原则](../../../shared/PRINCIPLES.md)
- [Guided Learning Contract](../../../shared/GUIDED_LEARNING.md)
- [共享状态协议](../../../shared/STATE_SCHEMA.md)
- [Topic 索引与发现](../../../shared/INDEX_SCHEMA.md)
- [Source Grounding Contract](../../../shared/SOURCE_GROUNDING.md)
- [Topic Source Registry 协议](../../../shared/SOURCE_SCHEMA.md)
- [Personal Learning Repository 协议](../../../shared/PERSONAL_REPOSITORY.md)

检测到 `0.5-alpha`～`V0.6.4.4.1-alpha`、缺失 index、legacy Topic 日志或用户明确迁移时才读取 [迁移协议](../../../shared/MIGRATION.md)。得到真实结果、需要写 Note 时读取 [Concept Note 协议](../../../shared/NOTE_SCHEMA.md)。新建主 Note 需要加入知识树/路线链接，或 Practice 实质升级核心链/Prototype 时才读取 [Topic Living Overview 协议](../../../shared/OVERVIEW_SCHEMA.md) 与 [Learning Path 协议](../../../shared/LEARNING_PATH_SCHEMA.md)。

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

若题目依赖快速变化的 API、参数、弃用或版本行为，先从当前 Topic Registry 定向检索并核验 `evidence` Source；复用 current Source，必要时最小注册。Teaching Source 可以帮助设计渐进任务，但不能定义 pass/fail API 事实。Source 只定义“当前应该怎样调用/表现”，不能证明用户实现已经通过。来源 changed/conflicted/unresolved 时先刷新或暂停受影响验收条件，不把模型记忆写成 API 小抄。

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

读取实际文件并在安全范围运行直接相关命令/测试。快速变化框架同时核验安装版本、关键 import / API symbol，再 compile 或运行最小路径；可用 `runtime_verify.py` 做 Python import/file 检查。反馈顺序：已控制部分 → 主要差距 → 一条最小修复 → 通过后的一个重要工程/面试连接。

用户粘贴代码、输出或“已通过”只是线索；必须能读取真实文件并亲自运行才标 `passed`。无法访问、缺依赖/凭据或不能执行时记录 `not_verified` / `blocked` / `runtime verification unavailable`，说明缺少的证据。

若失败可能来自过时 API，必须先用 Scope 内 current Sources 核验并记录 Source IDs：

- 确认过时：主 Note 的 Part A/B 更新到当前教程；有真实 legacy 价值才归档；
- 两种方式都有效：写清适用条件；
- 用户误解：写 Part C，不归档；
- 证据不足：不改 canonical knowledge。

无论文档怎样描述，`passed` 仍必须来自读取用户实际文件并运行直接相关命令/测试。Source citation、官方示例或用户粘贴输出都不能代替运行证据。

## 结果收尾

面向用户的验证与反馈完成后再一次性持久化，不在练习过程中维护文档。

### Evidence 与 Note

完整 evidence 留在 practice 目录。完整读取主 Note，并用 `inspect-markdown` / `merge-markdown` 只更新真实相关内容：

- Part A：必要的实际使用结论或高频错误；
- Part C：只写真实个人误解、实际踩坑、Practice 错误/纠正、相关代码与相对路径；不写普通学习过程或 Session Summary；
- Part B：只有本练习形成了可复用的教学步骤、真实输出解释或普遍性错误/反例时才最小补充，普通 typo 不让 Tutorial 膨胀。

若更新 Part A/B 中的可核验 API claim，同时更新 `[Sxxx]` 与 `## Sources` 支持关系并运行 `source_data.py verify`。只写 Part C 的个人运行证据不强制新增 Source citation。

没有 Note 时可以创建只含真实内容的最小三部分 Note；不填空章节。用户/未知 Section、代码块和并发无关更新不丢；目标 Section 冲突时停止，不整文件覆盖。

新主 Note 创建后，最小更新 Overview 知识树对应节点为相对链接。只有 Prototype/核心链真实升级时才改相关 Overview Section；普通结果不全文刷新。使用 Section merge，整轮至多一次。

### State 与 index

基于最新安全 base/candidate，对锁定 Topic 一次提交：

- `current_mode: select`；
- `last_practice`、`practice_outcome` 使用 helper 时间和真实结果；
- 合并 `learning_evidence.practice`：准备 / 尝试但未真实通过为 `attempted`，读取实际文件并运行通过后才是 `verified`；若表现同时证明用户能解释 / 修改核心机制，可把 understanding 记为 `demonstrated`；
- 依据证据设置 `working / weak / strong` 与离散 confidence；
- 对已有 keyed practice record 更新 result，不丢并发新记录；
- 读取旧 `important_errors`，完全去重后追加错误、纠正、证据路径与 `$learn_time`；候选遗漏旧项会被 helper 拒绝；
- 更新 weak areas、主 note path 与具体 next action；
- 仅在本轮触及 canonical API claim 时更新 `source_grounding`：verify 成功为 `verified`，changed/unresolved 为 `needs_refresh`，冲突为 `conflicted`；真实运行通过不能把未核验知识自动标成 `verified`；
- 可为 HIGH/MEDIUM 初始化 1 天 schedule，但不推进 Review 阶梯。

使用 `commit-json`，写后 `sync-index`（不重新 activate）、`learning_data.py validate` 和 `source_data.py validate`。所有 created/updated/completed/practice/source 时间由 helper 生成，拒绝提示词指定的假时间。

### Meaningful local snapshot

练习准备与等待用户提交属于 unfinished operation，不创建 partial commit。只有真实验证、反馈、evidence/Note/state/index 持久化和双 validation 完整结束后，调用一次 `git_learning.py snapshot --type practice --topic <topic-id> --outcome <真实练习结果>`；候选是本次 practice evidence、相关 Note/state/index/Registry 与 durable user artifact 的显式列表。

一次完成的 Practice 最多一个 `practice(<topic>): ...` commit。Git failure 不改变 `passed / partial / blocked / not_verified` 的真实运行判断，不删除 working tree，也不自动 push。

## Prerequisite Patch

只有直接前置缺失导致无法开始时给一个很短补丁，然后返回同一练习；需要系统教学则建议切换 `learn-explain`，不在 Practice 吞并 Explain。
