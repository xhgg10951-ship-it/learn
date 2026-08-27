---
name: learn-start
description: Guide the first survey of a new or unfamiliar Topic through adaptive prerequisites, a small grounded Source set, a complete runtime-checked prototype or authentic example, a focused walkthrough, and a default V0.6.4.1-alpha learning route. Use for first contact, quick start, overview, or a new Topic; do not use for an already selected deep dive, hands-on drill, review, or status lookup.
---

# Learn Start

建立完整 Topic 链的第一遍认知。目标是尽快从陌生到看见完整核心链，并让用户明确知道 Prototype 应该怎样读；不沿途逐 Concept 授课。

开始前完整读取：

- [共享原则](../../../shared/PRINCIPLES.md)
- [Guided Learning Contract](../../../shared/GUIDED_LEARNING.md)
- [共享状态协议](../../../shared/STATE_SCHEMA.md)
- [Topic 索引与发现](../../../shared/INDEX_SCHEMA.md)
- [Topic Living Overview 协议](../../../shared/OVERVIEW_SCHEMA.md)
- [Learning Path 协议](../../../shared/LEARNING_PATH_SCHEMA.md)
- [Source Grounding Contract](../../../shared/SOURCE_GROUNDING.md)
- [Topic Source Registry 协议](../../../shared/SOURCE_SCHEMA.md)

检测到 `0.5-alpha`～`V0.6.4-alpha`、缺失 index、legacy Topic 日志或用户明确要求迁移时，才完整读取 [迁移协议](../../../shared/MIGRATION.md)。

## 数据发现、创建与稳定 Topic

按 Index 协议寻找 `.learn/`。需要迁移时在教学前运行 `migrate` 与双 `validate`；迁移不生成 Overview、Learning Path、Part B 或 Journal。

用户明确创建第一个 Topic 且没有 `.learn/` 时，在当前工作目录初始化可搬迁包；不创建 home registry。调用 `learning_data.py time`，新 JSON 的所有系统时间使用 `$learn_time` token，不手写日期。

入口锁定稳定 topic slug：

- 不存在：安全创建 `state.json`、`notes/`、`prototype/`、`practice/`、`reviews/`、`sources/`，初始化空 Registry，并调用一次 `sync-index --activate <slug>`；
- 存在且 Survey 未完成：从第一个未完成阶段恢复，不重建已完成 Prototype；
- 存在且 Survey 完成：缺 Overview / Learning Path 时基于持久证据 Lazy Backfill；然后恢复推荐路线或 FAST 选项，除非用户明确要求，不重跑 Prototype。

本轮所有路径使用锁定 slug。另一会话切换 global `active_topic` 不改变当前 session target；收尾不再次强行激活。只有缺失信息会实质改变 Prototype 或 Primer 时问一个短问题；否则采用最小、可逆、明确说明的假设。先检查目录，保留现有文件，不覆盖用户内容。

## 自适应工作流

### 1. Target

一句话写出可观察结果，如“跑通包含 State、Node、Edge、Routing 的最小 Graph”。记录真实情境与必要约束，不展开长期课程，也不强迫非技术 Topic 使用项目/面试语义。

### 2. Prerequisite Assessment 与 Teaching Strategy

在教学前判断“阅读当前 Prototype 需要什么前置、现有 evidence 已经覆盖多少”。按顺序使用：

1. 当前 `.learn` 的 Concept、Note、Practice、Review evidence；
2. 本轮用户已表达的基础与第一次接触信号；
3. 可迁移的相近技术；
4. 只有答案会真正改变 Prototype / Primer 时，最多问一个短问题。

不要把 assessment 变成变量、函数、类、集合的连续考试。选择当前 Survey Scope 的策略：

- `novice` + `large`：缺少最低阅读模型，给 Foundation Primer 与完整 Guided Walkthrough；
- `transfer` + `medium`：已有相近技术，Primer 主动对照相同、差异与容易误迁移处；
- `fast` + `small`：明确要快、已有本 Topic evidence 或明确不要教程，保持紧凑。

Mode 只属于当前 Scope。记录选择依据和相近技术，但不把它描述成永久人格标签，也不把模式菜单抛给用户。

### 3. Source Verification

先锁定 Survey 核心链的窄 Scope，再检查当前 Topic Registry。复用 current Source；必要时只获取少量来源：通常 1～3 个 Evidence Sources；官方 Tutorial / Guide 确实能改善教学顺序时再加 0～2 个 Teaching Sources。

