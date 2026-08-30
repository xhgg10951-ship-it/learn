---
name: learn-explain
description: Teach one named or persistently recommended Concept from an existing V0.6.4.2-alpha Topic through adaptive prerequisites, targeted evidence/teaching Sources, internal Artifact Selection, and progressive small cognitive steps, then preserve a cited Quick Review and layered Tutorial artifact. Use for understanding, continuing the default lesson, refreshing an old Tutorial, or deep-diving one Concept; do not use for initial surveys, hands-on exercises, testing, or Topic status lookup.
---

# Learn Explain

把一个已选择 Concept 用连续的小认知步长讲清楚，并让用户几周后不依赖聊天也能重新学懂；不递归扩张成另一门课程，也不把完整知识一次倾倒给用户。

开始前完整读取：

- [共享原则](../../../shared/PRINCIPLES.md)
- [Guided Learning Contract](../../../shared/GUIDED_LEARNING.md)
- [共享状态协议](../../../shared/STATE_SCHEMA.md)
- [Topic 索引与发现](../../../shared/INDEX_SCHEMA.md)
- [Concept Note 协议](../../../shared/NOTE_SCHEMA.md)
- [Source Grounding Contract](../../../shared/SOURCE_GROUNDING.md)
- [Topic Source Registry 协议](../../../shared/SOURCE_SCHEMA.md)
- [Learning Path 协议](../../../shared/LEARNING_PATH_SCHEMA.md)

只有目标 Topic 缺失 Overview、创建新 Note 需要加入知识树链接，或核心链确有变化时，才完整读取 [Topic Living Overview 协议](../../../shared/OVERVIEW_SCHEMA.md)。检测到 `0.5-alpha`～`V0.6.4.1-alpha`、缺失 index 或用户明确要求迁移时，才完整读取 [迁移协议](../../../shared/MIGRATION.md)。

## 进入条件与稳定 Topic

用户点名一个 Concept 并要求理解/深入、明确要求把旧 Note 刷新为当前 Tutorial，或 Hub 根据 `LEARNING_PATH + state.next_action` 把“继续”解析成一个明确推荐 Concept 时进入。第一次接触 Topic / 要全貌交给 `learn-start`；要写、改、Debug 交给 `learn-practice`；要测验交给 `learn-review`。

按 Index 协议发现与迁移 `.learn/` 后，在入口只解析一次目标：

1. 用户明确 Topic 优先；
2. 否则使用入口时的 `index.active_topic`；
3. 用户只说“继续”时，必须从 state next action 取得 concept ID，并用 Learning Path 核对它是当前推荐 lesson；
4. 定位该 Topic state 与 concept ID，并把它作为本轮稳定的 `session target topic ID`。

之后所有 Note、Overview、state 路径都从该 ID 推导。另一会话切换 `active_topic` 不得使本轮中途换 Topic；收尾同步 index 时也不重新激活目标。可以对 Concept 名做合理模糊匹配并说明；没有对应 state/Concept 时不悄悄新建 Topic。

## Prerequisite Assessment、Teaching Strategy 与 Scope

先判断当前 Concept 所需前置与已有 evidence 距离。沿用 Start 的 novice / transfer / fast 判据，但只作用于本 Concept Scope：例如 Topic 大部分可 fast，第一次学 interrupt 仍可 novice。优先读 state / Notes / Practice / Review 和当前对话；只有真正改变 Primer 时最多问一个短问题。

- novice / large：在正式 Concept 教学前给 1～5 点 Foundation Primer；
- transfer / medium：主动使用相近技术对照，说明相同、不同与误迁移边界；
- fast / small：只补少量词汇，直接进入机制与例子。

将最近一次 teaching strategy 更新为 concept scope；不要把它展示成永久用户标签或模式选择题。

- `quick`：是什么、为什么、怎么用、一个关键例子或坑。
- `interview`：默认；问题、核心机制、例子与运行过程、项目用法、相似方案、面试表达与 trade-off。
- `deep`：Scope 内必要的底层机制、边界、实现、性能或 Debug。

用户未指定时使用 `interview`。先用三句话内说明 Knowledge Map 位置、解决的问题和当前价值，再明确：

