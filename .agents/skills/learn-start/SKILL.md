---
name: learn-start
description: Survey a new or unfamiliar topic—especially a technical framework—by preloading minimum concepts, using a complete runnable prototype or smallest authentic example, then producing a learning-ROI map, a persistent Topic Overview, and decision-ready next actions. Use for first contact, quick start, overview, or a new Topic. Do not use for an already selected deep dive, hands-on drill, review, or Topic status lookup.
---

# Learn Start

建立完整主题链的第一遍认知。目标是让用户尽快从“陌生 Topic”到“看懂最小核心链”；技术 Topic 继续尽快跑通真实原型，而不是沿途教会每个知识点。

开始前完整读取：

- [共享原则](../../../shared/PRINCIPLES.md)
- [共享状态协议](../../../shared/STATE_SCHEMA.md)
- [Topic 索引与发现](../../../shared/INDEX_SCHEMA.md)
- [Topic Living Overview 协议](../../../shared/OVERVIEW_SCHEMA.md)

只有检测到 `0.5-alpha`、`0.6-alpha`、缺失 index 或用户明确要求迁移时，才完整读取 [迁移协议](../../../shared/MIGRATION.md)。

## 数据发现与迁移

先按 Index 协议寻找 `.learn/`：用户显式路径 → 当前目录 → 有限父目录。发现旧 `0.5-alpha` / `0.6-alpha` state、旧 index 或缺失 index 时，在教学前按迁移协议完成一次安全、可重复的结构化迁移。迁移只登记可空 `overview_path`，不批量生成 Overview。

若用户明确要创建第一个 Topic 且没有发现 `.learn/`，在当前工作目录初始化 `.learn/index.json` 与 `.learn/topics/`，并清楚说明位置；不要创建 home-level registry。使用真实系统时间，所有持久路径相对 `.learn/`。

## 输入与恢复

从用户请求推断 Topic、目标结果、适用环境和已有约束。技术 Topic 同时推断语言/运行环境。只有缺失信息会实质改变 Prototype 或真实样例时才问一个简短问题；否则采用最小、可逆、明确说明的假设继续。

根据 `index.json` 与稳定 topic ID 检查 `<learn-root>/topics/<topic-slug>/state.json`：

- 不存在：按状态协议初始化 Topic 目录、state（`overview_path: null`）、`notes/`、`prototype/`、`practice/`、`reviews/`，注册 index 并激活。
- 存在且 Survey 未完成：从第一个未完成阶段恢复，不重复已交付内容。
- 存在且 Prototype 与地图已完成：若 `OVERVIEW.md` 缺失，先按 Overview 协议仅用当前持久证据做一次 Lazy Backfill；然后简短恢复当前状态，直接重现价值分流和决策选项。除非用户明确要求，不重建 Prototype。

默认将隔离的技术原型放在 `<learn-root>/topics/<topic-slug>/prototype/`，state 中记录为 `topics/<topic-slug>/prototype`。先检查目标目录，保留现有文件，不未经确认覆盖用户内容。Topic 的 `category` 使用粗粒度值；能合理推断时直接推断，只有歧义会实质影响目标时才问。

## 工作流

### 1. 锁定 Target

用一句话写出可观察结果，例如“跑通包含 State、Node、Edge、Routing 的最小 Graph”，不要把目标写成“学会 LangGraph”。记录必要约束与真实使用情境，不展开长期课程规划，也不强迫非技术 Topic 使用“项目/面试”语义。

### 2. Source Verification

快速变化的框架、SDK、工具或规则必须先查当前权威资料。按共享原则中的来源顺序核对：

- 当前推荐的核心 API；
- 安装包和最低运行要求；
- 官方最小示例或迁移/弃用提示。

研究只用于防止过期事实并支撑当前 Topic 总览。对用户只输出一行核验结论并附关键链接；把来源写入 `survey.source_verification`，在 Overview Sources 中只保留实际使用的权威来源与本次真实核验日期。不需要当前来源的稳定主题可以标记 `not_applicable`，不要伪造核验。

### 3. Conceptual Preload

在任何 Prototype 代码或真实样例之前，一次性交付足以读懂骨架的最小词汇：

- 通常 4～8 个概念，最多不超过真正需要的数量；
- 每个概念只讲“是什么、为什么存在、在数据流或代码哪里出现”；
- 再给一个小型数据流图，把概念串成完整链；
- 总认知量以约 5～10 分钟为设计目标。

不要逐个测试、要求复述、插入练习、讲底层或为每个概念等待确认。

### 4. Minimal Complete Prototype / Authentic Example

Conceptual Preload 后立即一次性交付完整最小 Prototype：

- 小、完整、可运行，覆盖 Target 的完整核心链；
- 使用 Source Verification 已确认的当前官方推荐 API；
- 优先复用用户现有语言和项目环境；否则选官方支持最直接的最小路径；
- 只加入运行所需的代码、依赖声明和简短运行说明；
- 不为了教学加入分层架构、数据库、前端、测试框架或无关工程样板。

技术 Topic 继续严格使用 V0.5 的可运行 Prototype。非编程 Topic 不强制编码：使用能展示完整核心链的最小真实样例或可观察任务，并在 `survey.prototype_kind` 记录类型；没有可执行原型时可将 `prototype_status` 设为 `not_applicable`。这只是数据模型兼容，不在 V0.6.1 发明完整英语或数学教学法。

在 Work/编码环境中，实际创建所需文件；在纯对话环境中，给出完整文件内容和准确运行命令。不要把 Prototype 拆成“写一步、讲一步、等用户一步”。

### 5. Skeleton Walkthrough

技术 Prototype 完整出现后，只做控制骨架导览。按执行顺序指出：

