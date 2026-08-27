# V0.6.4.1-alpha Guided Learning Contract

本协议完整保留 V0.6.4 Guided Learning，只修正一个真实失败：Tutorial 技术上完整，却因为第一屏过密、代码墙和过早边界条件而难以阅读。完整 Prototype 仍然尽快一次性交付，Tutorial Self-Sufficiency 继续成立；新增原则是：

> Self-Sufficient does not mean all information must appear at once.

> Complete does not mean readable.

```text
Prerequisite Assessment
→ Teaching Strategy
→ Prerequisite Primer
→ Conceptual Preload
→ Complete Prototype / Authentic Example
→ Runtime Verification
→ Guided Walkthrough
→ Knowledge Map
→ Recommended Default Path
→ 用户只需说“继续”
```

START 在 Guided Walkthrough 与 Default Path 后停止，不自动把所有 Concept 教完。正式 Tutorial 由后续 Explain 完成。

## 1. Teaching Strategy Is Scope-Local

系统为当前 Survey 或 Concept Scope 选择教学策略，不给用户贴永久人格标签，也不每轮展示模式菜单；不要求用户反复选模式。

| mode | 使用条件 | 默认行为 |
|---|---|---|
| `novice` | 第一次接触、明确无基础、持久 evidence 缺少必要前置，或已表现为无法自主阅读 Prototype | Foundation Primer + Guided Walkthrough + 默认路线 |
| `transfer` | 已掌握相近技术，但当前技术有新的语法、概念或容易误迁移的差异 | Transfer Primer；主动讲相同点、差异与误迁移边界 |
| `fast` | 明确要求快速跑通、已有本 Topic 基础、持久 evidence 支持前置，或明确不要教程 | 最小术语补丁 + 完整 Prototype + 紧凑 Map / Decision-Ready Options |

优先依据：`.learn` 中的真实 Concept / Practice / Review evidence → 当前对话已表达的基础 → 相近技术知识 → 最多一个真正改变教学方案的短问题。不得连续进行资格考试。

`prerequisite_distance` 只用于选择当前教学策略：

- `small`：已有足够基础，只补当前 Prototype 必需词汇；
- `medium`：有相近基础，使用 Transfer Primer；
- `large`：缺少阅读 Prototype 的最低模型，使用 Foundation Primer。

同一 Topic 的不同 Concept 可以使用不同 mode。state 只保存最近一次 Scope 的教学策略，不能把它解释成永久用户画像。

## 2. Primer and Preload Have Different Jobs

Prerequisite Primer 回答“读接下来的 Prototype 前最低需要知道什么”。它只补 Prototype 中实际出现且无法跳过的语法、对象或背景，通常 1～5 点；不扩张成另一门课程。

Conceptual Preload 回答“当前新技术本身有哪些核心角色，它们怎样连接”。它继续保持一次性交付、4～8 个核心词和紧凑关系图。

```text
Primer: Python function / dict / TypedDict 的最低阅读入口
Preload: State / Node / Edge / Routing
```

Primer 不能提前讲当前核心链不需要的底层实现、性能细节或高级语法。

## 3. Prototype Creation Is Not Teaching; Reading Requires Teaching

Prototype 仍然一次创建，不采用“写一行 → 讲一行 → 等用户”的流程。交付 runnable claim 前，在环境允许时必须执行最小 runtime verification：import、compile、运行最小核心路径或直接相关测试。

```text
Source Grounding   = 文档说明当前 API / 行为应该怎样
Runtime Verification = 当前安装版本与真实环境能否这样运行
```

快速变化框架应同时记录已安装版本。文档与 runtime 不一致时说明版本差异。缺少依赖、网络、凭据、执行权限或合适环境时写 `runtime verification unavailable`，不得声称 verified working。

## 4. Guided Walkthrough

`novice` / `transfer` 的 Prototype 运行后，按数据流和执行顺序选择 5～10 个真正控制核心链的站点。每站必须让用户知道：

```text
Read / 看哪里
→ 先看什么
→ 这段在做什么
→ 为什么需要
→ 与前后数据流怎样连接
→ Understand / 现在必须理解什么
→ Ignore for now / 暂时不用理解什么
```

