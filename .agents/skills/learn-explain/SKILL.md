---
name: learn-explain
description: Teach one named or persistently recommended V0.6.5-alpha Lesson completely in the user-visible dialogue, allowing multiple tightly coupled Concepts and cognitive steps until the target capability closes, then persist only what was actually taught into the corresponding cited relearning Notes. Use for understanding, continuing the Core Route, refreshing an old Tutorial, or deep-diving one Concept; do not use for initial surveys, hands-on exercises, testing, or Topic status lookup.
---

# Learn Explain

把一个已选择 Lesson 先在用户可见对话中按小认知步连续讲到能力闭环，再从已经发生的有效教学更新对应的 Living Note。Lesson 可围绕同一 Main Question 串联多个紧密相关 Concept，但不合并它们的 Note。**Small Steps, Coherent Lessons. Do not save your best explanation for the Note.** 不递归扩张成另一门课程，不按 schema 填空，不让聊天退化成 Note 的摘要或文件导航。

开始前完整读取：

- [共享原则](../../../shared/PRINCIPLES.md)
- [Guided Learning Contract](../../../shared/GUIDED_LEARNING.md)
- [共享状态协议](../../../shared/STATE_SCHEMA.md)
- [Topic 索引与发现](../../../shared/INDEX_SCHEMA.md)
- [Concept Note 协议](../../../shared/NOTE_SCHEMA.md)
- [Source Grounding Contract](../../../shared/SOURCE_GROUNDING.md)
- [Topic Source Registry 协议](../../../shared/SOURCE_SCHEMA.md)
- [Personal Learning Repository 协议](../../../shared/PERSONAL_REPOSITORY.md)
- [Learning Path 协议](../../../shared/LEARNING_PATH_SCHEMA.md)

只有目标 Topic 缺失 Overview、创建新 Note 需要加入知识树链接，或核心链确有变化时，才完整读取 [Topic Living Overview 协议](../../../shared/OVERVIEW_SCHEMA.md)。检测到 `0.5-alpha`～`V0.6.4.4.1-alpha`、缺失 index 或用户明确要求迁移时，才完整读取 [迁移协议](../../../shared/MIGRATION.md)。

## 进入条件与稳定 Topic

用户点名一个 Concept / Lesson 并要求理解或深入、明确要求把旧 Note 刷新为当前 Tutorial，或 Hub 根据 `LEARNING_PATH + state.next_action` 把“继续”解析成一个明确 Core Lesson 时进入。第一次接触 Topic / 要全貌交给 `learn-start`；要写、改、Debug 交给 `learn-practice`；要测验交给 `learn-review`。

按 Index 协议发现与迁移 `.learn/` 后，在入口只解析一次目标：

1. 用户明确 Topic 优先；
2. 否则使用入口时的 `index.active_topic`；
3. 用户只说“继续”时，必须从 state next action 取得 Lesson request / 入口 concept ID，并用 Learning Path 核对它属于当前 Core Route；不得自动进入 Optional；
4. 定位该 Topic state、Lesson Scope 与关联 concept IDs，并把 Topic 作为本轮稳定的 `session target topic ID`。

之后所有 Note、Overview、state 路径都从该 ID 推导。另一会话切换 `active_topic` 不得使本轮中途换 Topic；收尾同步 index 时也不重新激活目标。可以对 Concept 名做合理模糊匹配并说明；没有对应 state/Concept 时不悄悄新建 Topic。

## Prerequisite Assessment、Teaching Strategy 与 Cognitive Scope

先判断当前 Concept 所需前置与已有 evidence 距离。沿用 Start 的 novice / transfer / fast 判据，但只作用于本 Concept Scope：例如 Topic 大部分可 fast，第一次学 interrupt 仍可 novice。优先读 state / Notes / Practice / Review 和当前对话；只有真正改变 Primer 时最多问一个短问题。

