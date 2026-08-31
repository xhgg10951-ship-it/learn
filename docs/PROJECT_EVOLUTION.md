# Project Evolution

## Evidence Boundary

> Historical design record reconstructed from available project documentation.

> Git-verifiable history begins at commit `c26d70a`.

仓库没有为 V0.1～V0.6 分别保留独立 commit、tag 或 release artifact。下面对这些版本的描述只使用当前 `TEST_PROTOCOL.md`、`TEST_PROTOCOL_V0.6.md`、V0.6.1 首次快照及其 schema 中仍能确认的事实；无法按版本区分的内容明确写“证据不足”，不把合理推断伪装成 Git 历史。

从 `c26d70a` 开始的 SHA、顺序与文件变化可以用 `git log` / `git show` 验证。V0.6.3 及之后的提交均在开发时随真实增量创建，没有重写旧提交。

## Development Method

本项目采用 Human-directed, AI-assisted iterative engineering：

```text
用户定义 Problem 与 Acceptance Criteria
→ AI-assisted research
→ 最小设计与边界
→ Implementation
→ Unit / protocol / real-usage validation
→ Observed failure
→ Versioned fix
→ Regression test
→ Meaningful commit
```

AI 是研究、实现和验证的协作者，不是“一次生成即完成”的替代叙事。项目价值来自真实使用暴露问题、用户给出约束、系统做最小修正并保留可复核证据。

## V0.1 — 逐知识点深入的起点（文档重建）

**Observed Problem**：现存 V0.5 回归协议明确记录，前四版曾出现“第一遍太慢，Prototype 被拆成逐概念线性课程”。

**Experiment / Implementation**：仓库没有 V0.1 artifact，无法确认当时具体 prompt、Skill 数量、文件结构或实现细节。

**Design Decision / Result**：只能确认后续版本拒绝第一遍逐 Concept 精通，并最终形成 Breadth Before Depth。无法可靠把该决策精确归因到 V0.1 当时。

**Validation**：没有独立保留的 V0.1 test protocol 或运行结果。

**Remaining Problem**：第一遍学习速度与完整系统认知之间仍需实验。

**Relevant Commits**：无独立 Git 证据。

## V0.2 — Prototype First 的可理解性问题（文档重建）

**Observed Problem**：现存回归协议记录，另一类早期失败是 Prototype First 被执行成“裸代码”，用户无法把概念对应到代码。

**Experiment / Implementation**：具体 V0.2 实验步骤没有保留，不能确认它是否首次引入 Prototype First。

**Design Decision / Result**：后续系统增加 Conceptual Preload 与 Skeleton Walkthrough，在完整 Prototype 之前给最小词汇，在运行后只连接“概念 → 代码位置 → 控制流”。

**Validation**：没有 V0.2 专属测试证据；该问题后来由 `TEST_PROTOCOL.md` Test A/B 回归。

**Remaining Problem**：仅有 Prototype 与词汇仍不足以决定哪些知识值得深入。

**Relevant Commits**：无独立 Git 证据。

## V0.3 — 版本级证据缺失（文档重建）

**Observed Problem / Experiment / Implementation**：可用文档只把 V0.1～V0.4 合称“前四版”，没有足够材料把某次失败、实验或代码结构唯一归到 V0.3。

**Design Decision / Result**：不做具体声称。后续 V0.5 的 Knowledge Map、Value Triage 与用户选择可以确认是在早期试验之后形成，但不能证明它们在 V0.3 的状态。

**Validation / Remaining Problem**：无独立 protocol、fixture 或 commit，结果未知。

**Relevant Commits**：无独立 Git 证据。

## V0.4 — 版本级证据缺失（文档重建）

**Observed Problem / Experiment / Implementation**：与 V0.3 相同，仓库没有足以区分 V0.4 的 artifact。不能根据最终架构倒推当时已经具备哪些能力。

**Design Decision / Result**：现存文档只能确认四轮早期试验共同促成 V0.5 的职责拆分与 Survey First，不能给出 V0.4 独有结论。

**Validation / Remaining Problem**：无独立证据；进入 V0.5 时仍需解决教学阶段混杂与用户选择前自动深入。

**Relevant Commits**：无独立 Git 证据。

## V0.5 — Five Skills + Survey First（文档重建）

**Observed Problem**：第一遍被拆成逐概念课程；裸 Prototype 又缺少概念定位；Start、Explain、Practice、Review 的职责容易混在一起。

**Experiment**：把流程拆成五个可判别 Skill；采用 `Survey → Select → Master → Review`，并以 Conceptual Preload、完整 Prototype、Skeleton、Knowledge Map、Value Triage 和 Decision-Ready Options 保护第一遍速度。

**Design Decision**：

- Breadth Before Depth；
- Prototype Is Not Teaching；
- AI Recommends, User Decides；
- Explain / Practice opt-in；
- Review 与教学分离。

**Implementation**：`learn-hub`、`learn-start`、`learn-explain`、`learn-practice`、`learn-review` 五个职责边界。仓库没有 V0.5 独立快照；这些能力只在后来快照中作为保留基线出现。

**Validation**：`TEST_PROTOCOL.md` Test A/B/C 与 Boundary D/E。

**Remaining Problem**：聊天删除后，知识、进度、练习和复习证据无法可靠长期恢复。

**Relevant Commits**：无独立 V0.5 commit；`c26d70a` 中包含后来保留的 V0.5 行为，但不能作为 V0.5 当时的提交证据。

## V0.6 — Portable Persistent Knowledge Base（文档重建）

**Observed Problem**：教学节奏已经成形，但聊天不是长期事实源；多 Topic、Concept Note、恢复与复习调度需要持久化。

