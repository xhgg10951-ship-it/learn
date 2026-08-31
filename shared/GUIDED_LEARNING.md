# V0.6.5-alpha Lesson Cohesion & Dialogue-First Guided Learning Contract

本协议完整保留 V0.6.4.3 Problem-first Narrative、V0.6.4.2 Adaptive Teaching Artifact 与此前的 Guided Learning / Progressive Tutorial。本版修正新的真人失败：聊天只交付压缩导航，Note synthesis 却第一次完成主要教学。Tutorial Self-Sufficiency 继续成立，并增加对称条件：Dialogue 当前即可完成学习，Note 在聊天消失后仍可完成重学。

> Teach in the Conversation. Persist What Was Actually Taught.

> Use the Best Teaching Surface.

> Self-Sufficient does not mean all information must appear at once.

> Complete does not mean readable.

> Runnable does not mean complete.

> Grow, don't dump.

> Artifact size does not define cognitive scope.

> Teach the learner, not the schema.

```text
Prerequisite Assessment
→ Teaching Strategy
→ Cognitive Scope Budget
→ Teaching Surface Selection
→ Teaching Artifact Selection
→ Prerequisite Primer
→ Conceptual Preload
→ Smallest Useful Learning Artifact
→ Runtime Verification（有 runnable claim 时）
→ Artifact-adapted Walkthrough
→ Knowledge Map
→ Recommended Default Path
→ 用户只需说“继续”
```

Teaching Surface Selection 与 Artifact Selection 必须发生在 Prototype generation 之前。START 在适配型 Walkthrough 与 Default Path 后停止，不自动为每个 Map Concept 搜资源或把所有 Concept 教完。正式 Tutorial 由后续 Explain 完成；`learn-start` 与 `learn-explain` 共享本协议，不新增任何 Skill。

## 1. Teaching Strategy Is Scope-Local

系统为当前 Survey 或 Concept Scope 选择教学策略，不给用户贴永久人格标签，也不每轮展示模式菜单；不要求用户反复选模式。

| mode | 使用条件 | 默认行为 |
|---|---|---|
| `novice` | 第一次接触、明确无基础、持久 evidence 缺少必要前置，或已表现为无法自主阅读当前载体 | Foundation Primer + Artifact-adapted Walkthrough + 默认路线 |
| `transfer` | 已掌握相近技术，但当前技术有新的语法、概念或容易误迁移的差异 | Transfer Primer；主动讲相同点、差异与误迁移边界 |
| `fast` | 明确要求快速跑通、已有本 Topic 基础、持久 evidence 支持前置，或明确不要教程 | 最小术语补丁 + 最小合适载体 + 紧凑 Map / Decision-Ready Options；不因 fast 强制完整 Prototype |

优先依据：`.learn` 中的真实 Concept / Practice / Review evidence → 当前对话已表达的基础 → 相近技术知识 → 最多一个真正改变教学方案的短问题。不得连续进行资格考试。

`prerequisite_distance` 只用于选择当前教学策略：

- `small`：已有足够基础，只补当前教学载体必需词汇；
- `medium`：有相近基础，使用 Transfer Primer；
- `large`：缺少阅读当前教学载体的最低模型，使用 Foundation Primer。

同一 Topic 的不同 Concept 可以使用不同 mode。state 只保存最近一次 Scope 的教学策略，不能把它解释成永久用户画像。

## 2. Primer and Preload Have Different Jobs

Prerequisite Primer 回答“读接下来的教学载体前最低需要知道什么”。它只补当前 Example、Diagram 或 Prototype 中实际出现且无法跳过的语法、对象或背景，通常 1～5 点；不扩张成另一门课程。

Conceptual Preload 回答“当前新技术本身有哪些核心角色，它们怎样连接”。它继续保持一次性交付、4～8 个核心词和紧凑关系图。

```text
Primer: Python function / dict / TypedDict 的最低阅读入口
Preload: State / Node / Edge / Routing
```

Primer 不能提前讲当前核心链不需要的底层实现、性能细节或高级语法。

## 3. Cognitive Scope and Lesson Narrative

