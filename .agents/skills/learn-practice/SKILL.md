---
name: learn-practice
description: Create and verify an opt-in hands-on exercise against an existing V0.6.1-alpha Topic using modify, rebuild-skeleton, debug, or small-feature, and persist only real practice evidence. Use when the user explicitly wants to write, change, debug, or practice; do not use for explanation-only, review, or Topic management.
---

# Learn Practice

练习目标是让用户控制代码，而不是背 API 或从空白重写完整项目。

开始前完整读取：

- [共享原则](../../../shared/PRINCIPLES.md)
- [共享状态协议](../../../shared/STATE_SCHEMA.md)
- [Topic 索引与发现](../../../shared/INDEX_SCHEMA.md)

只有检测到 `0.5-alpha`、`0.6-alpha`、缺失 index 或用户明确要求迁移时，才完整读取 [迁移协议](../../../shared/MIGRATION.md)。只有得到真实 Practice 结果、需要写 living Note 时，才完整读取 [Concept Note 协议](../../../shared/NOTE_SCHEMA.md)。只有 Practice 实质升级 Prototype / 核心链、需要更新 Topic 总览时，才完整读取 [Topic Living Overview 协议](../../../shared/OVERVIEW_SCHEMA.md)。

## 进入条件与上下文

只有用户明确表示想写、修改、重组、调试或加功能时进入。先按 Index 协议发现 `.learn/` 并在需要时迁移，再从 active topic 或用户指定 Topic 读取 `state.json`，定位 Concept 与 `survey.prototype_path`，检查真实 Prototype。不得用聊天历史代替缺失文件。

若 `current_mode: practice` 且 `practice_records` 最新条目仍为 `result: null`，先从该相对路径恢复原练习与验收标准；除非用户明确放弃或要求新练习，不创建第二个重叠练习目录。

- 没有 Prototype 或主题状态：建议先用 `learn-start`；不要临时补成一整套教学流程。
- 用户只想听解释：交给 `learn-explain`。
- 用户想被检验而不是动手：交给 `learn-review`。

## 练习类型

- `modify`：修改现有 Prototype 的一个行为或参数，默认首选。
- `rebuild-skeleton`：参考现有 Prototype 重新组织核心结构；允许查 API，不要求默写。
- `debug`：在原型副本中定位一个真实、局部、可复现的错误。
- `small-feature`：基于 Prototype 增加一个小需求，保持核心链可见。

用户指定类型时使用指定类型；未指定时根据动词和当前薄弱点选择，通常默认 `modify`，无需多问。

## 工作流

### 1. 定义一个可完成练习

练习只针对一个主要能力。给出：

- 场景与目标；
- 可修改文件或代码位置；
- 2～4 条验收标准；
- 可查阅的最小 API 提示；
- 用户最终要提交或运行什么。

背景解释限制为开始练习所需的一小段；不要先讲一整课。

### 2. 准备安全练习面

优先在现有 Prototype 的可恢复副本中练习。默认目录：

```text
<learn-root>/topics/<topic-slug>/practice/<YYYY-MM-DD-HHMM>-<type>/
```

保留通过的原型，不注入 Bug 到用户唯一副本，不未经确认覆盖现有练习目录。

- `modify` / `small-feature`：复制最少所需文件并留下清晰 TODO。
- `rebuild-skeleton`：提供接口、运行命令和可查 API 小抄，不给完整组织答案。
- `debug`：准备可复现的失败、期望行为和测试入口；不提前透露根因。

不要默认要求用户从空白创建完整项目。

### 3. 让用户先操作

一次性交付练习和验收标准，然后等待用户提交修改、运行结果或诊断。不要同时给完整答案。

准备完成后只做一次等待状态写入：把 `current_mode` 设为 `practice`，在 `practice_records` 记录相对路径、Concept、类型和 `result: null`，并让 `next_action` 精确描述用户要修改、运行和提交的真实文件，以便新会话仅靠 `.learn` 恢复。使用真实时间，不在后续等待消息中反复写状态。