**Experiment**：使用 portable `.learn/`，把 Topic index、Topic state、Concept Note、Practice/Review evidence 分层；引入 One Concept → One Living Note、due batch 与粗粒度 spaced review。

**Design Decision**：文件系统而不是数据库；`state.json` 是 Topic 进度事实源，Note 保存知识，evidence 文件保存原始操作/回答；调度只用 `1 → 3 → 7 → 14 → 30 → 60`，不伪造遗忘概率。

**Implementation**：全局 Topic index、相对路径、稳定 Concept ID、Review pending/evidence、多 Topic 隔离与旧数据迁移。V0.6 独立代码快照未保留。

**Validation**：`TEST_PROTOCOL_V0.6.md` P1～P7（Concept Persistence、Clean Chat Resume、Topic Isolation、Non-Programming Topic、Due Review、Portability、Migration）。

**Remaining Problem**：只完成 Survey 时缺少长期 Topic 总览；旧 API 与当前知识可能混在主 Note。

**Relevant Commits**：无独立 V0.6 commit；V0.6.1 首次快照 `c26d70a` 的 README 明确把这些能力描述为已保留基础。

## V0.6.1 — Living Overview + Current Knowledge First

**Observed Problem**：Survey 后没有长期可读 Topic 导航；Living Note 容易积累过时知识并污染默认 Review。

**Experiment**：为每个完成 Survey 的 Topic 增加唯一 `OVERVIEW.md`，历史 Topic Lazy Backfill；主 Note 默认只保留 current knowledge，仅把仍有价值的 legacy 放入 `_archive`。

**Design Decision**：Overview 是导航而不是第二份 state；Obsolescence 必须有当前权威来源；archive 不进入默认 due/Review。

**Implementation**：Living Overview、Current Knowledge First、Archive Policy，以及 P8～P13 协议。

**Validation**：P8 Topic Overview、P9 Living Update、P10 Obsolete Replacement、P11 Valuable Legacy Archive、P12 No False Obsolescence、P13 Survey Speed Regression。

**Remaining Problem**：Concept Note 太压缩，忘记聊天后不一定能重新学懂；Overview 仍缺由浅入深的真实 Note 导航；并发与时间写入需要更确定的保护。

**Relevant Commits**：`c26d70a` (`first commit`) 是 Git 中首个可验证快照，README 标明 V0.6.1-alpha。它不是 V0.1～V0.6 的逐版本历史。

## V0.6.2 — Teachable Notes + Integrity-Safe Persistence

**Observed Problem**：Living Notes 可能只剩复习摘要；Topic Map 缺少可点击学习树；跨 Topic 周总结、并发写入、真实系统时间与 Markdown 精确合并存在缺口。

**Experiment**：把一个 canonical Note 分为 Quick Review、Detailed Learning、Personal Evidence；加入文本 Learning Map、用户触发 Weekly Journal、SHA-256 optimistic concurrency、real-time token 和 Section-aware merge。

**Design Decision**：Learning First, Persistence After；Part B 保存可独立重学的有效教学路径；index/state/Overview/Note/Journal/evidence 各自只承担一种事实职责；冲突显式失败而非 last-write-wins。

**Implementation**：扩展五个 Skill 和所有共享 schema；`learning_data.py` 加入三方 JSON merge、Markdown Section merge、真实时间、迁移、due 与完整验证；加入 17 项自动化测试。

**Validation**：P14～P22 覆盖 Detailed Learning、解释提炼、Knowledge Tree、Weekly、不同/同 Topic 并发、真实时间、Section merge 与速度回归；提交时测试为 17 项通过。

**Remaining Problem**：Note 能重新学懂，但来源只有普通链接，缺少稳定 ID、可重新检索 evidence、freshness、增量索引和 citation integrity。

**Relevant Commits**：`02cf6e9` (`feat: upgrade learning system to v0.6.2-alpha`)。

## V0.6.3 — Source Grounding + Traceable Evolution

**Observed Problem**：长期 Note 无法回答“具体依据哪个 Source、Source 变了没有、以后怎样复核”；旧来源变化可能被误当成知识变化；此前 Git 只有两个大快照，无法细粒度解释工程决策。

**Experiment**：研究两个 MIT 项目的相关设计，但不复制代码；引入 Topic-scoped Registry、stable Source IDs、local incremental index、citation verifier 与五 Skill 的 targeted retrieval / Lazy Grounding；每个真实增量完成并测试后立即提交。

**Design Decision**：

- Sources = Evidence；Notes = Processed / Evolving Knowledge；
- Retrieve Before Claim，Source Before Note，No Silent Filling；
- Source Changed ≠ Knowledge Changed；
- `sources/index.json` 可删除重建，Registry/Notes 才 durable；
- 标准库关键词/chunk search，当前不加入 vector DB；
- Review 不考 Source 名称，但 answer key 必须通过 grounding preflight；
- 迁移只创建空 Registry、标 `unverified`，不联网或猜 citation。

**Implementation / Validation / Commits**：

| Commit | Increment | Evidence at commit |
|---|---|---|
| `a34f5d1` | Source/Note 架构、Grounding Contract、ADR 与 reference/license review | 设计先于代码 |
| `cf066dd` | Topic Registry、stable IDs、URL/path normalization、status/authority/time | 21 tests |
| `6028327` | hash-based local incremental index、chunk search、delete/rebuild | 25 tests |
| `3f7c507` | Note citation、Sources Section、hash/status/anchor verification | 29 tests |
| `26dd03c` | 五个现有 Skill 的 targeted retrieval、conflict、Review/Practice/Hub 边界 | 37 tests |
| `00c7b1c` | 0.5～0.6.2 无损迁移、空 Registry、Concept Lazy Grounding、双验证 | 40 tests |
| `62e2763` | P23～P35 协议、P23～P34 自动化 fixture、私人 `.learn` Git 排除 | 48 tests |