正式 Core 前，Start 的路线设计与 Explain 的当前 Lesson 都要内部列出 **New Cognitive Units**。每个 Unit 用一句“学前模型 → 学后模型”描述，不以标题数、字数或术语数代替判断。例如：

```text
CU1: TCP 会建立连接
  → 双方必须分别确认两个方向都能通信

CU2: 知道要双向确认
  → 三次消息恰好补齐双方缺少的确认

CU3: 知道三次过程
  → 能解释为什么两次仍少一个方向的确认
```

**One Cognitive Change 控制 Step size，不直接控制 Lesson size。** Core Lesson 可以连续承载多个互相依赖的 Cognitive Units，只要它们共同回答一个 Main Question 并形成同一个 Target Capability。Step 仍一次只改变一个主要模型，但 Step 1 → Step 2 → Step 3 可以在同一 Lesson 连续交付，不为每个 Step 等用户回复“继续”。

Lesson、Concept 与 Step 是三个层次：

```text
Knowledge Map / Concept → 优化可定位、可复习、可连接
Lesson                  → 优化一次学习获得完整能力
Cognitive Step          → 优化单次认知负荷
```

一个 Lesson 可以串联多个细粒度 Concept；One Concept → One Living Note 仍保持，Lesson 合并不触发 Note 文件合并。反过来，若 beginner / transfer Scope 同时出现多个回答不同能力问题、可独立后置的模型，必须分 Lesson，或放入 Common / Interview / Advanced。不得因为它们同属一个 Topic 就塞进同一 Lesson。

### Lesson Cohesion Pass

Start 生成路线或 Explain 启动前，对相邻计划 Lesson A / B 做一次轻量检查：

1. 是否回答同一个 Main Question？
2. B 是否是 A 的必要结果或直接能力后果？
3. 只完成 A 时，是否会让用户误以为能力已形成，但答案仍缺关键一半？
4. 合并后是否仍能保持清晰的 One Cognitive Change Steps，而不是知识倾倒？

若 Q1 = yes，Q2 或 Q3 = yes，且 Q4 = yes，则合并。若 Target Capability 不同，即使都属于同一 Concept family 也保持独立。**Necessary Consequence Stays in the Same Lesson；Same Topic ≠ Same Lesson。**

每个 Core Lesson 内部至少明确：

```text
Main Question
Target Capability
Required Cognitive Units
Optional / Deferred Units
```

Target Capability 是用户完成本课后能做出的解释、判断或操作，不是术语清单。Core / Optional 必须相对当前用户 Target 判断；Optional 表示对本次首次能力闭环非必需，不表示价值低或永久降级。

第一次学习使用 **Problem Before Taxonomy** 与 **Summary After Understanding**：

```text
真实问题 / 场景
→ 当前已有模型
→ 它在哪里不够用
→ 一个主要认知变化
→ Smallest Useful Learning Artifact
→ Result
→ Remember
→ Next Necessary Change（只有确有必要时重复）
→ Minimum Usable Mental Model
→ Stop
→ Summary / Comparison
→ Optional Common / Interview / Advanced
```

这是一条 Tutorial Narrative Contract，不是固定 heading 模板。自然标题如“为什么第一次回复还不够？”已经同时承担 Problem、Why 与 New Idea 时，不再机械添加 `Problem:`、`Model:`、`Result:`。Teaching Source 应帮助判断常见入口、旧模型断点、最小例子与应该后置的负担，而不是提供可复制的第三方目录。

存在真实 transfer evidence 时，Concept 开头优先用 1～3 段建立 **Learning Bridge**：Known Model → Bridge → New Model。Bridge 只能来自 `.learn` evidence、用户明确表达或已验证相近 Concept；无 evidence 时直接从当前问题开始，不强造类比。实际教学中证明有效的 Bridge 可以提炼进 canonical Tutorial。

Minimum Usable Mental Model 的 Stop Gate 必须同时回答：

1. 它解决什么真实问题；
2. 一句准确但简单的人话模型；
3. 最核心机制怎样工作；
4. 哪个最小案例、图或场景证明了机制；
5. 什么时候会使用；
6. 与一个最容易混淆的相邻概念怎样区分。

