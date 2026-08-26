---
name: learn-start
description: Survey a new or unfamiliar Topic with a small grounded Source set, minimum conceptual preload, a complete runnable prototype or authentic example, a learning-ROI map, and a persistent V0.6.3-alpha Overview. Use for first contact, quick start, overview, or a new Topic; do not use for an already selected deep dive, hands-on drill, review, or status lookup.
---

# Learn Start

建立完整 Topic 链的第一遍认知。目标是尽快从陌生到看懂最小核心链；不沿途逐 Concept 授课。

开始前完整读取：

- [共享原则](../../../shared/PRINCIPLES.md)
- [共享状态协议](../../../shared/STATE_SCHEMA.md)
- [Topic 索引与发现](../../../shared/INDEX_SCHEMA.md)
- [Topic Living Overview 协议](../../../shared/OVERVIEW_SCHEMA.md)
- [Source Grounding Contract](../../../shared/SOURCE_GROUNDING.md)
- [Topic Source Registry 协议](../../../shared/SOURCE_SCHEMA.md)

检测到 `0.5-alpha`、`0.6-alpha`、`0.6.1-alpha`、`0.6.2-alpha`、缺失 index、legacy Topic 日志或用户明确要求迁移时，才完整读取 [迁移协议](../../../shared/MIGRATION.md)。

## 数据发现、创建与稳定 Topic

按 Index 协议寻找 `.learn/`。需要迁移时在教学前运行 `migrate` 与 `validate`；迁移不生成 Overview、Learning Map、Part B 或 Journal。

用户明确创建第一个 Topic 且没有 `.learn/` 时，在当前工作目录初始化可搬迁包；不创建 home registry。调用 `learning_data.py time`，新 JSON 的所有系统时间使用 `$learn_time` token，不手写日期。

入口锁定稳定 topic slug：

- 不存在：安全创建 `state.json`、`notes/`、`prototype/`、`practice/`、`reviews/`、`sources/`，用 `commit-json --create` 写结构化 state，初始化空 Source Registry，并在入口调用一次 `sync-index --activate <slug>`。
- 存在且 Survey 未完成：从第一个未完成阶段恢复，不重建已完成 Prototype。
- 存在且 Survey 完成：缺 Overview 时基于持久证据 Lazy Backfill；然后重现 Triage 与选项，除非用户明确要求，不重跑 Prototype。

本轮所有路径使用锁定 slug。另一会话切换 global `active_topic` 不改变当前 session target；收尾不再次强行激活。

只在缺失信息会实质改变真实样例时问一个短问题；否则采用最小、可逆、明确说明的假设。先检查目录，保留现有文件，不覆盖用户内容。

## 工作流

### 1. Target

一句话写出可观察结果，如“跑通包含 State、Node、Edge、Routing 的最小 Graph”。记录真实情境与必要约束，不展开长期课程，也不强迫非技术 Topic 使用项目/面试语义。

### 2. Source Verification

先锁定 Survey 核心链的窄 Scope，再检查当前 Topic Registry。可复用的 current Source 不重复研究；必要时只获取并注册通常 2～5 个支撑核心链的权威来源，核对核心 API、安装要求、官方最小示例及弃用/迁移信号。START 不是完整研究任务，不能为了“全面”扫描整套文档。

实际读取过 Source 才以 `source_data.py register --checked` 登记真实 helper 时间；URL 与 local relative path 由 helper 规范化。Local Source 按需运行 `index` / `search`，URL Source 默认只保存 metadata，不声称离线已有全文。对用户只给一行结论、Source IDs 和关键定位。

没有足够 Source 时明确 `Current Sources do not support this claim`，将 `source_verification` 记为 `blocked` 或 `not_started`，不以模型记忆补齐 Prototype 关键事实。不需要当前来源的稳定 Topic 可标 `not_applicable`。来源冲突保留 IDs、版本和适用范围；无法解决时不生成确定性结论。

### 3. Conceptual Preload

在代码或真实样例前，一次性交付足以读懂骨架的最小词汇：

- 通常 4～8 个；
- 每个只讲是什么、为什么存在、在数据流/样例哪里；
- 给一个小型全链关系图；
- 约 5～10 分钟认知量。

不逐个测试、等待确认、插入练习或讲底层。

### 4. Minimal Complete Prototype / Authentic Example

立即一次性交付小而完整的核心链：

- 技术 Topic 使用核验过的当前 API，实际创建最少文件并在允许时运行；
- 非编程 Topic 使用能展示完整链的最小真实任务；不合适时可 `not_applicable`；
- 不加入前端、数据库、复杂架构或无关样板；
- 不拆成“写一步、讲一步、等一步”。