**Validation**：P23～P34 分离机械与人工判据；P35 审计真实 Git 对象。自动化证明 Registry、复用、隔离、增量 refresh、citation integrity、Source changed 门禁、offline copy 与 portability；真实 Skill 运行继续检查教学可读性、语义支持性、knowledge obsolescence 和 Survey 速度。

**Remaining Problem / Explicit Limits**：URL 正文不默认缓存；关键词搜索不是语义搜索；verifier 不能证明自然语言蕴含；没有 OCR、UI、数据库、自动 watcher 或全库 refresh。V0.6.3 只进入真实长期使用测试，不自动规划 V0.7。

## V0.6.4 — Guided Learning & Tutorial

**Observed Problem**：V0.6.3 的机械链路可以通过：Prototype 能完整生成、Source 可追溯、state 可恢复。但真实教学仍可能失败——第一次接触的用户不知道怎样读 Prototype；START 结束只得到一组选择；Part B 可以复习，却未必足以在聊天消失后重新学会。这是“mechanical pass, pedagogical fail”的边界，不应靠增加更多代码或更多 Source 掩盖。

**Experiment**：在不破坏 Prototype First / Survey First 速度的前提下，按当前 Scope 自动选择 novice / transfer / fast；只补必要前置；在完整例子和运行核验后提供 5～10 个 Guided 阅读站点；把默认路线持久化为 LEARNING_PATH.md；让“继续”直接路由下一 Lesson；把 Concept Note Part B 升级为有显式质量门禁的 Tutorial Artifact。

**Design Decision**：

- Teaching Mode 是 Scope-local strategy，不是永久人格标签；
- Primer 只补阅读当前 Prototype 所需内容，Preload 继续解释事件角色；
- Prototype 一次性交付，Guided Walkthrough 负责教用户怎样读，不退回逐 Concept 等待；
- mental check 是非阻塞导航，不是 Review evidence；
- Default Path 可被用户覆盖，START 生成路线后停止，不自动 Explain 第一课；
- seen 只表示“地图中见过”，不等于 working 或 mastery；
- Evidence Source 支撑事实，Teaching Source 改善教学顺序，但不能覆盖权威证据；
- Runnable Claims Must Be Run；Runtime Grounding 与 Source Grounding 分开；
- 迁移不扩写旧 Note，不猜 Source role，不伪造 Primer、Tutorial 或 Path；
- Git Learning Sync 仅记录为未来候选，本版不实现。

**Implementation**：

- 新增共同 Guided Learning Contract 与 LEARNING_PATH schema；
- START 增加前置评估、scope-local strategy、Primer、Runtime Verification、Guided Walkthrough 和默认路线收尾；
- Hub 增加 clean-chat “继续”路由；state 增加 teaching strategy、guidance/runtime 状态、learning path path 与 tutorial quality；
- Explain 使用 Tutorial Quality Gate，Part B 保存因果、最小例子、过程、真实输出、代码阅读、有用错误和知识关系；
- Source Registry 增加 evidence / teaching roles，修复 --checked 与默认 unknown 的歧义；
- 标准库 runtime helper 验证 Python import、symbol、compile 和最小文件运行；
- V0.5～V0.6.3 惰性迁移到 V0.6.4，保留未知字段和旧文件字节。

**Validation**：新增 P36～P50。自动化覆盖 mode/state 结构、START 顺序、Learning Path 与 continue route、Source roles/checked CLI、runtime 错误 fixture、seen 语义、旧版迁移和五 Skill 契约；最终完整 suite 为 61/61 通过，五个 Skill 也分别通过 skill-creator `quick_validate.py`。P37/P38/P40/P41/P44 以及自然语言“继续”体验继续要求真实学习者人工验收；字符串存在不能证明教学质量。

**Relevant Commits**：

| Commit | Increment | Evidence at commit |
|---|---|---|
| `75bdffa` | Guided pedagogy、三种模式、Primer、Walkthrough、Tutorial 与 Path 决策 | 设计契约先于实现 |
| `36bafac` | START 自适应前置、运行门禁与 5～10 站 Guided Walkthrough | P36～P39/P48 定向契约测试 |
| `54292f2` | 持久路线、continue、state/source schema、checked 修复与惰性迁移 | learning/source/旧验收及 V0.6.4 路由夹具 46 项通过 |
| `84ab95c` | Tutorial Grade Note、质量门禁与 Runtime Verification helper | P40/P41/P46 及 Skill 边界 5 项通过 |
| `498aff8` | README、学习者 QUICKSTART、P36～P50 与演进说明 | 完整 suite 61 项通过；五 Skill 结构校验通过 |
| `2a4eca3` | V0.6.4 机械验收夹具与 protocol/Skill 契约断言 | 完整 suite 61 项通过 |

**Remaining Problem / Explicit Limits**：教学可读性、Primer 适配、Transfer 类比和 Tutorial 自足性仍需真人长期使用；Runtime helper 目前只覆盖 Python；没有 Git Learning Sync、UI、数据库、OCR、向量库、云同步或自动全库刷新。V0.6.4 止于 alpha，不自动规划或实现 V0.7。

## V0.6.4.1 — Progressive Tutorial Readability

**Observed Problem**：V0.6.4 successfully added Guided Learning and Tutorial Grade notes, but real Note review showed that completeness alone did not create readable tutorials. Large code blocks, dense first screens, and early edge cases caused users to disengage.

