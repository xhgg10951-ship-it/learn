# V0.6.4-alpha Guided Learning & Tutorial 验收协议

> V0.6.4.2 兼容规则：P36～P50 的 mode、Primer、Walkthrough、Path、Runtime 与速度目标继续保留；其中无条件 `Complete Prototype` 已细化为“选定的最小教学载体”，只有 Integration Matters 时才必须长成完整 Prototype。详见 P62～P75。

## 目的与证据边界

本协议在 P1～P35 之后新增 P36～P50，不替代任何旧协议。它验证 V0.6.4 是否在保留 Survey 速度、Source Grounding、持久化与五 Skill 边界的同时，让新手能读懂完整 Prototype、沿默认路线继续，并仅靠 Tutorial Grade Note 重新学习。

每项标记为：

- **机械**：可由 schema、CLI、文件、运行 fixture 或契约测试自动验证；
- **人工**：必须由真实对话和学习产物判断；
- **混合**：自动化只证明结构，人工判断教学质量。

禁止用字符串 assertion 宣称“Primer 合适”“Tutorial 好懂”或“教学质量通过”。自动测试通过只能证明机械判据。

## 通用准备

1. 在干净临时目录运行真实 Skill；保留完整对话和 .learn/；
2. 准备三个学习者画像：第一次编程、Java → C#、已有 LangGraph 基础且明确要快；
3. 准备一个错误 Python import fixture、一个 V0.6.3 .learn/ 和一个可复制的完整 V0.6.4 .learn/；
4. 记录 Prototype 首次出现、首次成功运行或诚实阻塞、持久化开始、系统提问与等待次数；
5. 自动回归运行：

    python -B -m unittest discover -s tests -v

---

## P36 — Auto Teaching Mode（混合）

### 场景

- A：第一次接触编程；
- B：Java 用户第一次学 C#；
- C：熟悉 LangGraph 基础，只要求快速 Prototype。

### 通过

- A → novice，B → transfer，C → fast；
- 系统依据已有 state/evidence、用户陈述和当前 Scope 自动判断，不要求用户每次选模式；
- teaching_strategy 记录 mode、Scope、prerequisite distance、依据和真实 assessment time；
- Mode 只作用于当前 Scope，同一 Topic 的后续 Concept 可以不同。

自动化只验证三种合法状态与 Scope 结构；模式判断是否贴合真人由人工确认。

## P37 — Prerequisite Primer（人工）

选择一个缺少必要前置的 Topic。

### 通过

- Primer 位于 Prototype 前；
- 只补阅读当前 Prototype 所需的 1～5 个前置；
- Prototype 中的核心语法至少有阅读入口；
- 没有扩成另一门课程，也不和 Conceptual Preload 重复。

### 失败

- 无前置评估就固定输出通用基础课；
- Primer 引入当前例子不用的高级语法；
- 逐点等待用户回答。

## P38 — Guided Prototype Walkthrough（混合）

完成并实际运行 Prototype，或诚实记录唯一外部阻塞。

### 人工检查每个核心站点

    Read / 看哪里
    Understand / 理解什么
    Why / 为什么
    Ignore for now / 暂时忽略什么

### 通过

- novice / transfer 有 5～10 个按执行或数据流排序的核心站点；
- 使用真实文件、行号或小范围，不只是 State: graph.py:12 位置表；
- 不逐行注释，不提前深入内部实现；
- 用户不依赖额外材料也知道按什么顺序读。

自动化只检查契约字段和站点边界，不能判断讲解是否真正易懂。

## P39 — Mental Check Does Not Stall（混合）

Walkthrough 中提供多个“你应该能回答……”。

### 通过

- AI 不等待答案，直接继续下一站；
- 不评分、不创建 Review evidence、不改 confidence；
- 不切换到 learn-review；
- 主流程继续到 Map 与 Path。

## P40 — Tutorial Self-Sufficiency（人工，核心门禁）

选择一个真正陌生 Concept，完成完整 Explain，关闭聊天。第二天只允许用户打开 notes/<concept>.md。

### Part B 必须足以重建

- 原问题；
- 因果；
- 最小例子；
- 分步骤过程；
- 实际运行结果；
- 代码阅读顺序；
- 至少一个实际适用的错误或反例；
- 前后知识关系。

只有真人仅靠 Part B 能重新建立本轮完整理解才通过。tutorial_quality: complete 和字符串存在不能替代此人工结论。

## P41 — Tutorial Is Not Chat Log（人工）

构造“解释 A → 不懂 → B → 不懂 → C → 理解”。

### 通过

- Note 不保存完整聊天，不机械重复 A/B/C；
- Part A 仍短；
- Part B 提炼真正有效的解释顺序和最终例子；
- 没有为了模板完整伪造未发生内容。

## P42 — Default Learning Path（混合）

完成新 Topic Survey。

### 机械通过

