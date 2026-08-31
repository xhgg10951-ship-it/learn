---
name: learn-start
description: Guide the first survey of a new or unfamiliar Topic through adaptive prerequisites, lightweight teaching-surface selection, a grounded Source set, the smallest useful runtime-checked artifact, a matching walkthrough, and a cohesive goal-relative V0.6.5-alpha Core Route with Optional Deepening. Use for first contact, quick start, overview, or a new Topic; do not use for an already selected deep dive, hands-on drill, review, or status lookup.
---

# Learn Start

建立完整 Topic 链的第一遍认知。目标是用当前 Scope 所需的最小教学载体，让用户尽快看见核心模型或完整连接；不沿途逐 Concept 授课，也不默认先造 Prototype。

开始前完整读取：

- [共享原则](../../../shared/PRINCIPLES.md)
- [Guided Learning Contract](../../../shared/GUIDED_LEARNING.md)
- [共享状态协议](../../../shared/STATE_SCHEMA.md)
- [Topic 索引与发现](../../../shared/INDEX_SCHEMA.md)
- [Topic Living Overview 协议](../../../shared/OVERVIEW_SCHEMA.md)
- [Learning Path 协议](../../../shared/LEARNING_PATH_SCHEMA.md)
- [Source Grounding Contract](../../../shared/SOURCE_GROUNDING.md)
- [Topic Source Registry 协议](../../../shared/SOURCE_SCHEMA.md)
- [Personal Learning Repository 协议](../../../shared/PERSONAL_REPOSITORY.md)

检测到 `0.5-alpha`～`V0.6.4.4.1-alpha`、缺失 index、legacy Topic 日志或用户明确要求迁移时，才完整读取 [迁移协议](../../../shared/MIGRATION.md)。`V0.6.5-alpha` 是当前 schema，不重复迁移。

## 数据发现、创建与稳定 Topic

按 Index 协议寻找 `.learn/`。需要迁移时在教学前运行 `migrate` 与双 `validate`；迁移不生成 Overview、Learning Path、Part B 或 Journal。

用户明确创建第一个 Topic但没有 local/parent/configured `.learn/` 时，不在当前项目静默创建长期包；先交给 `learn-hub` 明确初始化独立 Personal Learning Home。Project-local `.learn` 只有用户显式选择时才创建。调用 `learning_data.py time`，新 JSON 的所有系统时间使用 `$learn_time` token，不手写日期。

入口锁定稳定 topic slug：

- 不存在：安全创建 `state.json` 及当前确实需要的 `notes/`、`practice/`、`reviews/`、`sources/`，初始化空 Registry，并调用一次 `sync-index --activate <slug>`；只有选中 durable artifact 时才创建 `prototype/` 或其他长期载体目录；
- 存在且 Survey 未完成：从第一个未完成阶段恢复，不重建已完成的 durable artifact；
- 存在且 Survey 完成：缺 Overview / Learning Path 时基于持久证据 Lazy Backfill；然后恢复推荐路线或 FAST 选项，除非用户明确要求，不重跑既有 artifact。

本轮所有路径使用锁定 slug。另一会话切换 global `active_topic` 不改变当前 session target；收尾不再次强行激活。只有缺失信息会实质改变 Artifact Strategy 或 Primer 时问一个短问题；否则采用最小、可逆、明确说明的假设。先检查目录，保留现有文件，不覆盖用户内容。

## 自适应工作流

### 1. Target

一句话写出可观察结果，如“区分 Comparable 的默认顺序与 Comparator 的临时顺序”或“跑通包含 State、Node、Edge、Routing 的最小 Graph”。记录真实情境与必要约束，不展开长期课程，也不强迫非技术 Topic 使用项目/面试语义。

### 2. Prerequisite Assessment 与 Teaching Strategy

在教学前判断“理解当前 Scope 需要什么前置、现有 evidence 已经覆盖多少”。按顺序使用：