- novice / large：在正式 Concept 教学前给 1～5 点 Foundation Primer；
- transfer / medium：主动使用相近技术对照，说明相同、不同与误迁移边界；
- fast / small：只补少量词汇，直接进入机制与例子。

将最近一次 teaching strategy 更新为 concept scope；不要把它展示成永久用户标签或模式选择题。

- `quick`：是什么、为什么、怎么用、一个关键例子或坑。
- `interview`：默认；问题、核心机制、例子与运行过程、项目用法、相似方案、面试表达与 trade-off。
- `deep`：Scope 内必要的底层机制、边界、实现、性能或 Debug。

用户未指定时使用 `interview`，但 **Depth Controls Coverage, Not First-Screen Density**。先用三句话内说明 Knowledge Map 位置、解决的问题和当前价值，再形成一个可教的 Main Question，而不是 Concept registry 描述。

在正式教学前先执行 **Lesson Cohesion Pass**：相邻部分是否回答同一 Main Question；后者是否是前者的必要结果 / 直接能力后果；拆开是否留下半个答案；合并后能否继续保持清晰 Steps。满足合并条件就保持同一 Lesson；Target Capability 不同则分开，即使属于同一 Topic。

随后内部写出 **Target Capability 与 Required Cognitive Units**。每个 Unit 必须能用一句“学前模型 → 学后模型”表达；先判断哪些共同完成本课 Capability Closure，哪些应进入后续独立 Lesson、Common、Interview、Advanced 或 Optional Deepening。数量不是固定上限，但多个互相独立的新模型不能因为都属于同一 Topic 就塞进一个 Step 或 Lesson。

对当前 Core 明确：

```text
Main Question：本课最终回答的一个真实问题
Target Capability：本课结束后用户能做出的完整解释、判断或操作
学前模型 → 学后模型：每个主要认知变化
Required Cognitive Units：建立 Target Capability 必需的 Units
Deferred：相邻概念、无关 API、Interview 追问与底层分支
```

Scope 是停止条件。一个 Concept 可以在同一 Living Note 内有多个 sub-lessons，但不得拆成多个 Note。Depth 不等于字数，不为 deep 生成百科全书。

## 教学工作流：Dialogue 是 Primary Output

V0.6.4.3 的 Narrative 与 V0.6.4.2 的 Artifact Selection 全部保留；本版执行顺序为：

```text
Assessment
→ Position
→ Cognitive Scope
→ Main Problem
→ Teaching Surface Selection
→ Targeted Sources / Resource Selection
→ Learning Bridge（有 evidence 才使用）
→ Narrative Plan
→ Artifact Selection
→ User-visible Dialogue Teaching
→ Teach One Cognitive Change
→ Result
→ Next Necessary Change（仅按需重复）
→ Minimum Usable Mental Model
→ Capability Closure Gate
→ Natural Stop
→ Conversation Sufficiency Gate
→ Cognitive Parity Gate
→ Persistence Fidelity Gate
→ Persist
→ Verify
```

先查看 Registry 中与 Concept/Scope 匹配的 current Sources；Local Source 用 `source_data.py search` 定位短 evidence，URL Source 只在 freshness、Scope 或明确 Teaching Surface 收益需要时重新获取。Source Retrieval 首先服务当前 Dialogue teaching，不以 Note completeness 为目标。通常使用 1～3 个 Evidence Sources 约束事实；普通 Explain 的外部教学资源搜索预算为 0～1 个 primary，复杂 Scope 最多快速比较少量候选，1～2 次检索找不到明显优于 AI-native 的资源就直接教学。查到但没有进入 Dialogue Core 的事实不得自动进入 Note Core。

若 Source status 为 `changed`，先判断支撑当前 claim 的语义是否变化：知识未变只刷新 registry 状态/时间，不改 Note；知识变化才最小更新相关 canonical Section；无法判断则保持 Note 原样并标 `needs_refresh`。Sources 冲突时写清版本、范围与 IDs；无法解决则标 `conflicted`，暂停受影响确定性结论。Sources 未支持的内容只可在对话中明确标为 `Outside verified sources`，默认不写入 Part A/B。