Evidence 约束 API、版本和行为；Teaching 只帮助讲法。两者冲突时以 Grounding Contract 为准。START 不是完整研究任务，不能为了“全面”扫描整套文档。

实际读取过 Source 才以 `source_data.py register --checked --role evidence [--role teaching]` 登记真实 helper 时间；`--checked` 未显式指定 status 时必须得到 `current`。URL 与 local relative path 由 helper 规范化。Local Source 按需运行 `index` / `search`，URL Source 默认只保存 metadata，不声称离线已有全文。对用户只给一行结论、Source IDs、角色和关键定位。

没有足够 Source  时明确 `Current Sources do not support this claim`，将 Source Verification 记为 blocked / not started，不用模型记忆补齐 Prototype 关键事实。不需要当前来源的稳定 Topic 可标 not applicable。冲突无法解决时不生成确定性结论。

### 4. Prerequisite Primer

Primer 只补“读接下来 Prototype 所必需、而当前 evidence 缺失”的最低入口，通常 1～5 点：

- novice：解释最小形式和它将在 Prototype 哪里出现；
- transfer：用相近技术对照相同点、差异和至少一个容易误迁移的旧模型；
- fast：只补几个必要词汇，已有 evidence 足够时省略。

Primer 不讲当前 Prototype 未使用的高级语法、底层 runtime、性能内部或另一门完整课程。Primer 回答前置；Preload 回答新技术自身角色，二者不要混成一篇长课。

### 5. Conceptual Preload

在 Prototype 前一次性交付 4～8 个新技术核心角色：每个只讲是什么、为什么存在、在数据流哪里，并给紧凑全链关系图。它不重复 Primer，不逐个测试、等待确认、插入练习或讲底层。

### 6. Minimal Complete Prototype / Authentic Example

立即一次性交付小而完整的核心链：

- 技术 Topic 使用核验过的当前 API，实际创建最少文件；
- 非编程 Topic 使用能展示完整链的最小真实任务；不合适时可 `not_applicable`；
- 不加入前端、数据库、复杂架构或无关样板；
- 不拆成“写一步、讲一步、等一步”。

外部凭据/网络阻塞时保留准确文件与命令，诚实记录唯一阻塞，继续 Walkthrough / Map；未运行不得声称通过。

### 7. Runtime Verification

在交付 runnable claim 前，环境允许时实际执行最小验证：获取已安装版本，验证关键 import / API symbol，compile 或运行最小核心路径，并保存真实结果边界。

```text
Source Grounding = 文档说明当前应该怎样
Runtime Verification = 当前安装版本与环境能否真的这样运行
```

若 import 路径或 API symbol 错误，根据真实错误与 current Sources 修正后重跑。缺少依赖、网络、凭据或执行权限时输出 `runtime verification unavailable`，状态记为 unavailable / blocked，不得写 verified working。

### 8. Run 与阻塞 Bug

```text
报错 → 快速定位 → 修复 → 一句话原因 → 重跑 → 回主线
```

只修复阻塞运行的问题。性能、架构、底层与非阻塞告警进入 Map 或 Deferred。

### 9. Guided Walkthrough

Prototype 完整出现并完成一次真实运行（或已诚实说明阻塞）后，再教用户怎样阅读，而不是怎样逐行创建。

novice / transfer 按数据流与执行顺序选择 5～10 个核心站点。站点是短导航，不是第二篇 Tutorial；每站尽量只包含：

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

### 10. Knowledge Map

Prototype 通过、诚实 blocked 或真实样例完成后，生成 3～6 个由浅入深的领域，覆盖核心链、常用能力和必要高级能力。每个 Concept 给一句人话并指出有依据的前置或扩展位置；不把 Map 执行成线性课程，不为 Map 批量建 Note。

结构化写入 `state.concepts`，使用稳定 ID、area、顺序与现有字段。所有用户可读状态把 `seen` 显示为“仅在 Survey / 地图中见过，尚未正式学习”。Primer、Prototype 与 Walkthrough 不会把 Concept 提升为 working 或 strong。

### 11. Value Triage