在这六项之外还必须通过 **Capability Closure Gate**：Main Question 已完整回答；Target Capability 已形成；Required Cognitive Units 已全部在 Dialogue 中交付；下一 Cognitive Step 不再是当前答案不可缺少的直接后果。任一项不满足时不得 Stop，也不得把缺失部分变成下一次强制“继续”。

`selected_depth: interview / deep` 只扩大 Stop 之后的可选覆盖层，不自动增加 Core Cognitive Units。Interview depth 不等于 Interview dump。

## 4. Teaching Surface Selection

Teaching Surface 回答“这段知识最适合在哪里形成理解”；Artifact 回答“AI 需要用什么最小载体解释”。两者不同，且都只是当前 Scope 的轻量决策：

| Surface | 适用条件 | Tutor 必须做什么 |
|---|---|---|
| **AI-native Teaching** | 单 API、局部机制、小 Concept；外部导航成本高于收益 | 在 Dialogue 中直接完整教学；不为能搜索而搜索 |
| **Official-doc Guided** | 行为快速变化，且官方 Tutorial / Guide 与当前版本高度相关 | Before Reading 补前置；圈定窄章节；明确 Focus / Ignore；读后继续解释 |
| **Article-guided** | 一篇高质量教程明显比临时 Markdown 更适合当前 learner / scope | 说明 why、只读哪里、带什么问题、跳过什么；回来补洞并重构模型 |
| **Video-guided** | 动画、空间变化或时序明显优于静态文字 | 说明目的、可靠范围或不声称时间戳、观察目标、Deferred 与 After step |
| **Interactive / Runnable** | 动手观察状态、输出或行为是最低成本的理解方式 | 给运行入口、观察点、预期结果和回来后的解释；不吞并 Practice |
| **Mixed Resource** | AI 模型、外部视觉或官方事实需要组合 | 每个表面只承担明确职责，AI 串起完整教学 |

选择不是搜索排名。内部比较：

```text
Resource Teaching Gain
vs Navigation Cost
vs Time Cost
vs Freshness
vs Learner Fit
vs Visual Advantage
```

简单 Concept 默认 AI-native。普通 Explain 搜索预算为 0～1 个主资源；复杂 Concept 只快速比较少量候选。1～2 次检索仍没有明显教学收益时回到 AI-native，不做 Deep Research。快速变化技术优先 current official resource；稳定 CS Concept 可以使用经典高质量资源，发布日期不是唯一标准。

### Guided Resource Contract

Guided Resource 不能只给链接。一次默认选择 1 个 primary，必要时再给 1 个 supplementary，并在用户可见对话中完成：

```text
Why this resource
→ Before：最低前置 / 当前问题
→ Read / Watch / Run：窄范围
→ Focus：只观察什么
→ Ignore / Deferred：暂时不学什么
→ Carry Questions：带着什么问题
→ After：AI 继续解释、补洞、连接和形成 MUM
```

无法可靠确认视频内容时不伪造时间戳，优先可验证的文字资源。用户说“不想看外部资源，直接教我”时无摩擦切换 AI-native，不把资源设为完成当前学习的阻塞条件。外部资源是 Teaching Input：不自动成为事实 Evidence，不替代 `.learn` Core，也不允许 Note 只留下“去看链接”。不下载或保存完整视频、字幕、博客、课程 PDF，不做 OCR / ASR / embedding 或资源推荐平台。

## 5. Adaptive Teaching Artifact

### Artifact Before Architecture

`learn-start` 在进入代码或教学载体前、`learn-explain` 在开始 Concept Tutorial 前，都必须内部判断：当前 Scope 最小需要什么载体才能被理解？先选 Artifact Strategy，再决定是否需要项目、目录、组件或完整实现。它不是用户菜单；只有缺失选择会实质改变结果时才提问。

选择结果形成当前 **Minimal Learning Surface**：足以建立地图或教懂当前 Concept 的最小模型、Example、结果与必要上下文。它可以是一组 small examples，也可以完全没有 durable Prototype。