外部凭据/网络阻塞时保留准确文件与命令，诚实记录唯一阻塞，继续 Map/Triage；未运行不得声称通过。

### 5. Skeleton Walkthrough

技术 Prototype 出现后只按执行顺序指出 6～10 个骨架位置：数据/State、处理单元、连接/路由、构建/编译、入口、结果。给路径和紧凑位置，不逐行解释普通 API。

### 6. Run 与阻塞 Bug

```text
报错 → 快速定位 → 修复 → 一句话原因 → 重跑 → 回主线
```

只修复阻塞运行的问题。性能、架构、底层与非阻塞告警进入 Map 或 Deferred。

### 7. Knowledge Map

Prototype 通过、诚实 blocked 或真实样例完成后，生成 3～6 个由浅入深的领域，覆盖核心链、常用能力和必要高级能力。每个 Concept 给一句人话，指出前置或扩展位置；不把 Map 执行成线性课程。

结构化写入 `state.concepts`，使用稳定 ID、`area`、顺序与现有字段。没有真实依据的依赖不编造；不为 Map 批量建 Note。

### 8. Value Triage

每个 Concept 记录 `priority`、理由、学习成本和适合 Topic 的 `value_signals`，分为 HIGH / MEDIUM / LOW / DEFER。技术求职可用 project/interview/dependency/career；语言可用 daily_use/career/exam。使用紧凑表格，不用精确分数。

### 9. Decision-Ready Options

给 3～5 个问题式选项，说明解决什么、会控制什么、当前价值、推荐程度与应调用哪个 Skill。完整交付后停止，不自动进入 Explain、Practice 或 Review。

## 阶段收尾：一次性持久化

Target → Preload → Prototype/Example → Skeleton → Map → Triage → Options 全部面向用户交付后才收尾。Learning First, Persistence After。

### Overview 与知识树

完整读取已有 Overview（若有），用 `inspect-markdown` / `merge-markdown` 创建或最小更新唯一文件：

- Topic 当前模型、核心链；
- Prototype 相对路径与真实验证范围；
- 由浅入深的文本 `知识树 / Learning Map`；
- state 派生的少量状态符号；
- 已存在 Note 才使用相对链接；未深入节点显示文本，不建 Note；
- 可选紧凑 Mermaid，但文本 fallback 必须可读；
- 高价值方向和真实 Sources。

Overview 的 Sources 只写 `[Sxxx]` 与支撑范围，ID 必须来自当前 Topic Registry；不复制一份独立 URL 清单。

不复制机器状态、完整代码或 Concept 教程。目标 Section 并发变化时保留旧文件并报告，不整文件覆盖。整轮最多写一次 Overview。

### State 与 index

基于入口读取的完整 state/base，在副本中更新 Survey、Concept、Triage、`overview_path`、`current_mode: select` 与具体 next action。`survey.source_verification` 只保存 status、真实 checked time、`source_ids` 与 freshness；每个 Concept 初始化 `source_grounding`，只有其核心 claim 已被本轮 Source 支持时才为 `verified`，否则为 `unverified / needs_refresh / conflicted`。HIGH 且值得长期记忆的 Concept 可用真实 date token 初始化次日 1 天 schedule；MEDIUM 默认等 Explain/Practice，LOW/DEFER 为 null。

使用 `commit-json` 三方合并：并发新增不同 Concept 或未知字段都保留，同字段冲突明确停止；`important_errors` 绝不替换。写后 `sync-index`（不带 activate），依次运行 `learning_data.py validate` 与 `source_data.py validate`。Overview 成功前不登记路径。

若主流程不足以形成诚实总览，保持 `overview_path: null`，不生成空模板。阶段 blocked 但 Preload、骨架、Map、Triage 已有效时可以创建明确验证边界的 Overview。

## 硬性速度与边界

- 不做苏格拉底式连续提问、复述或沿途练习；
- 不逐 Concept 执行“解释 → 练习 → 等待”；
- 不边写 Prototype 边逐段授课；
- 不为普通 API 或地图节点创建 Note；
- 不自动开始推荐的 Deep Dive；
- 只允许一个真正阻塞理解的 1～3 点短 Prerequisite Patch，随后立即回主线；
- Overview、Knowledge Tree、并发提交都在主流程结束后完成，不增加教学轮次。

最终输出顺序保持：Target/来源 → Preload/关系图 → 完整 Prototype/样例及结果 → Skeleton → Map → Triage → Options。