真实的 Comparable / Comparator Note 把默认排序、临时排序、两个 sort 入口、TreeSet / TreeMap、lambda、`comparing`、`null`、`reversed` 与 overflow 同时放进第一屏；核心模型形成前就出现完整 Java 示例，同一代码块首次引入 `Comparable`、`Comparator.comparing`、`reversed`、`thenComparing` 和匿名类。代码阅读顺序出现在完整代码之后，Advanced 边界进入主路径，Part C 还重复“用户要求学习什么”。知识大体正确，却更像 Complete Knowledge Record，而不是用户愿意重新打开的 Progressive Tutorial。

**Experiment / Design Decision**：保留 V0.6.4 的教学架构和 Tutorial Self-Sufficiency，只改变知识第一次出现的顺序与粒度。

- Progressive Disclosure：一个问题、一个人话模型、一个小例子、紧邻结果、一句记忆，再增加下一个 idea；
- First Screen Rule：先说明解决什么、只学哪 2～4 件事、学完能做什么、什么暂时不用学；
- Reading Layers：Core 建立可继续课程的核心模型，Common 放高频变化，Advanced 后置边界与 legacy；
- Progressive Code：教学片段通常为 3～12 行，一个 Step 主要增加一个 idea；超过约 15～20 行先判断是否应拆分；
- Full Code Separation：完整 runnable implementation 留在 `prototype/`，Note 先给阅读顺序和路径；
- Stop Point：明确 Core 读到哪里就足够继续，降低“整篇必须读完”的压力；
- Quick Review 后置为已学后的压缩恢复，Part C 只保存真实误解、踩坑、Practice 错误和有效纠正模型；
- Teaching Source 用于学习教学顺序与示例策略，不复制第三方教程，也不能代替事实证据。

**Implementation**：

- `PRINCIPLES.md` 与 `GUIDED_LEARNING.md` 增加 progressive disclosure、First Screen、reading layers、Stop Point 和 small-step code 契约；
- `learn-explain` 在聊天教学阶段就连续使用 `Problem → tiny example → explanation → result → next idea`，但不在每个小 Step 等用户；
- `learn-start` 保留 5～10 个 Guided Walkthrough 站点，把每站压缩为看哪里、一句理解、为什么与暂时忽略；
- `NOTE_SCHEMA.md` 把 Part B 明确为 Progressive Tutorial，并保留因果、过程、结果、错误与知识关系；
- V0.6.4 及更早的 Note 在迁移中保持原字节；只有重新 Explain、重新学习或显式 refresh 才做 content-preserving Lazy Tutorial Readability Upgrade；
- 新增 P51～P61 与 Comparable / Comparator regression fixture，把完整 `SortingDemo` 留在 Prototype，并由官方 Java API 文档支撑事实层。

**Validation**：完整自动化 suite 为 73/73 通过；五个现有 Skill 均通过 `skill-creator` 结构校验；Comparable / Comparator Prototype 由 `javac 17.0.20` 编译并实际运行，四段输出与 Note 紧邻的结果一致；fixture 的 S001～S004 citation closure 通过。自动化只验证结构、迁移、代码分离、链接、版本与可运行事实，P51、P53、P55、P57、P61 的真人可读性判断仍为 pending human validation。

**Relevant Commits**：

| Commit | Increment | Evidence at commit |
|---|---|---|
| `a2235fa` | Progressive disclosure、First Screen、reading layers 与 Teaching Source 教学边界 | 61 tests；共享契约定向检查 |
| `cd5387e` | Explain small-step flow、continuous teaching、Stop Point 与短 Walkthrough | 18 定向 tests；两个 Skill 结构校验 |
| `59a3fd0` | Progressive Note schema、Personal Evidence cleanup 与 0.6.4 lazy migration | 62 tests；五个 Skill 结构校验 |
| `3d96150` | P51～P61、静态可读性判据及 Comparable / Comparator runnable fixture | 73 tests；Java 编译运行；citation verification |

**Remaining Problem / Explicit Limits**：代码块长度、章节顺序和 prototype link 可以机械检查，但“有阅读动力”“更好懂”“5～10 分钟能学会”不能由自动测试最终证明。该补丁没有新增 Skill、UI、Git Learning Sync、数据库、向量数据库、Source Engine、Review Algorithm、并发系统或 daily log。版本止于 V0.6.4.1-alpha，不自动开发 V0.6.5。

## V0.6.4.2 — Adaptive Teaching Artifact

**Observed Problem**：V0.6.4.1 已能把 Tutorial 拆成较短的 Progressive Steps，但系统仍隐含采用“先生成完整 Prototype，再从成品中抽取教学片段”。这使单 API、局部机制和纯概念 Scope 承担无关代码、目录与跨文件导航。

**Experiment**：在不改变五个 Skill、Survey First、Progressive Tutorial、Source Grounding 或 Runtime Verification 的前提下，把教学载体从固定 Prototype 改为 Scope-local selection：Micro Example、Incremental Example、Diagram / Table / Analogy、Mixed 或 Complete Prototype。Runnable Teaching Example 与 Durable Prototype 分离，只有 Integration、Practice 复用或明确长期价值才持久化。

**Design Decision**：

- Smallest Useful Learning Artifact First；
- Artifact Before Architecture；
- Runnable Does Not Mean Complete；
- No Navigation Tax；
- Complete Prototype Only When Integration Matters；
- One Requirement → One New Idea；
- `prototype_status: not_applicable` 是纯概念或 ephemeral example 的合法完成状态。