### Learning Bridge（可选且必须有 evidence）

读取当前 `.learn` Concept / Practice / Review evidence、用户本轮明确表达和已验证相近 Concept。存在真实迁移基础时，用 1～3 段自然建立：

```text
Known Model
→ 这部分怎样连接当前问题
→ New Model
```

Bridge 不独立扩张成大 Section，不把弱相似包装成用户已掌握，也不从职业、语言或 Topic 名猜背景。没有 evidence 时省略，直接从 Main Problem 开始。本轮实际证明有效的 Bridge 才提炼进 Note。

### Teaching Surface Selection（内部判断，用户可以覆盖）

在决定 AI 生成什么 Artifact 前，根据 `teaching gain / navigation cost / time cost / freshness / learner fit / visual advantage` 选择：**AI-native、Official-doc Guided、Article-guided、Video-guided、Interactive / Runnable 或 Mixed**。

- 单 API、局部机制、小 Concept 默认 AI-native，例如 AutoCloseable / try-with-resources、Comparator.comparing、HTTP 401 vs 403；不要强行搜视频或长文。
- API / framework 快速变化且官方教程优秀时选 Official-doc Guided；复杂动态、空间或时序知识只有外部资源明显降低认知成本时才选 article / video / interactive。
- 默认只选 1 个 primary，必要时 1 个 supplementary；不是给 5～10 个链接让用户自行比较。
- 用户拒绝外部资源时立即切回 AI-native，不争辩、不阻塞。

Guided Resource 必须作为 Tutor 主导的教学段落交付：

```text
Why this resource
→ Before Reading / Watching / Running：先建立最低前置
→ Scope：只读 / 看 / 跑哪里
→ Focus：只观察什么
→ Ignore / Deferred：什么目前不用记
→ Carry Questions：带着什么问题
→ After：AI 继续解释、补洞、连接已有知识并完成 MUM
```

视频只有可靠核验具体内容时才给精确时间片；否则描述章节 / 观察范围或改用文字资源，绝不伪造时间戳。External Resource 是 Teaching Input，不自动成为 Evidence Source。不得下载、OCR、ASR、保存全文 / 字幕 / 视频，也不得让 Note Core 只写“去看这个资源”。

### Artifact Selection（内部判断，不是用户菜单）

在进入代码或 Prototype 前，按当前 Concept 的 Scope、需求和真实复用价值自动判断：**Micro Example、Incremental Example、Complete Prototype、Diagram / Table / Analogy 或 Mixed**。不把选择做成用户菜单，也不因为 `depth = interview` 自动扩大载体或 Core。

- 单 API、接口、语法点或局部机制优先 Micro；需要行为逐步长出时用 Incremental；
- Framework / System / Integration 只有集成本身重要时才 Complete Prototype；纯机制可 Diagram / Table / Analogy；混合目标先 Preview 再增长。
- Teaching Example 可在系统临时目录 ephemeral compile / run / execute；只有 Practice 复用、多个 Concept 依赖、Integration、用户明确要求或未来重学价值明显时才 `ephemeral → durable`。临时路径不写 `.learn/` 或 state。

把 Artifact Selection 写入本轮教学叙事的内部理由，并让 Core 局部自足。**No Navigation Tax**：非 Integration Concept 的 Core 不得要求打开 Prototype、找行号或过滤无关代码；存在的 Prototype 只能是 Stop Point 后的 Optional Deep Context。

解释优先使用实际选定的 Teaching Example 或 Durable Prototype 作上下文，但不先倾倒完整代码。先用真实问题或场景让旧模型暴露不足，再连续交付当前 Cognitive Units：

```text
Entry Hook
→ Learning Bridge（可选）
→ Problem
→ Existing Mental Model
→ Why It Breaks
→ One Cognitive Change
→ Smallest Useful Artifact
→ Result
→ Remember
→ Next Necessary Change（只有当前 Minimum Usable Mental Model 仍缺一环时）
```