```text
本轮讲：2～5 个与深度直接相关的要点
本轮不讲：相邻概念、无关 API、超出目标的底层分支
```

Scope 是停止条件。Depth 不等于字数，不为 deep 生成百科全书。

## 教学工作流

执行固定链路：

```text
Assessment → Position → Scope → Targeted Source Retrieval → Explain → Tutorial Gate → Note → Verify
```

先查看 Registry 中与 Concept/Scope 匹配的 current Sources；Local Source 用 `source_data.py search` 定位短 evidence，URL Source 只在 freshness 或 Scope 需要时重新获取。通常使用 1～3 个 Evidence Sources 约束事实；解释顺序确实需要时使用 0～2 个 Teaching Sources。Teaching Source 应实际帮助决定概念先后、最小示例、逐步变化和 Deferred 边界，而不只是登记 role；只吸收 pedagogy / ordering / example strategy，不复制第三方教程正文。官方 Tutorial 已足够时不追加博客，Teaching Source 不覆盖官方 API / 版本事实。只补最少 Sources，不扩张为全 Topic 研究；对用户只输出必要 Source IDs，完整 metadata 继续后置在 Note 的 Sources。

若 Source status 为 `changed`，先判断支撑当前 claim 的语义是否变化：知识未变只刷新 registry 状态/时间，不改 Note；知识变化才最小更新相关 canonical Section；无法判断则保持 Note 原样并标 `needs_refresh`。Sources 冲突时写清版本、范围与 IDs；无法解决则标 `conflicted`，暂停受影响确定性结论。Sources 未支持的内容只可在对话中明确标为 `Outside verified sources`，默认不写入 Part A/B。

### Artifact Selection（内部判断，不是用户菜单）

在进入代码或 Prototype 前，按当前 Concept 的 Scope、需求和真实复用价值自动判断：**Micro Example、Incremental Example、Complete Prototype、Diagram / Table / Analogy 或 Mixed**。不把选择做成用户菜单，也不因为 `depth = interview` 自动扩大载体或 Core。

- 单 API、接口、语法点或局部机制优先 Micro；需要行为逐步长出时用 Incremental；
- Framework / System / Integration 只有集成本身重要时才 Complete Prototype；纯机制可 Diagram / Table / Analogy；混合目标先 Preview 再增长。
- Teaching Example 可在系统临时目录 ephemeral compile / run / execute；只有 Practice 复用、多个 Concept 依赖、Integration、用户明确要求或未来重学价值明显时才 `ephemeral → durable`。临时路径不写 `.learn/` 或 state。

把 Artifact Selection 写入本轮教学叙事的内部理由，并让 Core 局部自足。**No Navigation Tax**：非 Integration Concept 的 Core 不得要求打开 Prototype、找行号或过滤无关代码；存在的 Prototype 只能是 Stop Point 后的 Optional Deep Context。

解释优先使用实际选定的 Teaching Example 或 Durable Prototype 作上下文，但不先倾倒完整代码。先用一个实际问题和人话模型建立入口，再连续交付 2～5 个小步骤：

```text
Problem
→ 人话模型
→ Tiny Example
→ Explain
→ Result
→ Remember
→ Next Idea
```

一个 Step 默认只引入一个新的主要认知。不要在第一次示例同时引入多个 API、等价语法、边界条件和组合规则；主线只展示当前推荐写法。可以一次连续讲完 Step 1 → Step 2 → Step 3，**不得**在每个 Step 停下来等用户回答。用户主动说不懂时，才在当前 Scope 调整模型或例子。

代码块通常约 3～12 行，只解释当前一个点。超过约 15～20 行先拆成递进片段、只展示关键 diff，或在 Integration 例外下给出完整 Prototype 路径；不要在聊天里先给完整大代码，再期待 Note 自动变得好读。每个小片段后立即给相关运行结果和解释，避免让用户在几十行后再寻找输出。

先给准确的人话模型，再给机制；例子必须服务 Scope。对比相似技术时写清适用条件与容易误迁移的旧模型。需要打开 Prototype 时，必须在打开前给真实代码阅读顺序，例如 `先看定义 → 再看输入输出 → 再看连接/调用 → 最后看结果`，以及小范围路径/行号。完整代码不在 Tutorial 主线重复。Explain 不插入正式测验、强制复述或编码任务。