**Validation**：P62～P77 的机械判据和固定 fixtures 通过；Comparable / Comparator Java harness 与 RAG integration fixture 均真实运行。P78 明确保留为真人门禁。版本开发历史只有一个 Git commit `ced22a7`，因此不能把它描述成细粒度增量历史。

**Observed Real-Usage Result**：在一个全新的计算机网络 Topic 中，系统为网络分层选择 Diagram / Table / Analogy，为 TCP 三次握手选择 Diagram，为 TCP vs UDP 选择 Table，并且没有强制创建完整网络项目。真人反馈确认 Artifact layer 明显改善，No Navigation Tax 与非 Prototype-first 方向基本成立。

**Observed Failure**：同一实验生成的 `network-layering.md`、`tcp-connection.md` 与 `tcp-vs-udp.md` 在聊天中勉强可跟随，但脱离聊天后仍不像一篇愿意继续阅读、能够独立重学的初学者教程。TCP Core 在一次 Lesson 中同时引入连接、ISN、SEQ、ACK、SYN 占序号、旧 SYN、half-open、全双工、TIME_WAIT、2MSL、CLOSE_WAIT 等多个独立模型；TCP vs UDP 又以完整差异表作为第一次入口。系统把章节数量误当成 Cognitive Scope，并把 AI 自检的 Tutorial 完成误当成人类可重学性。

**Design Interpretation**：

- Artifact size 不等于 cognitive scope；载体变小后，Lesson 仍可能一次倾倒太多认知变化；
- 聊天分页暂时掩盖了静态 Note 的信息密度与阅读摩擦；
- Comparison table 适合理解后的压缩，不适合默认承担首次建模；
- `selected_depth: interview` 控制最终覆盖范围，不应控制 Core 第一屏密度；
- Explain delivery、user understanding、practice、validation 是不同证据层；
- AI 可以验证结构合规与 self-sufficiency candidate，不能自动证明 human relearn passed。

**V0.6.4.3 Decision**：保持 V0.6.4.2 Artifact Selection 不变，只增加 Problem Before Taxonomy、One Cognitive Change、Cognitive Load Budget、Learning Bridge、Learner Surface、Summary After Understanding 与 Honest Tutorial Validation。Concept 仍是一份 Living Note；必要时在同一 Note 内分成 sub-lessons。旧 Note 只在真实 Explain / refresh 时 Lazy Upgrade，不批量重写，也不猜测旧 confidence、understanding 或 human validation。

**Human Gate**：V0.6.4.3 将使用 clean conversation + `.learn` only 的 Human Relearn Gate。自动化只能证明候选结构，不能把该 Gate 标为 PASS。

**Relevant Commit**：`ced22a7` (`feat: add v0.6.4.2 adaptive teaching artifacts`)。

## V0.6.4.3 — Lesson Narrative & Learner Surface

**Root Cause**：V0.6.4.2 解决了“用什么载体教”，但没有约束“载体选定后按什么认知顺序教”。旧契约把 Part / Level / Core 章节当成了 Scope 代理，一个章节仍可同时倾倒多个独立模型；同时 `tutorial_quality.status: complete` 把机器可检查的交付完成与真人能否脱离聊天重学混在一起。

**Implementation**：

- 引入 One Cognitive Change 与 Cognitive Load Budget；beginner Core 的最小单位是“学前模型 → 学后模型”，不是固定章节数、字数或术语数。概念过大时在同一 Living Note 内分成 sub-lessons，不拆第二份 canonical Note。
- Explain 改为 Assessment → Position → Cognitive Scope → Main Problem → Narrative Plan → 原 Artifact Selection → Model / Artifact / Result → Minimum Usable Mental Model → Natural Stop → Summary / Optional Layers。Comparison 先用两个场景推导 trade-off，表格后置；Interview 只扩展 Stop 后的深层。
- learner-facing Note 使用自然标题，不再要求 Part A / B / C、Level 1 或 Tutorial Artifact 主导导航；无内容章节不显示。Quick Review、summary、大表、Sources 与 Change Log 均在理解及 Stop 之后。
- Learning Bridge 只在 `.learn` 有真实 prior evidence 时使用并保存 evidence basis；Teaching Source 可帮助选择问题入口、认知负荷与 Deferred 边界，但不替代 Evidence Source。
- state 分开 `teaching_delivery / understanding / practice / review`。medium / high confidence 需要 demonstrated understanding、verified practice 或 validated review；单纯 Explain delivery 不再自动提升掌握。
- Tutorial 验证分为 `structural_status`、`self_sufficiency_status` 和 `human_validation`。AI 最多写 structural passed + self-sufficiency candidate + human not_tested。Review 中的教程缺口使用 append-only `tutorial_issues`，不自动变成 learner weak area。

**Migration**：`0.6.4.2-alpha → 0.6.4.3-alpha` 只升级 schema 并保持安全结构；旧 Markdown、Prototype、Practice 与 Review 保持原字节，旧 `tutorial_quality.status` 原样保留为 legacy，不推断 `learning_evidence`、split quality 或 human passed。只有真实 Start / Explain / refresh 才对相关 Note 执行 Lazy Narrative Upgrade。

**Validation**：P79～P97 新验收包含 19 项自动测试与三类 Gold：TCP 三次握手流程、TCP vs UDP 对比、Comparable / Comparator 编程。Java harness 真实编译运行，V0.6.4.2 RAG Integration Complete Prototype 真实运行。全量回归为 106/106 通过，五个 Skill 均通过 `skill-creator` 结构校验。机械验收不宣称人类有效；P97 Human Friction / Relearn Gate 明确保持 `NOT RUN`。

**Relevant Commits**：