一个 Step 只引入一个新的主要认知。不要在第一次示例同时引入多个 API、等价语法、边界条件和组合规则；主线只展示当前推荐写法。可以一次连续讲完必要的 Unit 1 → Unit 2 → Unit 3（旧表述为 Step 1 → Step 2 → Step 3），**不得**在每个 Step 停下来等用户回答。用户主动说不懂时，才在当前 Scope 调整模型或例子。用户只说“继续”表示允许交付下一段，不是理解 evidence。

代码块通常约 3～12 行，只解释当前一个点。超过约 15～20 行先拆成递进片段、只展示关键 diff，或在 Integration 例外下给出完整 Prototype 路径；不要在聊天里先给完整大代码，再期待 Note 自动变得好读。每个小片段后立即给相关运行结果和解释，避免让用户在几十行后再寻找输出。

先给准确的人话模型，再给机制；例子必须服务 Scope。对比相似技术时写清适用条件与容易误迁移的旧模型。需要打开 Prototype 时，必须在打开前给真实代码阅读顺序，例如 `先看定义 → 再看输入输出 → 再看连接/调用 → 最后看结果`，以及小范围路径/行号。完整代码不在 Tutorial 主线重复。Explain 不插入正式测验、强制复述或编码任务。

默认阅读层级是：

```text
Core（约 5～10 分钟，学会即可继续）
→ Common（高频用法，按需）
→ Advanced / Edge Cases（以后再看）
```

Core 只保留为什么存在、人话模型、核心机制、证明机制的小例子 / 图 / 场景、何时使用，以及一个最容易混淆的相邻概念。精确 contract、legacy / alternative syntax、极端边界、内部实现、性能细节和面试深挖默认后置，除非它们是理解 Core 的真实前置。不要为了简洁删除因果、示例、过程、结果、错误和前后关系；只控制它们出现的层级与时机。

对比型 Concept 不得以完整差异表或特征清单开场。先用至少两个真实需求分别形成选择模型，再在理解后给压缩对比表。流程型 Concept 优先 Why → model → process → why-not-less；API / 编程型保持 Problem → Tiny Example → Result → new requirement → new API。Narrative 强调问题不等于退化成无代码长文。

遵循 **One Requirement → One New Idea**：每个新 API 或机制出现前先写出新需求、当前问题或旧方案不足；不要因为“还有一个常见 API”就顺便扩张 Core。Core 结束后可以给 **Follow-up Cards**（例如“想倒序 → `reversed`”“想多字段 → `thenComparing`”），把 interview / edge cases 放入 Common 或 Advanced，不阻塞最低可用模型。

用户在本轮表示没懂时，在 Scope 内换模型、类比或例子继续。记住哪些解释真正建立了理解；不要把每轮失败解释都当长期知识。

Core 结束前逐项检查 Minimum Usable Mental Model，并执行 **Capability Closure Gate**：Main Question 是否完整回答、Target Capability 是否形成、Required CUs 是否全部交付、下一 Step 是否仍是当前答案不可缺少的直接后果。只要还有一项缺失，就继续同一 Lesson，不创建下一 Lesson，也不要求用户回复“继续”。

闭环后才给自然语言 Stop Point。压缩总结、对比表、面试表达与 Deferred 导航只能在这之后出现。结尾默认推荐下一 Core Lesson；若 Core Route 已完成，明确说“当前核心路线已完成”，再提供下一 Topic 或少量 Optional Deepening，不能自动把 Optional 当必修。然后停止，不自动启动 Practice 或下一次 Explain；用户下次只说“继续”仍不构成 understanding evidence。

### Conversation Sufficiency Gate 与 Cognitive Parity Gate

Natural Stop 后、任何 Note 写入前，内部逐项检查用户刚才真实可见的 Dialogue：

```text
Main Problem
Main Question
Target Capability
Learning Bridge（若适用）
Human Model
Required Cognitive Units
Teaching Artifact / Example / Diagram / Guided Resource
Explanation
Result / Consequence
Minimum Usable Mental Model
Capability Closure
Natural Stop
```