| Artifact | 最适用 Scope | 默认形态 | 不应做什么 |
|---|---|---|---|
| **Micro Example** | 单个接口、方法、API、语法点或局部机制 | 通常 3～15 行核心代码，可带必要 import / setup；只证明一个行为 | 为完整感增加 DTO、service、controller、额外 API 或业务流程 |
| **Incremental Example** | 必须观察行为怎样逐步增加才能理解的知识 | `Base → + one meaningful change → Result → next requirement` | 先给最终版本，再按目录倒推拆解 |
| **Complete Prototype** | Framework、System、Project 或 Integration 本身是学习目标 | 多组件真实组合、可运行、可供后续 Practice / Integration 复用 | 用来教一个 5～15 行即可自足的单 Concept |
| **Diagram / Table / Analogy** | 机制、关系、流程或对比先于代码才容易理解 | 模型 / 图 / 表 / 场景，必要时再加 tiny code | 为满足“Prototype”强造无意义项目 |
| **Mixed** | Scope 同时包含概念模型、少量代码和集成 | Architecture Preview → Micro / Incremental → 必要时 Complete Prototype | 一开始倾倒最终架构和全部代码 |

选择标准是理解当前 Scope 的最小充分性，不是 Topic 名称，也不是“技术学习就应该有项目”。典型映射：Comparable / Comparator → Micro / Incremental；LangGraph 初学 → Mixed，逐步长成 Complete Graph；JVM Stack / Heap → Diagram / Table + 必要 tiny example；RAG 最小链 → Complete Prototype。

### Teaching Example 与 Durable Prototype

| | Teaching Example | Durable Prototype |
|---|---|---|
| 目标 | 教懂当前知识 | 展示多个组件真实组合并长期复用 |
| 特征 | 小、单一、无关代码少、可渐进、可只服务一轮 Explain | 完整、可运行、有长期参考价值，可被 Practice / Integration reuse |
| 生命周期 | 默认可 ephemeral | 保存到 `.learn` 的稳定相对路径 |

Teaching Example 只有在以下任一条件真实成立时才允许 **ephemeral → durable**：后续 Practice 会复用；多个 Concept 共同依赖；它是完整 Integration Prototype；用户明确要求保留；对未来重学明显有价值。否则允许使用系统临时目录完成 `compile / run / import / execute`，把必要代码、命令、真实输出与解释提炼进 Note，然后不保留源文件。

Ephemeral Example 不进入 `.learn` 的 durable artifact 目录，不把临时路径写入 `state.json`，也不新增 `teaching_artifact` 字段。没有 Durable Prototype 时，`survey.prototype_status` 使用 `not_applicable`、`prototype_path` 保持 `null` / 缺失；这不表示 Survey 未完成。

### Grow, Don't Dump

Incremental Example 使用：

```text
Base
→ 新需求 / 问题出现 / 旧方案不足
→ + one meaningful change
→ Result
→ 下一真实变化
```

每次只让一个主要新 API / 机制出现，即 **One Requirement → One New Idea**。新知识不能由“顺便再讲一个常用 API”引出。可以在一轮里连续完成多个 Step，不在每个代码块后等待用户。

Comparable / Comparator 的 Core Gold Flow 是：

```text
商品默认按价格
→ Comparable
→ 已能默认排序
→ 新需求：当前页面临时按名称
→ Comparator
→ 默认规则 vs 临时 / 外部规则怎样选
→ Stop Point
```

`reversed`、`thenComparing`、null handling、TreeSet / TreeMap、一致性、anonymous form 与 overflow 默认进入 Common / Advanced / Follow-up，不因 `selected_depth: interview` 进入第一次认知主线。

## 6. Runnable Does Not Mean Complete

Artifact 创建不等于教学；可运行也不等于必须成为 Complete Prototype。交付任何 runnable claim 前，在环境允许时必须执行最小 runtime verification：import、compile、运行最小核心路径或直接相关测试。Micro / Incremental Example 与 Complete Prototype 使用相同的真实性门槛，但不同的持久化门槛。

```text
Source Grounding   = 文档说明当前 API / 行为应该怎样
Runtime Verification = 当前安装版本与真实环境能否这样运行
```

快速变化框架应同时记录已安装版本。文档与 runtime 不一致时说明版本差异。缺少依赖、网络、凭据、执行权限或合适环境时写 `runtime verification unavailable`，不得声称 verified working。