1. 当前 `.learn` 的 Concept、Note、Practice、Review evidence；
2. 本轮用户已表达的基础与第一次接触信号；
3. 可迁移的相近技术；
4. 只有答案会真正改变 Artifact Strategy / Primer 时，最多问一个短问题。

不要把 assessment 变成变量、函数、类、集合的连续考试。选择当前 Survey Scope 的策略：

- `novice` + `large`：缺少最低阅读模型，给 Foundation Primer 与完整 Guided Walkthrough；
- `transfer` + `medium`：已有相近技术，Primer 主动对照相同、差异与容易误迁移处；
- `fast` + `small`：明确要快、已有本 Topic evidence 或明确不要教程，保持紧凑。

Mode 只属于当前 Scope。记录选择依据和相近技术，但不把它描述成永久人格标签，也不把模式菜单抛给用户。

### 3. Source Verification

先锁定 Survey 核心链的窄 Scope，再检查当前 Topic Registry。复用 current Source；必要时只获取少量来源：通常 1～3 个 Evidence Sources；只有当前 Survey 核心链确实需要外部教学表面时再选 0～1 个 primary Teaching Resource，必要时 1 个 supplementary。不得为每一个 Map Concept 找博客或视频。

Evidence 约束 API、版本和行为；Teaching 帮助判断常见问题入口、初学者的第一个模型、认知负荷断点、最小例子、Deferred 边界与讲法。两者冲突时以 Grounding Contract 为准。START 不是完整研究任务，不能为了“全面”扫描整套文档，也不复制第三方教程结构。

实际读取过 Source 才以 `source_data.py register --checked --role evidence [--role teaching]` 登记真实 helper 时间；`--checked` 未显式指定 status 时必须得到 `current`。URL 与 local relative path 由 helper 规范化。Local Source 按需运行 `index` / `search`，URL Source 默认只保存 metadata，不声称离线已有全文。对用户只给一行结论、Source IDs、角色和关键定位。

没有足够 Source  时明确 `Current Sources do not support this claim`，将 Source Verification 记为 blocked / not started，不用模型记忆补齐 Prototype 关键事实。不需要当前来源的稳定 Topic 可标 not applicable。冲突无法解决时不生成确定性结论。

### 4. Teaching Surface Selection（轻量内部判断）

在 Artifact Selection 前判断当前 Survey 核心链更适合 **AI-native、Official-doc Guided、Article-guided、Video-guided、Interactive / Runnable 或 Mixed**。简单或导航成本高的 Scope 默认 AI-native；外部资源只有在视觉 / 互动 / current official tutorial 的教学收益明显更高时使用。Start 仍然要快，不做 Deep Research 或资源推荐列表。

若选择 Guided Resource，必须先给最低前置，再说明窄阅读 / 观看 / 运行范围、Focus、Ignore、带着的问题和 After step；AI 继续负责 Walkthrough、连接与 Map，不能只扔链接。用户拒绝时立即改为 AI-native。无法可靠确认视频内容时不写精确时间戳。

### 5. Artifact Selection（内部判断，不是用户菜单）

在进入代码、文件结构或教学载体前，根据当前 Scope、真实目标、Teaching Sources 与复用价值选择一次：

| 载体 | 适用信号 | 默认持久化边界 |
|---|---|---|
| **Micro Example** | 单接口、方法、API、语法点或局部机制 | 临时运行即可；只有明确复用价值才 durable |
| **Incremental Example** | 必须通过逐步增加行为才能理解 | Base → 一个有理由的变化 → Result；最终是否合成为 Prototype 取决于 Integration Value |
| **Complete Prototype** | Framework / System / Project / Integration 本身是目标 | 真实组合、运行核验和后续 Practice 复用 |
| **Diagram / Table / Analogy** | 关系、流程、生命周期或空间模型先于代码 | 不为 runnable 强造项目；必要时补 tiny example |
| **Mixed** | 概念模型、少量代码和集成同时重要 | Preview → Incremental → 必要时 Complete Prototype |