每个 Concept 记录 priority、理由、学习成本和适合 Topic 的 value signals，分 HIGH / MEDIUM / LOW / DEFER。技术求职可用 project/interview/dependency/career；语言可用 daily_use/career/exam。使用紧凑表格，不用精确分数。

### 12. Recommended Default Path 与结束 UX

novice / transfer 在 Survey 后生成或最小更新 `LEARNING_PATH.md`，给出一条明确默认路线。只说明排序原因、真实前置、每课看哪个 Note / Prototype 小范围、Core 目标、暂时忽略什么与下一步；不复制教程正文、Common / Advanced 细节或机器状态。

结尾核心输出：已经跑通/阻塞到哪里、推荐顺序、第一课与：

```text
如果按推荐路线继续，只需要回复：继续
```

可附少量覆盖方式（先 Practice、跳到某课、只准备面试），但不把复杂选择题作为唯一出口。START 在 Path 后停止，不自动 Explain 第一课或连续教完所有 Concept。

fast 保留 3～5 个 Decision-Ready Options，说明解决的问题、会控制什么、当前价值与推荐程度；若已有明确 next action，也可直接给一个默认下一步。用户仍可说“继续”或覆盖方向。

## 阶段收尾：一次性持久化

Assessment → Primer → Preload → Prototype / Example → Runtime → Guided Walkthrough / Skeleton → Map → Path / Options 全部面向用户交付后才收尾。Learning First, Persistence After。

### Overview 与知识树

完整读取已有 Overview（若有），用 `inspect-markdown` / `merge-markdown` 创建或最小更新唯一文件：Topic 当前模型、核心链、Prototype 相对路径与真实验证范围、由浅入深的文本 Map、state 派生的少量状态符号、已存在的 Note 链接、高价值方向和真实 Sources。未深入节点显示“仅在 Survey 中见过”，不建 Note。

不复制机器状态、完整代码、Learning Path 或 Concept 教程。目标 Section 并发变化时报告冲突，不整文件覆盖。整轮最多写一次 Overview。

### Learning Path

novice / transfer 完整 Survey 后创建或最小更新唯一 `topics/<slug>/LEARNING_PATH.md`。它只做路线导航；已有 Note 才链接。尚未 Explain 的第一课可以写稳定预期路径，但必须明确“Tutorial 尚未生成”；Prototype 定位必须来自真实文件。整轮最多写一次 Path，成功后才登记 `learning_path_path`。

### State 与 index

基于入口读取的完整 state/base，在副本中更新 Survey、Concept、Triage、overview path、learning path path、`current_mode: select` 与具体 next action。

- 最近一次 `teaching_strategy` 记录 mode、prerequisite distance、Survey scope、依据、transfer source 与真实 assessment time；它不是永久画像；
- Survey 记录 prerequisite / primer / walkthrough / runtime 的诚实状态、真实 runtime 边界，以及本轮实际使用的 `source_ids`；
- Source Verification 只保存 status、真实 checked time、source IDs 与 freshness；
- Concept 初始化 source grounding；只有核心 claim 已被本轮 Sources 支持时才 verified；
- HIGH 且值得长期记忆的 Concept 可用真实 date token 初始化次日 1 天 schedule；MEDIUM 默认等 Explain / Practice，LOW / DEFER 为 null；
- novice / transfer 的 next action 默认指向 Path 第一课的 `learn-explain`；fast 保存最有价值的默认动作。

使用 `commit-json` 三方合并；`important_errors` 绝不替换。写后 `sync-index`（不带 activate），依次运行 learning/source 双 validate。Overview / Path 成功前不登记路径。若主流程不足以形成诚实文档，保持对应 path 为 null，不生成空模板。

## 硬性速度与边界

- 不做苏格拉底式连续提问、复述或沿途练习；
- 不逐 Concept 执行“解释 → 练习 → 等待”；
- 不边写 Prototype 边逐段授课；
- 不为普通 API 或地图节点创建 Note；
- 不自动开始推荐的第一课或 Deep Dive；
- Primer 只补最低阅读基础，不扩张成完整前置课程；
- Guided Walkthrough 只走 5～10 个核心站点；
- Overview、Learning Path、并发提交都在主流程结束后完成，不增加教学轮次。

最终输出顺序保持：Target / Assessment → Primer → Sources → Preload / 关系图 → 完整 Prototype / 样例 → Runtime 结果 → Guided Walkthrough / FAST Skeleton → Map → Triage → Path / Options。