Runtime Verification 记录“运行了什么、结果是什么、何时核验”；它不自动产生 durable source path。临时 Example 的源码可以在验证后清理，只把长期有教学价值的片段与结果写入 Note。若 Integration Artifact 被保存，才记录真实存在的 `prototype_path`。

## 7. Artifact-adapted Walkthrough

`novice` / `transfer` 的载体准备并按需运行后，Walkthrough 必须服从所选 Artifact：

- **Micro Example / Diagram / Table / Analogy**：使用 Learning Example / Concept Walkthrough，直接在当前教学中说明模型、关键片段与结果；没有 Durable Prototype 时不生成假的文件 Walkthrough。
- **Incremental Example / Prototype**：优先说明 Step 1 增加了什么、哪项新需求使 Step 2 必要、每步结果如何变化、最后是否以及为何组合；不用行号导航代替因果。
- **Complete Prototype**：按数据流和执行顺序选择 5～10 个真正控制核心链的组件或位置站点。
- **Mixed**：先走概念模型，再走增长步骤；只有最终 Integration 需要时才进入 Prototype 站点。

Complete Prototype 的每站必须让用户知道：

```text
Read / 看哪里
→ 先看什么
→ 这段在做什么
→ 为什么需要
→ 与前后数据流怎样连接
→ Understand / 现在必须理解什么
→ Ignore for now / 暂时不用理解什么
```

每站尽量短，只保留 `看哪里 / 看什么 → 一句理解 → 为什么 → 暂时忽略`。可以给一个 mental check：`看完后你应该能回答……`。它只是引导；系统不等待、不评分、不更新 confidence、不切换到 Review，并直接继续下一站。用户主动说当前站不懂时才补讲。需要详细教学时指向对应 Concept Tutorial；Walkthrough 不成为第二篇长教程。

Walkthrough 不是逐行注释。imports、空行、普通样板和不控制核心链的 API 调用应省略。`fast` 可以使用紧凑 Skeleton / Example walkthrough，但仍不得把未运行代码描述为可运行。

## 8. Foundational Guidance Is Default

Deep Dive 继续 opt-in；Foundational Guidance 默认提供。novice / transfer 完成 Survey 后必须给 Recommended Default Path：

- 有明确先后顺序与前置理由；
- 每一课指向真实 Note（存在时），并给出轻量 `教学载体` hint；只有存在且确有必要时才给 Example / Prototype 阅读位置；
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

Learning Path 是 Living Navigation。Artifact hint 只用于人类导航，不是新的机器 Truth Source，也不进入 state。新增 Concept、真实前置变化、Artifact Strategy 实质变化、用户跳过或 Deferred 时只更新受影响 Stage；不得每轮重写整篇。旧 Topic 的迁移只登记 `learning_path_path: null`，以后实际恢复该 Topic 时基于真实 state / Notes / Overview / durable artifacts / Sources Lazy Build。

用户说“继续”时，Hub 读取入口时锁定的 Topic、`state.next_action` 与 `LEARNING_PATH.md`：有推荐 lesson 时直接路由 `learn-explain`；Practice gate 可直接路由 Practice；due Review 可以提示但不强行覆盖“继续学习”。只有存在真实有价值的分叉才重新询问选择。用户始终可以覆盖默认路线。

## 9. Delivery Is Not Mastery

机器兼容字段继续使用 `exposure / learning_status`，但所有用户可读输出必须按 evidence 分层：

```text
seen in survey / mapped              → 只见过地图
teaching_delivery: delivered         → 已教学，理解未验证
understanding: demonstrated          → 有可观察理解证据
practice: verified / review validated → 已验证掌握
legacy working without evidence      → 旧状态未分层，不声称掌握
```

START 不得仅因 Preload、Example、Prototype 或 Walkthrough 提升为 working / strong。Explain delivery 不能提升 confidence 到 medium/high，也不能生成 human validation；用户只说“继续”不构成理解证据。

## 10. Dialogue-First and Progressive Tutorial Quality Gates

### Dialogue Core Contract

Explain 的 Primary Output 是 **User Understanding Opportunity**；Persistent Note 是 durable secondary output。聊天必须先连续完成当前 Scope 的 Core Teaching，不能只输出目录、核心结论或“详情见 Note”。推荐逻辑为：