这是系统的内部决策，不向用户展示强制模式菜单。先写清“为什么这个载体足以建立当前模型”，再决定是否创建 `prototype/`。Runnable 不等于 Complete；Teaching Example 可以 ephemeral，且临时路径不进入 `.learn/` 或 state。后续 Practice 会复用、多个 Concept 依赖、Integration、用户明确要求或未来重学价值明显时，才允许 `ephemeral → durable`。

### 6. Prerequisite Primer

Primer 只补“读接下来选定教学载体所必需、而当前 evidence 缺失”的最低入口，通常 1～5 点：

- novice：解释最小形式和它将在 Example、Diagram 或 Prototype 哪里出现；
- transfer：用相近技术对照相同点、差异和至少一个容易误迁移的旧模型；
- fast：只补几个必要词汇，已有 evidence 足够时省略。

Primer 不讲当前载体未使用的高级语法、底层 runtime、性能内部或另一门完整课程。Primer 回答前置；Preload 回答新技术自身角色，二者不要混成一篇长课。

### 7. Conceptual Preload

在选定载体前或载体刚开始时，一次性交付理解它所需的最小词汇与关系模型。Integration 可能需要 4～8 个角色；Micro / Diagram 只交付当前 Scope 的必要项。它不重复 Primer，不逐个测试、等待确认、插入练习或讲底层。

### 8. Minimal Learning Surface

按 Artifact Selection 连续交付最小教学表面：

- **Micro**：使用约 3～15 行局部代码或必要 setup，真实运行后把结果提炼进教学，不创建无价值的 durable Prototype；
- **Incremental**：从 Base 开始，每次只加入一个由新需求或旧方案不足触发的变化，连续交付结果，不先展示最终代码；
- **Complete**：仅在 Integration Matters 时创建最少文件的 runnable Prototype，保留现有 runtime 门禁；
- **Diagram / Table / Analogy**：先交付模型、图、表或场景，必要时再给 tiny code；没有 durable Prototype 时使用 `prototype_status: not_applicable`；
- **Mixed**：先概念预览，再渐进增加代码，只有集成本身有价值时才收束为 Prototype。

所有技术 Topic 使用核验过的当前 API；不加入前端、数据库、复杂架构或无关样板，也不拆成“写一步、讲一步、等一步”。

外部凭据/网络阻塞时保留准确文件与命令，诚实记录唯一阻塞，继续 Walkthrough / Map；未运行不得声称通过。

### 9. Runtime Verification

在交付 runnable claim 前，环境允许时实际执行最小验证：获取已安装版本，验证关键 import / API symbol，compile 或运行最小核心路径，并保存真实结果边界。

```text
Source Grounding = 文档说明当前应该怎样
Runtime Verification = 当前安装版本与环境能否真的这样运行
```

若 import 路径或 API symbol 错误，根据真实错误与 current Sources 修正后重跑。缺少依赖、网络、凭据或执行权限时输出 `runtime verification unavailable`，状态记为 unavailable / blocked，不得写 verified working。

### 10. Run 与阻塞 Bug

```text
报错 → 快速定位 → 修复 → 一句话原因 → 重跑 → 回主线
```

只修复阻塞运行的问题。性能、架构、底层与非阻塞告警进入 Map 或 Deferred。

### 11. Artifact-adapted Walkthrough

载体完成真实运行（或已诚实说明阻塞）后，按实际载体给出引导，而不是强行创建 Prototype 阅读站点。

- Micro / Diagram 直接说明模型、关键片段、结果与 mental check；
- Incremental 说明每一步增加了什么、哪项需求使它必要、结果如何变化，必要时再说明最后是否组合；
- Complete Prototype 才按数据流与执行顺序选择 5～10 个核心站点；
- Mixed 先走概念模型，再走增长步骤，最后才走集成站点。

站点是短导航，不是第二篇 Tutorial；每站尽量只包含：