| Commit | Increment |
|---|---|
| `47dfcf6` | 记录 V0.6.4.2 真人教程失败与证据边界 |
| `2604646` | Cognitive Scope、One Cognitive Change、MUM 与 Narrative 共享原则 |
| `dcd5e5f` | Problem-first Explain、Learner Surface、Learning Bridge 与相关 schema |
| `36d6d2a` | delivery / mastery 分离、split Tutorial Validation 与无推断迁移 |
| `26fb8e1` | P79～P97、三类 Gold、编程与 Integration regressions |

**Remaining Limits / Human Gate**：当前结果是 **Mechanical Ready + Human Gate Pending**。P97 必须由真实学习者在原聊天不可用时，只使用 state、Concept Note、Learning Path 和 Sources metadata 执行；在此之前不得报 human passed。本版未新增 UI、数据库、向量库、Source Engine、Agent / Skill、Git Learning Sync、Review Algorithm 或自动全库改写，版本止于 V0.6.4.3-alpha。

## V0.6.4.4-alpha — Dialogue-First & Resource-Orchestrated Learning

**Observed**：跨模型、跨对话仅依靠 `.learn` 恢复同一个计算机网络 Topic 的真人实验已经成功。原聊天不是恢复依赖，Topic isolation、持久化和 Git 也没有暴露新的结构性故障。新的失败发生在第一次教学表面：部分运行把聊天压缩成一个核心模型和文件导航，却在持久化阶段生成明显更完整的 Note。

**Run-scoped observation**：在这次具体 Scope 的真人运行中，Sol 表现出很强的持久化行为，但对话教学偏薄；Terra 的对话教学相对更完整，但 Note 仍比聊天多承载了核心解释。这不是模型绝对排名，只说明同一 Skill Contract 允许不同模型把 Note 当成优化目标。

**Finding**：Persistence became the optimization target. 系统虽然要求 Learning First, Persistence After，却只约束了写文件的时间，没有约束 Core 教学必须先在用户可见对话中发生。于是 Source retrieval 和 Note synthesis 可以在屏幕后第一次发现、扩展并教授主要认知单元。

**Root Cause**：Core teaching could still first appear during Note synthesis. Tutorial self-sufficiency 只保证 Note 脱离聊天可重学，没有对称保证 Dialogue 不依赖未来 Note 才完成当前教学，也没有 `Note Core CU ⊆ Dialogue Delivered CU` 的生命周期门禁。

**Decision**：Conversation becomes a first-class teaching surface. `learn-explain` 必须先完整交付 Dialogue Core，通过 Conversation Sufficiency Gate，才允许持久化；Note Core 只能从本轮已交付 Cognitive Units 中综合、压缩和重排。持久化发现的新 Major CU 必须 Deferred，或最多回到对话补教一次，不能静默扩张 Core。

**Resource decision**：AI 不需要用临时 Markdown 替代所有优秀教程。Start / Explain 在 Artifact Selection 之外增加轻量 Teaching Surface Selection：简单 Scope 默认 AI-native；官方章节、优质文章、视频动画或可运行资源只有在 teaching gain 明显高于导航与时间成本时才进入 Guided Resource。AI 仍负责前置、聚焦、忽略范围、回来后的补洞与综合；资源是 teaching input，不替代 Evidence Source，也不替代 `.learn` 中可重学的核心模型。

**Positioning**：`.learn` 的正式定位是 **Personal Learning Memory + Relearning Layer**，不是 complete replacement textbook。系统组合是 **AI Tutor + Best Teaching Surface + Persistent Personal Learning Memory**。

**Human evidence boundary**：本节只记录已经发生的跨模型恢复与教学偏薄观察。Dialogue First-Learn、Note Relearn、Cross-Model Pedagogy 和 Resource Guided 效果仍需新的真人实验；机械实现与自动测试不得将它们写为 PASS。

**Implementation**：`learn-explain` 的主链改为 Main Problem → Teaching Surface Selection → Targeted Sources → user-visible Dialogue Teaching → MUM → Natural Stop → Conversation Sufficiency → Cognitive Parity → Persistence Fidelity → Note。内部 CU trace 只存在于当前 Explain 生命周期，要求 `Note Core CU ⊆ Dialogue Delivered CU`；不写入聊天 ID、transcript、prompt 或 provenance database。持久化只能综合、组织、压缩、澄清措辞和引用；新 Major CU 必须 Deferred，或最多回到可见 Dialogue 补教一次。

**Resource orchestration**：Start / Explain 可以选择 AI-native、Official-doc Guided、Article-guided、Video-guided、Interactive / Runnable 或 Mixed。简单 Java API Gold 保持 AI-native Micro；TLS fixture 允许 visual guidance，但 Note 仍保存 certificate authentication、key agreement、symmetric transport；RAG / LangGraph Integration 继续允许 Complete Prototype。普通 Explain 默认 0～1 个主教学资源；Guided Resource 需要 Before / Scope / Focus / Ignore / Carry Questions / After，用户拒绝时切回 AI-native。

**Review / Hub**：Review 区分 `user_knowledge_gap`、`dialogue_teaching_gap`、`note_relearning_gap` 与 `resource_selection_gap`，后三类不改变 learner confidence / schedule。Hub 继续只从 `.learn` 恢复，并分开显示 teaching delivered、Note available 与 human relearn validation；不读取原聊天。

**Migration**：`0.6.4.3-alpha → 0.6.4.4-alpha` 仅升级 state、index、Source Registry / Index 的 schema。Markdown、Prototype、Practice、Review 与 Source materials 保持原字节；不回溯聊天、不伪造 `dialogue_delivered`、不增加 teaching-surface state、不批量注册资源或缩短旧 Note。新 Explain / refresh 才启用本版合同。