```text
Position
→ Main Question / Problem
→ Learning Bridge（有 evidence 才使用）
→ Human Model
→ Cognitive Change 1
→ Teaching Surface + Artifact / Example / Diagram / Guided Resource
→ Explanation + Result
→ Next Necessary Change（按需重复）
→ Minimum Usable Mental Model
→ Natural Stop
```

Guided Resource 只是链中的一个 teaching surface；资源使用前后的 AI 教学共同构成 Dialogue Core。Common / Interview / Advanced 若本轮没有真实教学，只能作为 Deferred navigation，不能在屏幕后自动生成完整正文。

### Conversation Sufficiency Gate

进入 Note persistence 前必须检查：

> 如果这一轮完全不生成 Note，用户是否已经在聊天里获得一节完整的 Core Tutorial？

至少确认 Main Problem、Main Question、Target Capability、适用时的 Bridge、Human Model、每个 Required Cognitive Unit、教学载体或 guided resource、Explanation、Result / Consequence、Minimum Usable Mental Model、Capability Closure 与 Natural Stop 都已用户可见。若主要教学仍只存在于“准备写入的 Note”，或 Stop 时能力尚缺必要后果，Gate FAIL；不能写 `teaching_delivery: delivered`，也不能把 Tutorial 描述为已完成。

### Cognitive Parity Gate / No Off-Screen Core

在本轮 Explain 生命周期内维护轻量集合，不持久化 transcript：

```text
delivered_cognitive_units = {CU1, CU2, ...}
persisted_core_cognitive_units = {CU1, CU2, ...}

required: persisted_core_cognitive_units ⊆ delivered_cognitive_units
```

每个计划进入 Note Core 的 Major CU 都必须内部确认 `dialogue_delivered = true`。Dialogue 可以比 Note 丰富，含临时类比、第二解释、失败例子、个性化连接与 Debug；Note 只提炼有效且值得重学的版本。禁止用文本相同、聊天 ID、transcript、prompt、Share Link 或 conversation history 冒充语义 traceability。

### Persistence Fidelity / No New Core During Persistence

Persistence 只允许 `Synthesize → Organize → Compress → Clarify wording → Cite`。禁止 `Discover → Expand Core Scope → Add New Major Concept → Perform New Deep Dive`。Source retrieval 首先服务 Dialogue teaching；查到但未进入 Dialogue Core 的事实不能因为“更完整”自动进入 Note Core。

写 Note 时若发现缺少一个 Major CU：

1. 不静默写入 Core；
2. 优先放入 Deferred；
3. 若它确实是 MUM 必需，最多回到用户可见 Dialogue 做一次短 missing-core patch，再重新检查 Sufficiency / Parity；
4. 补一次仍无法成立则把 persistence / structural status 如实标为 blocked / incomplete，避免无限循环。

Note 应保留本轮真正有效的因果路径，而不是为 taxonomy 整齐重排成定义清单。Note write / merge / verify 失败不抹掉已完成 Dialogue：如实报告 persistence blocked，不写成功状态，也不要求用户重学一遍。

Part B responsibility 的正式定义是 **Learner-First Narrative Tutorial**。Explain 在把本轮结构标为 passed 前必须同时检查自足性候选、载体最小性、认知负荷和 learner surface；AI 不能把该检查写成 human validation：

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

### Reading Layers、Minimum Usable Mental Model 与 Stop Point

同一篇 Tutorial 用语义等价的三层控制阅读负担，不要求机械使用固定标题：

```text
Core（约 5～10 分钟）
  为什么存在、Minimum Usable Mental Model、一个最小载体、紧邻结果、如何选择
  读完即可继续下一 Concept

Common（按需）
  日常高频变化和常用组合

Advanced / Edge Cases（以后再看）
  精确 contract、legacy、极端边界、内部实现、性能或面试深挖
```

层级是阅读顺序，不是 priority 标签堆叠。Core 的完成标准是 **Minimum Usable Mental Model**：用户理解为什么存在、能区分关键选择、会使用一个最小例子，并能判断当前场景；不是“这个 Concept 有哪些重要知识都讲过”。Core 末尾必须给 Stop Point，明确用户已经掌握什么就可以停止；Advanced 不得成为 Core 的强制前置。