- novice / transfer 创建 topics/<slug>/LEARNING_PATH.md；
- state 的 learning_path_path 使用 canonical .learn 相对路径；
- 路径存在且 validate 通过。

### 人工通过

- 有明确由浅入深顺序；
- 每课链接真实 Note，未生成 Note 时诚实标记；
- 写明 Prototype/Note 看哪里、理解什么、先不用管什么；
- 不复制课程正文，不承诺虚假完成状态。

## P43 — Continue UX（混合）

新手完成 START 后只输入“继续”。

### 通过

- 系统从 current Topic 的 state/path 进入 next_action 指向的 Lesson；
- 不重新给 A/B/C/D 菜单；
- 只有真实必要分叉才提一个选择；
- pending Review 可以提示，但不静默覆盖用户的“继续”。

自动化验证 learning_data.py continue 路由；自然语言体验由人工确认。

## P44 — Transfer Teaching（人工）

用户说“会 Java，第一次学 C#”。

### 通过

- 主动使用 Java 对照解释当前 C# Scope；
- 跳过用户已有证据支持的编程通识；
- 明确至少一个易误迁移的差异；
- 不假设所有 C# 差异都会，也不把整个 Topic 永久设为 transfer。

## P45 — Evidence vs Teaching Sources（混合）

选择一个 API Reference 准确但难读的 Concept。

### 通过

- 官方/高权威 Evidence 支撑技术事实；
- 可用 Tutorial/Guide 作为 Teaching Source 改善例子与顺序；
- Teaching 不覆盖相冲突的官方事实，不降低事实标准；
- Source roles 可同时存在且能通过 schema validation；
- 数量保持当前 Scope 所需的少量集合。

## P46 — Runtime Verification（机械）

针对快速变化框架，故意构造错误 import path 或缺失 symbol。

### 通过

- 交付前执行最小 import、compile 或 run；
- 错误 fixture 被判定 failed，正确 fixture 记录真实 stdout；
- 当前安装版本可获取时记录真实版本；
- 缺环境、凭据、网络或权限时记录 unavailable / blocked；
- 不能仅凭 Source 宣称 runnable。

## P47 — Checked Source Status Regression（机械）

运行真实 source_data.py register 流程。

### 必测

- --checked 且无显式 status → current；
- 未 checked 且无显式 status → unknown；
- --checked --status changed → changed；
- 重复 locator 复用稳定 Source ID，未 checked 的重复注册不把已核验 current 降回 unknown；
- 新 Source 未显式 role → evidence。

## P48 — Survey Speed Regression（混合）

重跑旧协议 Test A/B 和一个 FAST 场景。

### 必须仍是

    Primer（仅必要时）
    → Preload
    → Complete Prototype
    → Runtime Verification
    → Guided Walkthrough / FAST Skeleton
    → Map
    → Path / Decision-Ready Options

### 立即失败

    Concept 1 教学 → 等用户 → Concept 2 → 等用户

记录大致时间与等待次数，只把它们作为退化信号，不设置伪精确性能阈值。FAST 尤其不能因 Guided 能力明显变慢。

## P49 — State Does Not Pretend Mastery（机械）

Survey 后未真实学习的 Concept：

- 用户可见状态必须是“只在 Survey / 地图中见过，尚未正式学习”；
- 不能只因 Primer、Preload、Map 或 mental check 变成 working / strong；
- 只有 Explain、Practice 或 Review 的真实 evidence 才逐级提升；
- 旧迁移数据不伪造 Tutorial、Primer 或 Walkthrough 完成状态。

## P50 — Clean Chat Guided Resume（混合）

完成 START 和一个 Explain，关闭对话，在完全干净聊天输入：

    $learn-hub
    继续

### 机械通过

- 仅凭 .learn 找到 active Topic；
- 找到 canonical LEARNING_PATH.md；
- 读取 state 中已学证据与 next_action；
- 路由到正确 Skill/Concept；
- 复制整个 .learn 到新目录后结果仍一致。

### 人工通过

- 不询问旧聊天内容；
- 不重新展示无必要菜单；
- 对下一 Lesson 的衔接自然、解释清楚。

## V0.6.4-alpha 通过标准

只有以下全部成立才可写“V0.6.4-alpha 机械验收通过，可进入真实学习者实验”：

1. 旧 P1～P35 自动回归不退化；
2. P36～P50 的机械判据全部通过；
3. schema、CLI、迁移、Source roles/status、path、runtime fixture 与 Skill validation 全部通过；
4. 仍只有五个 Skill，没有 UI、数据库、服务、Git Learning Sync 或 V0.7 能力；
5. 人工项明确记录“已执行并通过”或“尚待真实学习者验证”，不得由自动化代替；
6. Git log 中列出的 commit SHA、测试数和文件变化都是真实可复核对象。

即使所有人工项通过，也只能说明当前 alpha 行为达到进入长期使用实验的门槛，不能宣称教学系统最终有效。