并为本轮维护轻量、非持久集合：

```text
delivered_cognitive_units = {CU1, CU2, ...}
planned_note_core_units = {CU1, CU2, ...}
required: planned_note_core_units ⊆ delivered_cognitive_units
```

这只是当前 Explain 生命周期检查，不写入 `.learn`，不保存聊天 ID、transcript、prompt、conversation metadata 或 chain-of-thought。Dialogue 可以比 Note 丰富，不要求文字一致；但任何将进入 Core 的 Major CU 必须 `dialogue_delivered = true`。如果这一轮完全不生成 Note 时还不算完整 Core Tutorial，立即 FAIL：回到用户可见教学补足，而不是去写更完整的 Note。最多允许一次很短的 missing-core patch；仍不成立则如实结束为 incomplete。

## 阶段收尾：先教学，后一次持久化

完整教学、Natural Stop、Conversation Sufficiency 与 Cognitive Parity 都通过后，才做一次持久化。不得“讲一点 → 写 Note → 再讲一点”。Persistence 只能 `Synthesize / Organize / Compress / Clarify wording / Cite`；不能 `Discover / Expand Core Scope / Add New Major Concept / Perform New Deep Dive`。不得为了写 Part B 重新研究、重新生成一轮 Explain；直接复用本轮已核验的推导、类比、例子、代码与结果，去掉重复和聊天语气。

持久化时发现的新事实或新 Major CU 不得静默加入 Core：非必要内容 Deferred；MUM 真缺一环时回到用户可见 Dialogue 做唯一一次短补教，再重新过 Gate。Source Retrieval 未进入本轮 Dialogue Core 的内容不能因为查到了就进入 Note Core。Note write、merge 或 verify 失败时，已完成 Dialogue 仍然成立；报告 persistence blocked，不写虚假 persistence success，不要求用户重新接受同一节教学。

### 1. Learner-First Tutorial Quality Gate / Structural Gate 与唯一 Concept Note

完整读取现有 `notes/<concept-id>.md`，再调用 `inspect-markdown` 获取 Section hash，并用 `merge-markdown` 更新精确的自然 heading path。Part A / B / C 继续是内容职责，但默认不作为 learner-facing 导航词：

- **Tutorial / Part B responsibility**：文件标题后直接从自然的 Main Question / Entry Hook 开始；有 evidence 才加入短 Learning Bridge；按问题、旧模型断点、一个认知变化、最小载体和结果展开。达到 MUM 后用 `到这里先停` 等自然标题；Summary、Common、Interview、Advanced 后置。
- **Quick Review / Part A responsibility**：服务已经学会后的恢复；只保留一句话、核心区别、怎么选、最常用入口与 1～3 个高频坑，并位于首次 Tutorial 主路径之后。
- **Personal Evidence / Part C responsibility**：只有本轮真实出现的个人误解、踩坑、Practice 错误或对该用户有效的纠正模型才写；没有 evidence 时整个章节省略，不生成“暂无”。

先做 **Persistence Fidelity Gate**：逐项确认 Note Core 的 Major CU 都在 `delivered_cognitive_units` 中，并保留本轮真正有效的 Main Problem → Bridge → Human Model → Change → Artifact → Result 因果链。不能为了整齐改写成定义 / 分类 / 区别表而破坏这条学习路径。Common / Interview / Advanced 若本轮没有真实教学，只保留 Deferred navigation，不生成新正文。Dialogue 的临时类比和失败解释可以不进 Note；长期值得保留的有效版本可以压缩、重排局部措辞和引用。

系统需要稳定内容身份时可以使用 learner 不可见的 `<!-- learn:part-a -->` / `<!-- learn:part-b -->` / `<!-- learn:part-c -->` comment；Section merge 仍用实际自然标题与 hash。可核验 claim 使用当前 Topic `[Sxxx]` 引用，尽量放在自然段末；唯一 `## Sources` 与 `## Change Log` 位于 Note 尾部，不把“读过一批链接”当作支持关系，也不让 metadata 进入 Core 第一屏。