```text
Read / 看哪里：路径 + 精确行号或小范围
一句理解：当前几行在完整链里做什么
Why / 为什么：它怎样连接前后数据流
Understand：现在唯一需要抓住什么
Ignore for now：当前可忽略什么
看完后你应该能回答：一个 mental check
```

mental check 后直接继续下一站：不等待、不评分、不改 confidence、不切 Review。用户主动说当前站不懂才在当前 Scope 补讲。不要逐行解释 import、空行、样板或普通 API；需要因果、渐进小例子或边界时指向对应 Concept Tutorial。

fast 可用紧凑 Skeleton 定位核心链；如果 evidence 显示某个局部仍陌生，只对该 Scope 使用 Guided 站点，不把整个 Topic 永久降为 novice。

### 12. Knowledge Map

选定载体通过、诚实 blocked 或真实样例完成后，生成 3～6 个由浅入深的领域，覆盖核心链、常用能力和必要高级能力。每个 Concept 给一句人话并指出有依据的前置或扩展位置；不把 Map 执行成线性课程，不为 Map 批量建 Note。

结构化写入 `state.concepts`，使用稳定 ID、area、顺序与现有字段。所有用户可读状态把 `seen` 显示为“仅在 Survey / 地图中见过，尚未正式学习”。Primer、Prototype 与 Walkthrough 不会把 Concept 提升为 working 或 strong。

### 13. Value Triage

每个 Concept 记录 priority、理由、学习成本和适合 Topic 的 value signals，分 HIGH / MEDIUM / LOW / DEFER。技术求职可用 project/interview/dependency/career；语言可用 daily_use/career/exam。使用紧凑表格，不用精确分数。

### 14. Recommended Default Path 与结束 UX

novice / transfer 在 Survey 后生成或最小更新 `LEARNING_PATH.md`，先按当前 Target 区分 **Core Route** 与 **Optional Deepening**。每个 Core Lesson 提供 Main Question、Target Capability、Required Cognitive Units、关联 Concepts、教学载体 hint、暂时忽略什么与下一步，让路线优化完整能力而不是复制 Concept registry。Main Question 不复制 Note 正文，也不提前给答案。没有 Durable Prototype 时不生成假链接或行号。

生成路线后执行一次 **Lesson Cohesion Pass**：若相邻 Lesson 回答同一 Main Question，后者是前者的必要结果 / 直接能力后果，或只完成前者会留下关键半个答案，而且合并后仍可保持 One Cognitive Change Steps，则合并。若 Target Capability 不同，即使同属一个 Topic 也保持分开。页分裂、内部实现等是否 Core 必须按当前 Target 判断，不做永久等级。

结尾核心输出：已经跑通/阻塞到哪里、推荐顺序、第一课与：

```text
如果按推荐路线继续，只需要回复：继续
```

可附少量覆盖方式（先 Practice、跳到某课、只准备面试），但不把复杂选择题作为唯一出口。START 在 Path 后停止，不自动 Explain 第一课或连续教完所有 Concept。

fast 保留 3～5 个 Decision-Ready Options，说明解决的问题、会控制什么、当前价值与推荐程度；若已有明确 next action，也可直接给一个默认下一步。用户仍可说“继续”或覆盖方向。

## 阶段收尾：一次性持久化

Assessment → Teaching Surface Selection → Artifact Selection → Primer / Preload → Smallest Useful Learning Artifact → Runtime → Artifact-adapted Walkthrough → Map → Path / Options 全部面向用户交付后才收尾。Survey 教学先发生，再一次性持久化。

### Overview 与知识树

完整读取已有 Overview（若有），用 `inspect-markdown` / `merge-markdown` 创建或最小更新唯一文件：Topic 当前模型、核心链、教学载体与真实验证范围、存在时的 Durable Prototype 相对路径、由浅入深的文本 Map、state 派生的少量状态符号、已存在的 Note 链接、高价值方向和真实 Sources。未深入节点显示“仅在 Survey 中见过”，不建 Note。