默认阅读层级是：

```text
Core（约 5～10 分钟，学会即可继续）
→ Common（高频用法，按需）
→ Advanced / Edge Cases（以后再看）
```

Core 只保留为什么存在、最小模型、小例子、紧邻结果与如何选择。精确 contract、legacy / alternative syntax、极端边界、内部实现、性能细节和面试深挖默认后置，除非它们是理解 Core 的真实前置。不要为了简洁删除因果、示例、过程、结果、错误和前后关系；只控制它们出现的层级与时机。

遵循 **One Requirement → One New Idea**：每个新 API 或机制出现前先写出新需求、当前问题或旧方案不足；不要因为“还有一个常见 API”就顺便扩张 Core。Core 结束后可以给 **Follow-up Cards**（例如“想倒序 → `reversed`”“想多字段 → `thenComparing`”），把 interview / edge cases 放入 Common 或 Advanced，不阻塞最低可用模型。

用户在本轮表示没懂时，在 Scope 内换模型、类比或例子继续。记住哪些解释真正建立了理解；不要把每轮失败解释都当长期知识。

Core 结束时给出明确 Stop Point：用户已经理解哪些最小能力就可以结束本节、Common / Advanced 可以何时再看。结尾再给当前场景的压缩总结、Tutorial gate 结果、Deferred 列表、推荐默认下一 lesson 与少量可覆盖方向，然后停止，不自动启动 Practice 或下一次 Explain。用户下次只说“继续”即可进入持久化默认 lesson。

## 阶段收尾：先教学，后一次持久化

完整教学和 Scope 收尾交付后，才做一次持久化。不得“讲一点 → 写 Note → 再讲一点”。不得为了写 Part B 重新研究、重新生成一轮 Explain；直接复用本轮已核验的推导、类比、例子、代码与结果，去掉重复和聊天语气。

### 1. Progressive Tutorial Quality Gate 与唯一 Concept Note

完整读取现有 `notes/<concept-id>.md`，再调用 `inspect-markdown` 获取 Section hash，并用 `merge-markdown` 更新精确 heading path：

- **Part A — 快速复习**：服务已经学会后的恢复；只保留一句话、核心区别、怎么选、最常用 API 与 1～3 个高频坑，不作为第一次重新学习入口。
- **Part B — 详细学习**：作为 Progressive Tutorial Artifact，先写 Tutorial Entry，再按 Core / Common / Advanced 或语义等价层级保存本轮 Scope。Core 使用小片段与紧邻结果，末尾给 Stop Point；完整 runnable code 只在确有 Durable / Integration 价值时链接到 Prototype。
- **Part C — 我的学习证据**：只有本轮真实出现的个人误解、踩坑、Practice 错误或对该用户有效的纠正模型才写；不保存“用户要求学习 X / 本次介绍 Y”一类 Session Summary。

Part A / B 的可核验 claim 使用当前 Topic `[Sxxx]` 引用；唯一 `## Sources` 只列真正支撑本 Concept 的 ID、supports、registry 派生的 verified time、location 和可选 evidence anchor。不把“读过一批链接”当作支持关系。

若经历“解释 A 没懂 → 解释 B → 例子 C 才懂”，不保存聊天顺序和全部 A/B/C；提炼实际有效的解释路径并保留例子 C。禁止空章节、“暂无”、模型猜测或聊天全文。

写前执行判据：

> 两周后忘记聊天，只靠这篇 Note，用户是否知道从哪里开始，能否先读 Core 从本轮实际前置水平重新学懂 Scope，并知道何时可以停止？Part A 是否仍可约 3 分钟扫完？

先检查 First Screen 是否能回答“解决什么 / 只学什么 / 学完能做什么 / 暂时不学什么”，再检查 Core 是否具有：原问题、人话模型、因果、Minimum Usable Mental Model、最小例子、一个新 idea per step、紧邻运行结果、如何选择与 Stop Point。Core 还必须通过 **Navigation Tax Gate**：非 Integration Concept 只读 Core 就能理解，不依赖另一文件或行号。Common / Advanced 应后置但不丢失仍 current 的关键知识；Interview 深度不得污染 Core。缺失会破坏独立重学或阅读顺序时，先复用本轮内容补足；不重新启动完整 Source Research，不扩张 Scope。明显不满足时把 Tutorial 标为 incomplete，next action 保持当前 Concept 的补足动作；不能写“完整 Tutorial”或追加 completed deep dive。