若经历“解释 A 没懂 → 解释 B → 例子 C 才懂”，不保存聊天顺序和全部 A/B/C；提炼实际有效的解释路径并保留例子 C。禁止空章节、“暂无”、模型猜测或聊天全文。Note 可在尾部加入 `## 想深入时`，但只保留本轮真正使用或确认高价值的 1 个主资源与必要的 1 个补充资源，写明适用范围；Core 不依赖链接。

写前执行判据：

> 两周后忘记聊天，只靠这篇 Note，用户是否知道从哪里开始，能否先读 Core 从本轮实际前置水平重新学懂 Scope，并知道何时可以停止？Part A 是否仍可约 3 分钟扫完？

先检查 First Screen 是否以问题和旧模型断点进入，再检查 Core 是否具有完整 MUM 六项、一个 major change per unit、紧邻结果与自然 Stop Point。随后执行 Navigation Tax Gate、Cognitive Load check 和 Learner Surface Gate：自然标题替换系统标签后语义仍应成立；对比表、Quick Review、Interview 与 Source metadata 不得抢占入口；空 Common / Advanced / Personal Evidence 不创建。Common / Advanced 后置但不丢失仍 current 的关键知识。缺失会破坏独立重学或阅读顺序时，先复用本轮内容补足；不重新启动完整 Source Research，不扩张 Scope。明显不满足时 structural status 为 incomplete，next action 保持当前 Concept 的补足动作；不能写“完整 Tutorial”，也不能追加 completed deep dive。

同一 Concept 永远更新同一主 Note。V0.6.4.2 及更早旧 Note 只在本次真实 Explain、重新学习或用户明确 refresh 后做 Lazy Narrative Upgrade；迁移不触发。显式 refresh 是 content-preserving rewrite：完整读取旧 Note，保留仍 current 的知识、Sources、用户章节和真实 Personal Evidence；不增加旧 Note 没有证据支持的新知识；只重排本轮受影响部分，把大代码替换为 Prototype reference，Summary / Interview / Advanced / Quick Review 后置，去除空系统章节与 Part C Session Summary。用户手写与未知章节不丢；目标 Section 已并发变化时停止并报告冲突，不整文件覆盖。

主 Note 和 Detailed Learning 都遵循 Current Knowledge First。只有当前 Source 证据确认替代时才刷新教程、示例、Sources 与简短 Change Log；有真实 legacy 价值时才归档。模型记忆或“更新”印象不能触发删除。写入后必须运行 `source_data.py verify --topic <topic-id> --note <relative-note-path>`；任何 missing/unresolved/error 都不允许把该 Concept 标为 verified。

### 2. 最小更新 Overview

新主 Note 创建后，把知识树对应节点变成相对链接，并按 state 快照更新该节点必要状态；只更新“知识树 / Learning Map”或“已深入内容”相关 Section。新的核心关系、官方确认的核心链变化才改其他章节。普通措辞不重写 Overview。

同样完整读取并使用 Section hash merge；冲突时保留现有 Overview 并报告。整轮至多更新同一个 Overview 一次。

### 3. 最小更新 Learning Path

Tutorial 首次成功创建后，把 Lesson 涉及的各 Concept Note 变为真实相对链接，并保留 / 更新 Main Question、Target Capability 与 Required CUs；只有实际存在且对 Integration / Practice 有价值时才保留 Prototype 阅读位置。Capability Closure 通过后默认推进到下一 Core Lesson，绝不先推进 Optional；Core 全部完成时写清完成状态与可选方向。只更新受影响 Route / Lesson；不复制 Tutorial 正文，不写机器状态。Tutorial 或 Closure incomplete 时保持当前 Lesson 为 next action。使用 Section merge，整轮最多更新一次。

### 4. 乐观并发提交 state