不复制机器状态、完整代码、Learning Path 或 Concept 教程。目标 Section 并发变化时报告冲突，不整文件覆盖。整轮最多写一次 Overview。

### Learning Path

novice / transfer 完整 Survey 后创建或最小更新唯一 `topics/<slug>/LEARNING_PATH.md`。它只做路线导航；已有 Note 才链接。按 Core Route / Optional Deepening 组织，每课写 Main Question、Target Capability、Required CUs 与真实认知前置；尚未 Explain 的第一课可以写稳定预期路径，但必须明确“Tutorial 尚未生成”。教学载体 hint 与 Prototype 定位必须来自真实文件，临时 Example 不写路径。整轮最多写一次 Path，成功后才登记 `learning_path_path`。

### State 与 index

基于入口读取的完整 state/base，在副本中更新 Survey、Concept、Triage、overview path、learning path path、`current_mode: select` 与具体 next action。

- 最近一次 `teaching_strategy` 记录 mode、prerequisite distance、Survey scope、依据、transfer source 与真实 assessment time；它不是永久画像；
- Survey 记录 prerequisite / primer / walkthrough / runtime 的诚实状态、真实 runtime 边界，以及本轮实际使用的 `source_ids`；
- Source Verification 只保存 status、真实 checked time、source IDs 与 freshness；
- Concept 初始化 source grounding；只有核心 claim 已被本轮 Sources 支持时才 verified；
- HIGH 且值得长期记忆的 Concept 可用真实 date token 初始化次日 1 天 schedule；MEDIUM 默认等 Explain / Practice，LOW / DEFER 为 null；
- novice / transfer 的 next action 默认指向 Core Route 第一课的 `learn-explain`；Optional 不得先于或阻塞 Core。fast 保存最有价值的目标相关默认动作。

使用 `commit-json` 三方合并；`important_errors` 绝不替换。写后 `sync-index`（不带 activate），依次运行 learning/source 双 validate。Overview / Path 成功前不登记路径。若主流程不足以形成诚实文档，保持对应 path 为 null，不生成空模板。

### Meaningful local snapshot

只有 Topic initialization、Overview、Learning Path、state、Registry 与 index 全部成功并通过 learning/source validation 后，调用 `git_learning.py snapshot --type topic --topic <slug> --outcome <meaningful initialization outcome>`。`--candidate` 只列本轮实际创建/修改文件和必要共同 metadata；不得把目录、raw materials 或 unrelated dirty files 当候选，也不得调用 `git add .`。

一次 Start 最多一个 commit，例如 `topic(jvm): initialize GC learning path`。Git unavailable、author 未配置、secret guard block 或 commit failure 只报告 `Learning = SUCCESS / snapshot = unavailable|pending|blocked|failed`，不回滚正确 `.learn`，不把 Start 说成失败，也不自动 push。

## 硬性速度与边界

- 不做苏格拉底式连续提问、复述或沿途练习；
- 不逐 Concept 执行“解释 → 练习 → 等待”；
- 不边写 Prototype 或 Incremental Example 边逐段授课；
- 不为普通 API 或地图节点创建 Note；
- 不自动开始推荐的第一课或 Deep Dive；
- Primer 只补最低阅读基础，不扩张成完整前置课程；
- Complete Prototype 的 Guided Walkthrough 只走 5～10 个核心站点；其他载体使用适配型短引导；
- Overview、Learning Path、并发提交都在主流程结束后完成，不增加教学轮次。

最终输出顺序保持：Target / Assessment → Teaching Surface Selection + Artifact Selection（内部决策）→ Primer / Sources → Preload / 关系图 → AI-native 或 Guided Resource + Micro / Incremental / Diagram / Complete / Mixed 载体 → Runtime 结果 → Artifact-adapted Walkthrough / FAST Skeleton → Map → Triage → Path / Options。