**Depth ≠ Core Size**。`selected_depth: interview / deep` 可以使 Common、Interview Extension 或 Advanced 更系统，但不能自动把边界条件、容器差异、内部机制、性能或全部面试点塞进第一次认知主线。Core 只因 Minimum Usable Mental Model 的真实前置而扩大。

### Progressive Code 与认知节奏

Core 的每个教学步骤默认采用自然的认知顺序：

```text
Scenario
→ 当前问题
→ 人话模型
→ Smallest Useful Learning Artifact
→ 最小解法 / Explain
→ Result
→ Remember
→ 新需求或旧方案不足
→ One New Idea
```

一个步骤只引入一个新的主要认知，而且在它出现前必须有新需求、问题或旧方案不足。应用型技术优先从场景和人的脑内模型开始，不以 interface / API 定义作为第一次理解，也不按 API 目录顺序机械推进。结果紧跟对应小片段，不把输出和解释推迟到几十行之后。

教学代码块通常约 3～12 行，只服务当前认知点。超过约 15～20 行必须先判断能否拆成递进片段或只展示关键 diff；不能因为代码可运行就改为完整 Prototype。主 Tutorial 只展示当前推荐写法；等价语法、匿名类或 legacy 写法进入 Advanced / Alternative Syntax。只有 Integration Matters 或用户明确要求完整代码时才保存 / 指向完整 runnable implementation，并说明理由。

Progressive 不等于 Interactive micro-course。Explain 可以一次连续交付 Step 1 → Step 2 → Step 3，不在每个小代码块后等待用户回答；用户主动表示不懂时才调整当前 Scope。

### Core Route and Optional Deepening

Learning Path 默认先走当前 Target 的 Core Route。Core Lesson 完成后，`state.next_action` 指向下一 Core Lesson；Optional Deepening 不得插入其中。只有用户明确要求、当前目标本来需要、Practice / Review 暴露必要缺口，或 Core 全部完成后用户主动选择时，Optional 才成为下一教学动作。

Core 全部完成时先告诉用户“当前核心路线已完成”，再提供推荐下一 Topic 或少量 Optional Deepening。此时“继续”不能被解释为遍历 Knowledge Map 中所有尚未教学的 Concept。评价路线节奏使用 **Time / Interaction to Capability**，不追求固定 Lesson 数量。

### Deferred Information

在 Tutorial Entry 或关键 Level 边界，用一次清楚的“现在需要理解 / 暂时不用理解”管理注意力，不在每个小节重复模板。Advanced 知识仍保留在同一 Note，或以短 `按需继续 / Follow-up Cards` 导航到将来展开的需求；完整性来自分层、渐进和可继续查找，而不是删掉关键因果、示例、过程、结果、错误或前后关系。

Core 后允许短 Follow-up Cards，例如“想倒序 → `reversed`”“想多字段 → `thenComparing`”“数据可能为 null → null handling”。每张卡写清它解决的后续问题；默认不展开教程正文，也不把它们算作 Core 完成条件。

### Self-Sufficiency Content

适用时，Part B 形成因果链 + 示例 + 过程 + 边界：

```text
必要前置
→ 原问题与没有它会怎样
→ 核心概念
→ 一个最小教学载体，并由真实需求逐次增加一个变化
→ 一步一步发生什么
→ 真实运行结果为什么如此
→ 需要导航时如何按顺序阅读实际载体
→ 常见错误 / 反例
→ 与前后知识的关系
→ 实际项目何时使用
```

不要求机械创建十个标题；不同 Artifact 也不强制代码、文件导航或完整 Prototype。适用时缺失前置、因果、最小载体、过程、结果解释或反例，不能把 Tutorial 收尾为完整。补足缺口时复用本轮已核验内容，不重新启动完整 Source Research，不扩张 Scope。

代码 Concept 的 Core 应先局部讲懂；只有允许发生 Prototype Navigation 的情况，才在打开文件前明确阅读顺序。真实运行结果应紧跟相关小例子；完整输出很长时只保留与当前步骤有关的片段和解释。Note 只保存真正有效的教学路径，不复制“解释 A → 不懂 → 解释 B → 不懂”的聊天日志。