使用入口时读取的完整 state 作为 base，在副本中只修改本 Concept：

- `current_mode: select`、`selected_depth`、`exposure: seen`；
- 为兼容调度，首次有效 Explain 可把 `learning_status` 设为 `working`，但用户可读含义只能是“已教学，理解未验证”；仅 refresh 时保留既有状态，不降级真实 Practice / Review 结果；
- 只有 Conversation Sufficiency Gate 通过才写入 / 合并 `learning_evidence.teaching_delivery: delivered`；只有本轮出现用户主动准确解释或 lightweight evidence 时才更新 `understanding`，否则为 / 保持 `unverified`；既有 `practice / review` evidence 原样保留；只说“继续”绝不是 understanding evidence；
- delivery only 时 confidence 保持既有 `unknown / low`，不得新升为 `medium / high`；已有 demonstrated / Practice / Review confidence 不因 refresh Explain 被覆盖；
- 主 `note_path` 及 Note-related success 只在文件写入、merge 与 verify 真实成功后更新；Note 失败不回滚已成立的 teaching delivery，但 next action 必须如实记录 persistence repair；
- `source_grounding.status / source_ids / last_verified_at`：verify 成功为 `verified`；Source changed/freshness 不明为 `needs_refresh`；证据冲突为 `conflicted`；未形成可验证引用为 `unverified`；
- 向 `completed_deep_dives` 去重追加 Concept、depth、Scope 和 `{"$learn_time": "iso"}`；
- HIGH/MEDIUM 且值得长期记忆、尚无 schedule 时，以真实日期 token 初始化 1 天；不推进 Review 阶梯；
- 一个具体 next action：优先下一 Core Lesson；Core 全部完成时使用不自动进入 Optional 的完成 / 选择 request。
- 最近一次 `teaching_strategy` 使用 concept scope、mode、distance、真实依据与 helper assessment time；
- `tutorial_quality` 在真实 gate 后写 split 结构：`structural_status: passed / incomplete`、`self_sufficiency_status: candidate / not_ready`、本轮 Scope、missing 与真实 checked time；Explain 始终写 `human_validation: {status: not_tested, method: null, validated_at: null, evidence_path: null}`，绝不把 AI 自检写成人类通过；旧 Note 不因迁移得到 split quality。

通过 `learning_data.py commit-json` 三方合并并原子写入。另一会话更新不同 Concept 时保留双方；同一字段冲突时明确停止。所有系统时间使用 helper token，拒绝用户或提示词指定的假时间。写后运行 `sync-index`（不带 `--activate`）、`learning_data.py validate` 与 `source_data.py validate`。

### Meaningful local snapshot

Dialogue delivery、persistence、Note verification、state validation 与 Source validation 全部结束后，才调用一次 `git_learning.py snapshot --type explain --topic <topic-id> --outcome <本课真实形成的理解>`。候选只包含本轮实际写入的 Notes、Overview、Learning Path、state、index、Registry、Journal 或 durable artifact；一个 Lesson 的多文件结果共同组成一个 `learn(<topic>): ...` commit。

Persistence / merge / schema / Source validation blocked 时不 commit 半成品。只有 Registry checked time / hash cache / timestamp 变化而 canonical knowledge 未变时不创建 refresh commit。Git 结果不提升 confidence、understanding 或 strong；Git failure 与已经成立的 Dialogue / learning success 分开，不自动 push。

## 停止规则

- Core Scope 完成、Capability Closure 与 Stop Point 都达到才可停；当前答案的必要后果继续同一 Lesson，相邻独立能力和非必要 Advanced 进入后续 Lesson / Optional / Deferred。
- Scope 内追问继续本轮；用户选择新 Concept 时开始下一次独立 Explain。
- 不创建 Session 教材或聊天存档；长期正文只进入唯一 living Note。
- Foundational Guidance 默认；更深层底层分支继续 opt-in。Tutorial structural gate 结束后停止，等待用户下次说“继续”；human relearn validation 仍独立 pending。