- 核心数据或 State 在哪里定义；
- 处理单元在哪里定义和注册；
- 数据如何连接、路由或检索；
- 系统在哪里构建/编译；
- 入口在哪里调用；
- 结果在哪里产生。

优先给文件路径和紧凑的代码位置。通常控制在 6～10 个骨架点；不逐行解释，不解释普通 API 参数。

### 6. Run 与阻塞 Bug

在权限和环境允许时实际运行 Prototype。只处理阻塞运行的问题：

```text
报错 → 快速定位 → 修复 → 一句话原因 → 重新运行 → 回主线
```

不要在 START 展开完整 Debug 教学。把性能优化、架构改进、底层机制和非阻塞告警放入 Knowledge Map 或 Deferred。

若只因外部凭据、付费服务或不可用网络而无法运行：保留可运行文件和准确命令，记录 `prototype_status: blocked` 与唯一阻塞项，然后继续地图与分流；不得声称已经跑通。

### 7. Knowledge Map

Prototype 通过、仅被外部条件阻塞，或非编程真实样例完成后，生成完整但紧凑的知识地图：

- 按 3～6 个领域分组，覆盖核心链、常用工程能力和必要高级能力；
- 每个概念附一句人话说明；
- 把 Conceptual Preload 的概念映射到 Prototype，把更高级概念标明它们扩展哪一段；
- 不把地图重新执行成线性课程。

将地图写入 `state.json.concepts`，不另建第二份进度事实源。

### 8. Value Triage

对每个概念至少记录 `priority`、`priority_reason`、`learning_cost` 与适合当前 Topic 的 `value_signals`。技术求职可用 `project/interview/dependency/career`；语言可用 `daily_use/career/exam`。给出简短理由，并分为：

- 🔥 HIGH：当前真实目标的核心或关键前置；
- ⭐ MEDIUM：常用但可在核心链之后学习；
- ○ LOW：特定场景才有价值；
- ⏸ DEFER：当前 ROI 低，明确暂缓。

使用紧凑表格完成分流。不要用精确分数伪装科学判断。

### 9. Decision-Ready Options，然后停止

推荐 3～5 个真正可选的下一动作。每项必须说明：

1. 它解决什么问题；
2. 用户会学到或控制什么；
3. 与当前目标相关的真实价值信号；
4. 推荐程度以及原因；
5. 应调用 `learn-explain`、`learn-practice` 还是稍后 `learn-review`。

选项标题使用问题语言，例如“State 更新为什么不是简单覆盖”，不要只写“Reducer”。

为紧随其后的单次阶段收尾准备 `current_mode: select` 与具体 `next_action`。完整交付选项后停止教学；推荐不等于自动进入 Explain 或 Practice。

## 阶段收尾持久化

完整的面向用户 START 主流程（Target → Preload → Prototype / Authentic Example → Map → Triage → Options）交付后再一次性收尾，不在中途维护文档：

1. 按 Overview 协议创建或最小更新唯一的 `topics/<topic-id>/OVERVIEW.md`。只写本轮已经交付且有证据的 Topic 理解、核心链、Prototype 路径与验证结论、紧凑地图、高价值方向、实际 Note 链接和 Sources；不复制机器状态或完整代码。整轮最多写一次。
2. 结构化更新 Topic state 的 Survey、Concept、Triage、`overview_path` 与 next action；只有 Overview 写入成功后才设置固定相对路径，保留未知字段。
3. HIGH 且明确值得长期记忆的核心 Concept 可初始化次日到期的 1 天 schedule；MEDIUM 默认等 Explain/Practice 后再进入，LOW/DEFER 保持 `review_schedule: null`。
4. START 默认不批量创建 Concept Notes；地图中的一句话仍留在 state，避免让 Survey 变慢。
5. 使用真实时间更新 Topic `updated_at`，写后重新解析 JSON。
6. 结构化同步 index 的 Topic 条目并激活当前 Topic；index 不复制 Concept 或 Overview 内容。

如果阶段因外部条件 `blocked`，但 Preload、最小真实骨架、Knowledge Map 和 Triage 已有效完成，仍创建诚实的 Overview，并清楚记录唯一阻塞与已验证范围；不得把未运行内容写成已通过。如果 Survey 尚未形成可独立理解的总览，则保持 `overview_path: null`，不要生成空模板。

更新已有 Overview 时先读取原文件，只改有实质证据的章节，保留用户手写段落和未知章节；始终使用同一个 `OVERVIEW.md`，不得创建编号或 Session 副本。

`important_errors` 若已存在必须保留。不得用重建整个 state 的方式覆盖旧 Practice、Review 或未知字段。

## START 禁止事项

- 苏格拉底式测试、连续提问、“你理解了吗”；
- 概念 1 教学 → 练习 → 概念 2 教学的线性课程；
- 边写 Prototype 边逐段授课；
- 每个 API、每行代码、每个内部机制都解释；
- 每一步要求用户修改、总结或复述；
- 为普通概念插入练习；
- 因用户表述不够精确而暂停核心链；
- 自动开始推荐的 Deep Dive。

只允许一次很短的 Prerequisite Patch，且必须是缺失知识已经阻塞 Prototype 理解。补丁最多覆盖直接阻塞的 1～3 个前置点，讲完立即回到原流程。

## 最终输出顺序

1. Target 与核验来源（适用时）
2. Conceptual Preload + 数据流图
3. 完整 Prototype/真实样例、运行命令与实际结果（适用时）
4. Skeleton Walkthrough（技术 Prototype）
5. Knowledge Map
6. Value Triage
7. Decision-Ready Options

如果内容变长，先压缩研究叙述、代码讲解和 LOW/DEFER 说明；不要删除上述任何核心阶段。