每站尽量短，只保留 `看哪里 → 一句理解 → 为什么 → 暂时忽略`。可以给一个 mental check：`看完后你应该能回答……`。它只是导航；系统不等待、不评分、不更新 confidence、不切换到 Review，并直接继续下一站。用户主动说当前站不懂时才补讲。需要详细教学时指向对应 Concept Tutorial；Walkthrough 不成为第二篇长教程。

Guided Walkthrough 不是逐行注释。imports、空行、普通样板和不控制核心链的 API 调用应省略。`fast` 可以使用紧凑 Skeleton，但仍不得把未运行代码描述为可运行。

## 5. Foundational Guidance Is Default

Deep Dive 继续 opt-in；Foundational Guidance 默认提供。novice / transfer 完成 Survey 后必须给 Recommended Default Path：

- 有明确先后顺序与前置理由；
- 每一课指向真实 Note（存在时）和 Prototype 阅读位置；
- 写清应该理解什么、暂时忽略什么和下一步；
- 不复制 Note 教程正文，不维护机器掌握状态。

人类可读路线位于：

```text
topics/<topic-id>/LEARNING_PATH.md
```

职责分离：

```text
OVERVIEW.md       = 这个领域长什么样
LEARNING_PATH.md  = 我应该按什么顺序学
notes/*.md        = 一个知识怎样重新学懂
state.json        = 机器下一步做什么
```

Learning Path 是 Living Navigation。新增 Concept、真实前置变化、用户跳过或 Deferred 时只更新受影响 Stage；不得每轮重写整篇。旧 Topic 的迁移只登记 `learning_path_path: null`，以后实际恢复该 Topic 时基于真实 state / Notes / Overview / Prototype Lazy Build。

用户说“继续”时，Hub 读取入口时锁定的 Topic、`state.next_action` 与 `LEARNING_PATH.md`：有推荐 lesson 时直接路由 `learn-explain`；Practice gate 可直接路由 Practice；due Review 可以提示但不强行覆盖“继续学习”。只有存在真实有价值的分叉才重新询问选择。用户始终可以覆盖默认路线。

## 6. Survey Exposure Is Not Mastery

机器字段可以继续使用 `exposure: seen` 与 `learning_status: seen`，但所有用户可读输出必须显示为“仅在 Survey / 地图中见过，尚未正式学习”。

```text
seen in survey / mapped → 只见过地图
working                 → 完成一次有效 Explain，基本理解
practice evidence       → 已有真实 Practice 证据
strong                  → 有稳定 Practice / Review 证据
```

START 不得仅因 Preload、Prototype 或 Walkthrough 提升为 working / strong。

## 7. Progressive Tutorial Quality Gate

Part B — Detailed Learning 的正式定义是 **Progressive Tutorial Artifact**。Explain 在把本轮 Scope 标为完整前必须同时检查自足性和阅读性：

> 如果用户两周后忘记聊天，只打开这篇 Note，是否知道从哪里开始，并能从本轮实际前置水平重新建立理解？

### First Screen Rule

Concept Tutorial 的默认入口应让用户约 30 秒内知道：

```text
这个知识解决什么问题
→ 今天只学哪 2～4 件事
→ 学完能做什么
→ 哪些内容暂时不用学
```

第一屏不放大代码块、大 API 列表、8～10 个“必须记住”或 Advanced edge cases。Quick Review 仍可保留为机器兼容的 Part A，但第一次重新学习的明确入口必须指向 Tutorial Entry / Core，而不是要求先读高压缩 Part A。

### Reading Layers 与 Stop Point

同一篇 Tutorial 用语义等价的三层控制阅读负担，不要求机械使用固定标题：

```text
Core（约 5～10 分钟）
  为什么存在、最小模型、一个小例子、紧邻结果、如何选择
  读完即可继续下一 Concept

Common（按需）
  日常高频变化和常用组合

Advanced / Edge Cases（以后再看）
  精确 contract、legacy、极端边界、内部实现、性能或面试深挖
```

层级是阅读顺序，不是 priority 标签堆叠。Core 末尾必须给 Stop Point，明确用户已经掌握什么就可以停止；Advanced 不得成为 Core 的强制前置。

### Progressive Code 与认知节奏

Core 的每个教学步骤默认采用自然的认知顺序：