**Mechanical validation**：P98～P115 增加 20 项 V0.6.4.4 自动测试，覆盖显式 CU subset、Dialogue richer、No New Core、Note failure、AI-native / Official / Article / Video / Integration surface cases、No Link Dump、用户拒绝、Evidence / Teaching 分离、两模型真人模板、chat-agnostic migration 与 P97 / P115 保留；另有 video metadata round-trip。全量回归为 **131/131 passed**；五个现有 Skill 均通过 `skill-creator` 的 `quick_validate.py`（Windows 使用 Python UTF-8 mode 读取中文文件）。自动结果不宣称真人教学有效。

| Commit | Decision |
|---|---|
| `20b5bc6` | 记录跨模型恢复成功与 Dialogue 偏薄的真实失败，不做模型绝对排名 |
| `f42c829` | Conversation primary、Sufficiency / Parity / Fidelity gates |
| `f377ca7` | Teaching Surface Selection、Guided Resource 与 video metadata |
| `d471bab` | Review 四类 gap、Hub chat-agnostic 边界、Practice 不扩张 |
| `a6a4dc8` | 0.6.4.3 → 0.6.4.4 Lazy Migration |
| `3e9d2ab` | P98～P115 fixtures、协议与真人模板 |
| `6798753` | README / QUICKSTART 新定位与 Skill contract regressions |

**Human Gates**：Dialogue First-Learn **NOT RUN**；Note Relearn **NOT RUN**；Cross Model **NOT RUN**；Resource Guided **NOT RUN**。机械实现已经可以开始 human alpha，但不能报告这些 Gate PASS。

**Known Limits**：AI 无法机械证明“教会”；Dialogue / Note 语义包含不能靠字符串测试；外部博客 / 视频质量、Resource ROI 与跨模型稳定性仍需真人实验；资源可能失效；不保存完整第三方资源；不保证 AI 教程替代专业课程；本版仍不是最终学习系统。

## V0.6.4.4.1-alpha — Lesson Cohesion & Pace Guard

**Real Pace Failure**：B+ Tree 真人学习路线被切成五个串行 Lesson。其中“高扇出降低树高与页 I/O”和“有序叶子支持范围扫描”共同回答“为什么数据库索引常使用 B+ Tree”，却被拆开并额外征收一次“继续”。第一课停止时，承诺的能力仍缺关键一半。

**Root Cause**：`One Cognitive Change at a Time` 被误执行为 `One Cognitive Change = One Step = One Lesson = 一次继续`。正确层级是 Cognitive Step 控制单次认知负荷，Lesson 负责形成一个完整可用能力，Knowledge Map 负责细粒度定位与连接。

**Decision**：新增 Lesson Cohesion Pass、Target Capability、Required Cognitive Units、Capability Closure Gate 与 Necessary Consequence Rule。一个 Lesson 可以连续包含多个紧密依赖 Steps；Same Topic 不足以合并 Target Capability 不同的能力。每次必需“继续”必须换来新的独立能力。

**Core vs Optional**：Learning Path 以最小 `Core Route / Optional Deepening` 表达当前 Target 的首次能力边界。`state.next_action` 优先下一 Core；Core 完成后先报告完成，不自动进入 Optional。Optional 是 goal-relative，可在深度面试、明确深入或 Practice / Review 暴露缺口时提升为 Core。

**B+ Tree Gold**：Java 后端首次学习的 planning fixture 将 page fanout + leaf range scan 合并为“为什么数据库索引常用 B+ Tree”；InnoDB 查询路径与联合索引 / 最左前缀保持独立；页分裂、UUID vs 自增、主键长度和写路径 trade-off 默认 Optional。测试不要求固定标题数，只验证能力闭环与路由。

**Migration**：`0.6.4.4-alpha → 0.6.4.4.1-alpha` 严格 Lazy。只升级 JSON schema；不合并旧 Notes，不删除旧五课，不改写历史 Path，不猜旧 Lesson 边界，不改变旧 next action。新规则只在新 Topic、新 Path、明确 refresh 或继续尚未完成路线时作用。

**Mechanical Validation**：V0.6.4.4.1 新增 11 项 Pace / Migration 测试；全量 **142/142 passed**。五个现有 Skill 全部通过 `skill-creator` quick validation。Human Pace Gate 使用新 Topic，当前诚实记录为 **NOT RUN**；B+ Tree planning simulation 不冒充真人学习。

### Pedagogy Freeze Policy

V0.6.4.4.1 机械测试、B+ Tree Gold 通过且没有 Blocking defect 后，V0.6.4 教学架构冻结：

- **P0 — Blocking Failure**：`.learn` 数据损坏、Topic 无法恢复、Skill 无法继续、Note 丢失、migration 破坏、runtime / persistence 致命 bug，立即修复。
- **P1 — Repeated Pedagogical Failure**：同一教学失败至少在两个不同 Topic 的独立真实学习中重复出现，才进入架构修复；单案例进入 Backlog。
- **P2 — Polish / Preference**：标题、长度、例子美观、单模型小差异或可再压缩等全部 Backlog only，不阻塞 V0.6.5。

普通观察记录在 [PEDAGOGY_BACKLOG.md](PEDAGOGY_BACKLOG.md)。不继续开发 V0.6.4.4.2 或 V0.6.4.5；下一 Roadmap 是 V0.6.5 Learning Repository / Git Sync。

### V0.6.4 Exit Criteria

V0.6.4 不追求完美教学。退出条件是：