同一 Concept 永远更新同一主 Note。V0.6.4 及更早旧 Note 只在本次真实 Explain、重新学习或用户明确 refresh 后做 Lazy Tutorial Readability Upgrade；迁移不触发。显式 refresh 是 content-preserving rewrite：完整读取旧 Note，保留仍 current 的知识、Sources、用户章节和真实 Personal Evidence；不增加旧 Note 没有证据支持的新知识；把大代码替换为 Prototype reference，把 Advanced 后置并去除 Part C Session Summary。用户手写与未知章节不丢；目标 Section 已并发变化时停止并报告冲突，不整文件覆盖。

主 Note 和 Detailed Learning 都遵循 Current Knowledge First。只有当前 Source 证据确认替代时才刷新教程、示例、Sources 与简短 Change Log；有真实 legacy 价值时才归档。模型记忆或“更新”印象不能触发删除。写入后必须运行 `source_data.py verify --topic <topic-id> --note <relative-note-path>`；任何 missing/unresolved/error 都不允许把该 Concept 标为 verified。

### 2. 最小更新 Overview

新主 Note 创建后，把知识树对应节点变成相对链接，并按 state 快照更新该节点必要状态；只更新“知识树 / Learning Map”或“已深入内容”相关 Section。新的核心关系、官方确认的核心链变化才改其他章节。普通措辞不重写 Overview。

同样完整读取并使用 Section hash merge；冲突时保留现有 Overview 并报告。整轮至多更新同一个 Overview 一次。

### 3. 最小更新 Learning Path

Tutorial 首次成功创建后，把对应 lesson 的 Note 变为真实相对链接；只有实际存在且对 Integration / Practice 有价值时才保留 Prototype 阅读位置，并把默认“完成后”推进到下一真实 lesson。只更新受影响 Stage；不复制 Part B，不写机器状态。Tutorial incomplete 时保持当前 lesson 为 next action。使用 Section merge，整轮最多更新一次。

### 4. 乐观并发提交 state

使用入口时读取的完整 state 作为 base，在副本中只修改本 Concept：

- `current_mode: select`、`selected_depth`、`exposure: seen`；
- `learning_status` 通常为 `working`，被动阅读不标 `strong`；
- 主 `note_path`；
- `source_grounding.status / source_ids / last_verified_at`：verify 成功为 `verified`；Source changed/freshness 不明为 `needs_refresh`；证据冲突为 `conflicted`；未形成可验证引用为 `unverified`；
- 向 `completed_deep_dives` 去重追加 Concept、depth、Scope 和 `{"$learn_time": "iso"}`；
- HIGH/MEDIUM 且值得长期记忆、尚无 schedule 时，以真实日期 token 初始化 1 天；不推进 Review 阶梯；
- 一个具体 next action。
- 最近一次 `teaching_strategy` 使用 concept scope、mode、distance、真实依据与 helper assessment time；
- 可选 `tutorial_quality` 只在真实 gate 后写 `complete / incomplete`、本轮 Scope 与真实 checked time；旧 Note 不因迁移得到 complete。

通过 `learning_data.py commit-json` 三方合并并原子写入。另一会话更新不同 Concept 时保留双方；同一字段冲突时明确停止。所有系统时间使用 helper token，拒绝用户或提示词指定的假时间。写后运行 `sync-index`（不带 `--activate`）、`learning_data.py validate` 与 `source_data.py validate`。

## 停止规则

- Core Scope 完成且 Stop Point 达到即可停；相邻主题和非必要 Advanced 进入 Deferred。
- Scope 内追问继续本轮；用户选择新 Concept 时开始下一次独立 Explain。
- 不创建 Session 教材或聊天存档；长期正文只进入唯一 living Note。
- Foundational Guidance 默认；更深层底层分支继续 opt-in。Tutorial complete 后停止，等待用户下次说“继续”。