### Tutorial Gate 与 Navigation Tax Gate

Explain 把 Scope 标为完整前，除既有自足性与阅读性检查外，必须回答：

1. 是否有代码、setup、组件或上下文只为了让 Demo 完整，却不帮助理解当前 Scope？有则从 Tutorial 主线删除。
2. 用户只读 Note Core，是否必须打开另一个文件、找行号、上下跳转或过滤大段无关代码才能建立 Minimum Usable Mental Model？

若第 2 项为“是”，且不满足以下任一例外，**Navigation Tax Gate FAIL**：Integration 本身是学习目标；当前 Concept 的意义依赖真实系统上下文；用户明确要求结合项目；Practice / Debug 需要真实代码。失败时应把必要小片段、模型和结果移入 Core；Prototype 仅作为 Optional Deep Context。即使有 Prototype，Core 也不得只写“打开某文件第几行”。

## 11. Evidence and Teaching Sources

仍使用同一个 Topic Source Registry。可选 `roles` 只表达 Source 在当前学习系统中的用途：

```json
"roles": ["evidence", "teaching"]
```

- `evidence`：约束 API、版本、参数与事实，优先官方 API / Reference / Release / Migration / GitHub；
- `teaching`：帮助判断当前 Scope 更适合哪种 Teaching Surface 与 Micro / Incremental / Complete / Diagram / Mixed Artifact，哪个概念先讲、example size、怎样由问题驱动逐步增加、Stop Point 与哪些信息应后置；优先官方 Tutorial / Guide / How-to、维护者教程和少量高质量教学资料。

Source 可同时承担两种角色。Teaching Resource 不降低事实标准，也不因 `role = teaching` 自动成为关键 claim 的 evidence；与官方 evidence 冲突时按 Source Grounding Contract 处理。只学习其 pedagogy、ordering 与 example strategy，不复制第三方 Tutorial 正文、页面结构、特定措辞或示例。一个 Scope 通常只需 1～3 个高价值 Evidence Sources 与 0～1 个 primary Teaching Resource，必要时加 1 个 supplementary；官方 Tutorial 已足够时不为数量追加博客。

Registry 可在现有 Source record 中轻量保存 `creator`、`selected_scope`、`recommended_segment` 与 `reason`；它们是可选 metadata，不建立 Media Database。Note 可在末尾增加自然标题 `## 想深入时`，只保留本轮真正使用过或确认高价值的少量资源；Core 不能依赖这些链接。Resource `changed / unavailable / superseded` 时保留已形成的核心 Note，下次深入重新选择。

## 12. Speed and Boundaries

Guided 表示 Detail With Direction，不表示 Maximum Detail。Progressive 表示连续的小认知步长，不表示每步等待用户。

- Primer 只补最低阅读基础；
- Preload 只讲新技术核心词；
- Artifact Selection 自动完成，不让用户先填策略菜单；
- Micro / Diagram 可以直接教学，不先生成 Complete Prototype；
- Incremental Build 可以一次连续长成，不在每步等待；最终是否合成 Prototype 取决于 Integration Value；
- Complete Prototype 只在 Integration Matters 时一次完成；
- Walkthrough 与载体适配；只有 Complete Prototype 才默认走 5～10 个核心站点；
- 完整 Tutorial 留给默认第一 Concept 的下一次 Explain；
- Tutorial 的 Core 学会即可停止；Common 按需，Advanced 后置；
- Tutorial 小代码帮助理解；runtime-grounded 不等于 durable，完整 runnable code 只有值得长期复用时才留在 Prototype；
- START 到 Path 后停止，用户说“继续”才进入第一课；
- FAST 保留 Map、Triage 与 Decision-Ready Options；
- Practice 继续使用真实项目 / Prototype 并以实际操作为证据；Review 继续 no hints、evidence-based 且不考 API 拼写；Hub 继续只做导航，不增加 artifact dashboard；
- 不新增 Skill、UI、数据库、向量数据库、自动 push、scheduler 或教学重构；Git 只作为已完成学习结果的基础设施。