1. 可以快速建立 Topic 地图；
2. 可以根据 Scope 选择合适 Teaching Surface / Artifact；
3. Dialogue 本身可以完成当前教学；
4. Note 可以跨对话重学；
5. `.learn` 可以跨模型恢复；
6. 路线不会明显过细或明显知识倾倒；
7. 状态不伪造掌握；
8. Source / Runtime 有 grounding；
9. Resource 可以辅助但不甩锅；
10. 没有 Blocking defect。

本补丁的机械证据满足上述工程退出条件；真人 Gate 未运行的部分继续保持诚实标记，不据此延长 V0.6.4 架构迭代。

## V0.6.5-alpha — Personal Learning Repository & Git Versioning

**Observed**：`.learn` 已经可以在干净对话与不同模型之间恢复；conversation 不再是长期事实源。

**Observed**：project-local persistence 对长期、多 Topic、跨项目的个人知识系统已经不够；学习记忆的生命周期长于任何一个 source-code project。

**Design interpretation**：System Repository、Personal Learning Repository 与 Current Work Project 必须分离。公开 system repo 不包含用户真实 `.learn`；Personal Repository 默认 private，一位用户只有一份 machine-configured Learning Home，同时保留显式 project-local override。

**Decision**：引入独立 Personal Learning Repository 与 machine-local discovery。固定顺序为 explicit → current → bounded parent → `LEARN_HOME` → platform config；找不到时要求显式初始化，不静默创建多个 homes。

**Decision**：automatic meaningful local commits, explicit remote sync。Start / Explain / Practice / Review / real refresh 在完整 persistence 与 validation 以后，各自最多一个 commit；timestamp/cache-only 不 commit。Git unavailable / author missing / commit failure 与 learning success 分离。

**Decision**：Synthesis syncs; raw materials stay local by default。Canonical state、Notes、Paths、evidence、Journal 与 Source Registry tracked；Source index/cache、backups、runtime outputs 与 raw third-party materials ignored/local-only。Source `sync_policy` 只允许 `tracked / metadata_only / local_only`。

**Decision**：candidate-only Secret Guard 是 automatic snapshot hard gate；显式 path staging 禁止 `git add .`。Remote operations 没有自动 push、background daemon、scheduler、hard reset、force push 或 automatic side selection。

**Decision**：Recovery 是正式能力。V0.6.5-alpha 优先 confirmed file-level restore：先备份当前文件，再从历史恢复并运行 learning/source validation；失败则由 backup 回滚。整库 hard reset 不在本版范围。

**Decision**：Pedagogy remains frozen。Git commit count 不成为 mastery evidence；不改变 Survey、Dialogue、Lesson Cohesion、Capability Closure、Practice、Review、Knowledge Map、Source/Runtime Grounding 或五 Skill 边界。

**Human Gates**：Personal Repo Daily Use、Git History Readability、Recovery Usability、Cross-project Resume、Cross-device Simulation、Raw Material Safety 均为 **NOT RUN**。自动测试不得改成 PASS。

## Major Architecture Decisions

| Question | Decision | Evidence |
|---|---|---|
| 为什么先 Survey First？ | 先建立完整森林和最小核心链，再由用户选择深度，避免第一遍线性深挖 | `TEST_PROTOCOL.md`、V0.5 principles |
| 为什么拆成 5 个 Skills？ | 初始化、解释、操作、检验、导航的触发条件和停止条件不同；拆分可防止行为吞并 | `shared/PRINCIPLES.md`、Skill contract tests |
| 为什么 `.learn` 是事实源？ | 聊天可消失；相对文件能复制、审计、恢复，无需服务 | P2/P6/P34、`INDEX_SCHEMA.md` |
| 为什么不用数据库？ | 当前规模需要 portable human-readable data 与原子文件合并，数据库会扩大部署边界 | README、Source/Note ADR |
| 为什么 Sources 与 Notes 分离？ | Evidence 和 synthesis 的身份、刷新、编辑与归档周期不同 | `0001-source-note-separation.md` |
| 为什么不用向量数据库？ | 当前本地资料可用 hash + keyword/chunk search 验证；没有证据证明 embedding 必需 | `SOURCE_SCHEMA.md`、P26 |
| 为什么 optimistic concurrency？ | 多会话必须合并非冲突增量并拒绝同字段/同 Section 静默覆盖 | P18～P21、`learning_data.py` |
| 为什么不用精确遗忘曲线？ | 没有可靠个人参数；离散阶梯可解释、可测试、不会伪精确 | `STATE_SCHEMA.md`、P5 |
| 为什么 Source index 可重建？ | Cache 只优化检索，不能成为唯一证据；删除后由 Registry + local files 恢复 | `SOURCE_GROUNDING.md`、P26/P34 |
| 为什么 Tutorial 要分阅读层？ | 自足不等于全部同时出现；Core 先建立模型，Common / Advanced 保存完整性而不争夺第一屏注意力 | `NOTE_SCHEMA.md`、P51～P61 |
| 为什么用 Cognitive Change 而不是章节数限制 Scope？ | 一个章节可以隐藏多个独立模型；“学前 → 学后”能直接检查本课是否只建立一个主要变化 | `GUIDED_LEARNING.md`、P80～P81 |
| 为什么 delivery 与 mastery 必须分开？ | AI 交付完教程只证明内容已出现；掌握必须来自学习者理解、实作或复习证据 | `STATE_SCHEMA.md`、P88～P90 |

## Reproducing the Audit

```text
git log --oneline --decorate --graph
git log --stat
git show c26d70a:README.md
git show 02cf6e9
python -B -m unittest discover -s tests -v
```

每个列出的 SHA 都应由本仓库 `git log` 返回。没有 SHA 的早期版本只属于文档回顾，不属于 Git 可验证记录。
