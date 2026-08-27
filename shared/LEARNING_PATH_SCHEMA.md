# V0.6.4.1-alpha Topic Learning Path 协议

## 角色与位置

每个需要默认引导的新 Topic 可以维护一份：

```text
<learn-root>/topics/<topic-id>/LEARNING_PATH.md
```

它回答“我应该先学什么、当前看什么、去哪个 Note、同时看 Prototype 哪里、必须理解什么、暂时忽略什么、下一步是什么”。它不是课程正文，也不是第二份 state。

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

同时查看：
prototype/<file>:<start>-<end>

本课 Core 目标：
1. ...

暂时不用深入：
- ...

读到这里即可继续：
→ <Next Concept>
```

Note 尚未实际生成时不创建空 Note，也不写死链；写成“Tutorial 尚未生成；回复‘继续’进入本课”。Prototype 定位必须指向实际文件，并尽量使用稳定的小范围行号或结构名。Learning Path 不承载 Common / Advanced 教学细节；它只告诉用户下一课、Core 目标、看哪个 Note、Prototype 先看哪里、暂时忽略什么和 Stop Point。

## 路线选择

- novice：从读懂 Prototype 所需的最小基础 Concept 开始；
- transfer：利用已有相近技术，跳过已被 evidence 覆盖的通识，但保留差异与误迁移 lesson；
- fast：通常以 state next action + Decision-Ready Options 为主；若路线确有价值可以生成紧凑 Path，但不强制长教程。

路线顺序来自当前 Target、真实前置、Knowledge Map、Triage 与已有 learning evidence。不得根据标题猜测完整课程，也不得把 LOW / DEFER 塞进默认主线。用户明确跳课、先 Practice 或只准备面试时，最小更新受影响顺序即可。

## 与 state 的边界

Learning Path 可以显示从本轮最新 state 派生的轻量标记，但不得维护权威 `learning_status`、confidence、next action、schedule 或 due。

用户可读状态必须使用：

- `仅在 Survey 中见过`：只有 mapped / seen；
- `正在学习 / 基本理解`：有有效 Explain；
- `已有 Practice 证据`：有真实 practice record；
- `有稳定证据`：Practice / Review 支持 strong。

state 改变时不是每次都重写 Path。只有顺序、真实前置、Note/Prototype 定位、Deferred/跳过或阶段入口发生实质变化时，才更新受影响 Stage。

## Living Update 与并发

Start 创建默认路线；Explain 完成一个 Tutorial 后，把对应 lesson 的 Note 变为真实链接，并在必要时推进受影响的“完成后”指向；Practice 只有形成明确 gate 或暴露普遍前置缺口时才最小更新；Hub 只在实际恢复缺失 Path 时 Lazy Build。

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

0.5～0.6.3 迁移只增加 `learning_path_path: null`（字段缺失时），不生成文件，不扩写旧 Note，也不从旧 state 猜整套 Tutorial。用户下一次实际进入 Topic 时，才基于当前 state、Overview、真实 Notes、Prototype 与 Sources 创建最小路线。
