# V0.6.4.4-alpha Topic Learning Path 协议

## 角色与位置

每个需要默认引导的新 Topic 可以维护一份：

```text
<learn-root>/topics/<topic-id>/LEARNING_PATH.md
```

它回答“我应该先解决什么问题、为什么按这个顺序学、当前推荐什么 Teaching Surface 和教学载体、去哪个 Note、必要时看哪个 durable artifact、必须形成哪个主要认知变化、暂时忽略什么、下一步是什么”。它不是课程正文，也不是第二份 state。

```text
OVERVIEW.md       → 领域地图与核心链
LEARNING_PATH.md  → 推荐学习顺序与阅读导航
notes/<id>.md     → Concept Tutorial
state.json        → 权威 next action、学习状态与调度
```

`state.learning_path_path` 只在文件真实创建后写固定路径 `topics/<slug>/LEARNING_PATH.md`；否则为 `null`。

## 最小结构

只写真实路线和定位，不填空模板：

```markdown
# <Topic> Learning Path

## 路线说明

为什么采用这个顺序；哪些是前置；哪些当前可以跳过。

## Stage 1 — <阶段名>

### 1. <Concept>

教程：
[<Concept>](notes/<concept-id>.md)

教学载体：
Micro Example

Recommended surface：
AI-native / Guided visual resource + AI explanation

Main Question：
为什么当前模型不足以解决这一课的问题？

可选深层上下文（仅实际存在且 Integration 有价值时）：
prototype/<file>:<start>-<end>

本课 Core 目标：
1. ...

暂时不用深入：
- ...

读到这里即可继续：
→ <Next Concept>
```

Note 尚未实际生成时不创建空 Note，也不写死链；写成“Tutorial 尚未生成；回复‘继续’进入本课”。Main Question 应是一个学习者愿意追下去的真实问题，不是定义改写，也不提前复制 Note 答案。`教学载体` 与 `Recommended surface` 都是面向人的轻量 hint，可写 `AI-native Micro Example`、`Guided visual resource + AI explanation` 或其他真实组合。它们不是新的机器 Truth Source，不写入 state；资源失效、用户拒绝或 learner fit 变化时，下一轮按当前 Scope 重新判断。

Example / Prototype 定位是可选项，且必须指向实际存在的 durable 文件；ephemeral Example 不写路径。定位尽量使用稳定的组件 / Section 名或小范围行号。对于单 Concept，Note Core 必须局部自足，Prototype 只能列为 `Optional Deep Context`；Learning Path 不得把跨文件导航写成理解前置。它也不承载 Common / Advanced 教学细节，只告诉用户下一课、Main Question、Core 目标、当前载体、必要导航、暂时忽略什么和 Stop Point。

## 路线选择

- novice：从读懂当前最小教学载体所需的基础 Concept 开始；
- transfer：利用已有相近技术，跳过已被 evidence 覆盖的通识，但保留差异与误迁移 lesson；
- fast：通常以 state next action + Decision-Ready Options 为主；若路线确有价值可以生成紧凑 Path，但不强制长教程。

路线顺序来自当前 Target、真实前置、Knowledge Map、Triage、当前 Artifact Strategy 与已有 learning evidence。不得根据标题猜测完整课程，也不得把 LOW / DEFER 塞进默认主线。`selected_depth: interview / deep` 不得自动扩大 Core 或把全部扩展塞进默认主线。用户明确跳课、先 Practice 或只准备面试时，最小更新受影响顺序即可。

## 与 state 的边界

Learning Path 可以显示从本轮最新 state 派生的轻量标记，但不得维护权威 `learning_status`、confidence、next action、schedule 或 due。

用户可读状态必须使用：

- `仅在 Survey 中见过`：只有 mapped / seen；
- `已教学，理解未验证`：只有 Explain delivery；
- `有可观察理解证据`：用户主动准确解释或 lightweight evidence；
- `已有 Practice 证据`：有真实 practice record；
- `已验证掌握`：Practice / Review evidence 支持 strong。

state 改变时不是每次都重写 Path。只有顺序、真实前置、Note / durable artifact 定位、Artifact hint、Deferred / 跳过或阶段入口发生实质变化时，才更新受影响 Stage。

## Living Update 与并发

Start 创建默认路线并写 Main Question 与本轮实际 Artifact hint；Explain 完成一个 Tutorial 后，把对应 lesson 的 Note 变为真实链接，校正本轮已证明有效的 Main Question，并在必要时推进受影响的“完成后”指向；Practice 只有形成明确 gate 或暴露普遍前置缺口时才最小更新；Hub 只在实际恢复缺失 Path 时 Lazy Build。Hub 不根据 hint 反推机器策略，也不新增 artifact dashboard。

修改前完整读取并使用 `inspect-markdown` / `merge-markdown` 的完整 heading path 与 Section hash。未知/用户章节、不相关 Stage 原样保留；目标 Section 并发变化时停止，不整文件覆盖。始终更新同一 `LEARNING_PATH.md`，不创建时间戳或 Session 副本。

## “继续”路由

Hub / 当前 Skill 收到“继续”时：

1. 锁定入口 active / explicit Topic；
2. 读取 `state.next_action`；
3. 读取 `learning_path_path` 对应路线；
4. next action 是推荐 lesson 时直接路由 `learn-explain`；
5. next action 是 Practice gate 时路由 `learn-practice`；
6. due Review 可以提示，但不强行覆盖用户继续学习的意图；
7. 只有真实必要分叉才询问选择。

Path 不能反向覆盖 state。二者暂时不一致时以 state 的机器 next action 为准，报告并最小修复对应 Path Section。

## Lazy Migration

0.5～0.6.4.2 的迁移不生成或改写 `LEARNING_PATH.md`，不扩写旧 Note，不删除旧 Prototype，也不从旧 state 猜 Artifact Strategy 或 Main Question。用户下一次实际进入 Topic 时，才基于当前 state、Overview、真实 Notes、现有 durable artifacts 与 Sources 创建 / 最小更新路线；旧 Prototype 可以保留为 Optional Deep Context，而不再成为新教学的强前置。