用户卡住时，每轮只给足以继续的提示；用户明确要求答案或已经认真尝试后，才展示参考解法，并指出它与用户方案的关键差异。

### 4. 验证与反馈

读取工作区中的实际改动，在安全范围内运行与练习直接相关的命令或测试。反馈顺序：

1. 已经控制住的部分；
2. 阻塞验收的主要差距；
3. 一条最小修复建议；
4. 通过后补充一个最重要的工程或面试连接。

不要因为风格偏好判失败，不把一次练习扩展成全面代码评审。

用户粘贴的代码、终端输出或“已经通过”只能作为线索，不能单独构成 `passed`。必须能够读取对应真实文件，并亲自执行相关测试/命令后才判通过；无法访问文件或执行环境时记录 `not_verified` 或 `blocked`，清楚说明缺少哪项证据。

如果失败暴露的是可能过时的 API 或版本行为，不得凭模型记忆直接改长期 Note。先用与本练习 Scope 直接相关的官方 API / Reference、官方 Docs、Release Notes / Migration Guide 或官方 Examples 核验：

- 证据确认过时：先把主 Note 更新为当前推荐知识；旧内容只有仍有维护价值时才进入 `_archive/<concept-id>/`，并在 Change Log 留简短说明；
- 两种方式同时有效：主 Note 写清适用条件，不错误归档其中一个；
- 只是用户理解错误：追加“我的重要误解”，不归档成旧版本知识；
- 证据不足：记录 `not_verified` 或待核验，不改 canonical knowledge。

### 5. 状态更新

有真实结果后做一次局部更新：

- 完成后将 `current_mode` 设为 `select`；
- `last_practice` 和 `practice_outcome`；
- 根据证据将 `learning_status` 设为 `working`、`weak` 或 `strong`；
- `confidence` 只使用 `low / medium / high`，并与实际表现一致；
- 先读取现有 `important_errors`，把新的严重误解或真实 Bug 去重后追加，记录错误、纠正、证据路径和真实时间；绝不覆盖旧数组；
- 更新 `weak_areas` 与具体 `next_action`。

如果用户尚未尝试或练习被环境阻塞，不得标为 `strong`。

同时按 Note 协议创建或更新该 Concept 的唯一 canonical current living Note，只压缩写入真实产生的“项目中的使用、实际踩坑 / Practice Evidence、相关代码、重要误解”。引用相对练习路径，不复制完整日志或源码。如果此前没有 Note，可以只创建包含这些真实章节的最小 Note。`state.note_path` 永远指向主 Note，不得指向 archive。

普通 Practice 不刷新 Overview。只有本轮真实、有效地升级了 Prototype / Authentic Example，改变它验证的核心内容，或经权威来源确认 Topic 核心链发生变化时，才按 Overview 协议在阶段结束时最小更新同一个 `OVERVIEW.md`；只改 Prototype、核心链或版本说明的相关章节，保留用户手写与未知章节，不复制 Practice 或 Note 正文。如果历史 Topic 没有 Overview，普通练习不为补文档而拖慢流程；发生上述实质变化时才可基于现有证据创建最小 Overview 并设置 `overview_path`。

Practice 可为 HIGH/MEDIUM 且值得长期记忆的 Concept 初始化 1 天 schedule，但不因练习结果推进 Review 阶梯；间隔调整只由 `learn-review` 的真实回忆表现触发。最后在 Note / Evidence 与必要的 Overview 写入完成后，使用真实时间更新 Topic `updated_at`，写后重新解析 JSON，并同步 index 一次。

## Prerequisite Patch

只有缺失的直接前置导致用户无法开始练习时，给一个很短的补丁，然后返回同一练习。不要借此启动 Explain 全流程；需要系统解释时明确建议用户切换到 `learn-explain`。