```text
Problem
→ 人话模型
→ Minimal Example
→ Explain
→ Result
→ Remember
→ Next Idea
```

一个步骤只引入一个新的主要认知。应用型技术优先从场景和人的脑内模型开始，不以 interface / API 定义作为第一次理解。结果紧跟对应小片段，不把输出和解释推迟到几十行之后。

教学代码块通常约 3～12 行，只服务当前认知点。超过约 15～20 行必须先判断能否拆成递进片段、只展示关键 diff，或改为完整 Prototype 路径。主 Tutorial 只展示当前推荐写法；等价语法、匿名类或 legacy 写法进入 Advanced / Alternative Syntax。完整 runnable implementation 默认留在 `prototype/`，Tutorial 在用户打开前先给阅读顺序和路径，而不是复制整个文件。只有用户明确要求完整代码进入 Note 时才大段嵌入。

Progressive 不等于 Interactive micro-course。Explain 可以一次连续交付 Step 1 → Step 2 → Step 3，不在每个小代码块后等待用户回答；用户主动表示不懂时才调整当前 Scope。

### Deferred Information

在 Tutorial Entry 或关键 Level 边界，用一次清楚的“现在需要理解 / 暂时不用理解”管理注意力，不在每个小节重复模板。Advanced 知识仍保留在同一 Note，完整性来自分层、渐进和可继续查找，而不是删掉关键因果、示例、过程、结果、错误或前后关系。

### Self-Sufficiency Content

适用时，Part B 形成因果链 + 示例 + 过程 + 边界：

```text
必要前置
→ 原问题与没有它会怎样
→ 核心概念
→ 一个最小例子，并逐次增加一个变化
→ 一步一步发生什么
→ 真实运行结果为什么如此
→ 如何按顺序阅读代码
→ 常见错误 / 反例
→ 与前后知识的关系
→ 实际项目何时使用
```

不要求机械创建十个标题；但缺失前置、因果、示例、过程、结果解释或适用反例时，不能把 Tutorial 收尾为完整。补足缺口时复用本轮已核验内容，不重新启动完整 Source Research，不扩张 Scope。

代码 Concept 必须在要求打开 Prototype 之前明确阅读顺序。真实运行结果应紧跟相关小例子；完整输出很长时只保留与当前步骤有关的片段和解释。Note 只保存真正有效的教学路径，不复制“解释 A → 不懂 → 解释 B → 不懂”的聊天日志。

## 8. Evidence and Teaching Sources

仍使用同一个 Topic Source Registry。可选 `roles` 只表达 Source 在当前学习系统中的用途：

```json
"roles": ["evidence", "teaching"]
```

- `evidence`：约束 API、版本、参数与事实，优先官方 API / Reference / Release / Migration / GitHub；
- `teaching`：帮助判断哪个概念先讲、最小示例是什么、怎样逐步增加代码、哪些信息应后置，以及哪种解释对当前前置水平更自然；优先官方 Tutorial / Guide / How-to、维护者教程和少量高质量教学资料。

Source 可同时承担两种角色。Teaching Source 不降低事实标准；与官方 evidence 冲突时按 Source Grounding Contract 处理。只学习其 pedagogy、ordering 与 example strategy，不复制第三方 Tutorial 正文、页面结构、特定措辞或示例。一个 Scope 通常只需 1～3 个高价值 Evidence Sources 与 0～2 个 Teaching Sources；官方 Tutorial 已足够时不为数量追加博客。

## 9. Speed and Boundaries

Guided 表示 Detail With Direction，不表示 Maximum Detail。Progressive 表示连续的小认知步长，不表示每步等待用户。

- Primer 只补最低阅读基础；
- Preload 只讲新技术核心词；
- Prototype 一次完成；
- Walkthrough 只走 5～10 个核心站点；
- 完整 Tutorial 留给默认第一 Concept 的下一次 Explain；
- Tutorial 的 Core 学会即可停止；Common 按需，Advanced 后置；
- Tutorial 小代码帮助理解，完整 runnable code 留在 Prototype；
- START 到 Path 后停止，用户说“继续”才进入第一课；
- FAST 保留 Map、Triage 与 Decision-Ready Options；
- 不新增 Skill、UI、数据库、向量数据库或 Git Learning Sync。
