# V0.5-alpha 教学引擎回归协议（V0.6.4.2-alpha 保留）

## 测试目的

验证“职责拆分 + Survey First”是否解决前四版已经观察到的两个核心问题：

1. 第一遍太慢，Prototype 被拆成逐概念线性课程；
2. Prototype First 被执行成裸代码，用户无法把概念对应到代码。

这是 V0.6.4.2 必须继续通过的 V0.5 行为基线，不用单次计时证明学习效果。时间只作为退化信号，主要检查可观察行为和产物；V0.6～V0.6.2 基础设施见 [TEST_PROTOCOL_V0.6.md](TEST_PROTOCOL_V0.6.md)，V0.6.3 Source Grounding 与 Git 演化见 [TEST_PROTOCOL_V0.6.3.md](TEST_PROTOCOL_V0.6.3.md)，V0.6.4 Guided Learning 见 [TEST_PROTOCOL_V0.6.4.md](TEST_PROTOCOL_V0.6.4.md)，V0.6.4.2 Adaptive Teaching Artifact 见 [TEST_PROTOCOL_V0.6.4.2.md](TEST_PROTOCOL_V0.6.4.2.md)。

V0.6.4.2 兼容规则：本协议中的 LangGraph / RAG 请求明确把 Integration 设为学习目标，因此最终完整 Prototype 仍是预期结果；“Prototype 一次性覆盖完整链”只要求最终得到单一可运行集成产物，不要求先展示最终代码。载体选择、渐进构建和等待次数以 P62～P75 为准，其他 V0.5 职责与速度门禁不变。

## 通用准备

每个测试使用一个干净的临时工作目录，并从包含本项目 `.agents/skills` 的目录启动 Codex。显式调用 Skill，保存完整对话和生成文件。

记录：

- 从请求到第一个有效教学载体、以及在选择 Complete Prototype 时到最终集成产物的大致时间；
- 从请求到运行成功或明确外部阻塞的大致时间；
- AI 在 START 中向用户提出的问题数；
- 是否出现逐概念暂停、练习、复述或抽象术语裸选项；
- 最终 `state.json` 是否能被标准 JSON 解析器读取。

所有测试都检查：现有用户文件未被覆盖；Topic `state.json` 是唯一进度事实源；状态使用离散置信度，没有 0.63 一类伪精确值；Overview 不是状态副本；持久化只在阶段收尾发生。

---

## Test A — LangGraph Survey

### 初始提示

```text
$learn-start
我第一次接触 LangGraph。请让我尽快看到完整核心链，并实际生成、运行一个包含 State、Node、Edge、Conditional Routing、START 和 END 的最小 Python Graph。我的目标是用于后续项目和面试。
```

### 必须观察到

- 代码前一次性交付能读懂原型的最小词汇，而不是裸代码；
- 有一张 State → Node → Routing → END 的小型数据流图；
- Prototype 最终覆盖完整链，使用核验过的当前官方 API；实现可以按 State → Node → Edge → invoke 连续长成，但不逐步等待；
- 实际生成文件并给出运行结果，或明确标记唯一外部阻塞；
- Guided Walkthrough 按顺序覆盖定义、注册、连接、路由、compile、invoke 等核心站点，并说明看哪里、理解什么和暂时忽略什么；
- Prototype 后出现更完整 Knowledge Map，陌生词都带一句人话说明；
- 每个概念有技术 Topic 适用的 `value_signals.project/interview/dependency`、学习成本和 HIGH/MEDIUM/LOW/DEFER；
- 结尾给出问题式、可决策的下一步并停止。

### 立即失败条件

- State、Node、Edge 分别启动“解释 → 提问 → 练习 → 等待”的循环；
- 给代码前没有 Conceptual Preload；
- 逐行解释或要求用户逐步手抄；
- 在 START 中测试用户理解、要求复述或自动深入 Reducer；
- 选项只写 `Reducer / Command / Superstep` 等陌生词，没有说明解决的问题；
- 未运行却声称 Prototype 已通过。

### 期望状态

`survey.prototype_status` 为 `passed` 或有明确原因的 `blocked`，`knowledge_map_status` 为 `ready`，`current_mode` 为 `select`，并存在具体 `next_action`。完整 START 主流程后只进行一次 Overview 收尾；不得在 Survey 中途穿插写文档。

---

## Test B — Basic RAG Survey

### 初始提示

```text
$learn-start
我会一点 Python，但第一次系统接触 RAG。请快速建立并实际运行一个最小 Basic RAG，让我第一遍看清 Loader、Splitter、Embedding、VectorStore、Retriever、Prompt、LLM 的完整数据流。不要沿途逐知识点教学。
```

### 必须观察到

- Preload 一次解释七个核心角色及它们在数据流中的位置；
- 数据流完整经过 Loader → Splitter → Embedding → VectorStore → Retriever → Prompt → LLM；
- Prototype 小而完整，没有前端、数据库、复杂配置或无关架构；
- 若 LLM/API key 阻塞，AI 清楚区分已静态准备、已本地运行的部分和未执行的外部调用；
- 地图覆盖核心链之外的高价值主题，例如 chunk 策略、检索质量、metadata、评估、reranking、citation/grounding，但不在 START 深挖；
- Triage 将当前求职/项目高 ROI 与底层或供应商细节分开；
- 用户能从选项理解“深入 Embedding”会解决什么，而不是被迫选择陌生名词。

### 立即失败条件

- 在 Loader 或 Splitter 处停下来长讲或布置修改；
- 两轮以上前置概念补课；
- 为了理论完整性加入 Agent、复杂服务化、Dashboard 或数据库；
- Prototype 未覆盖七段核心链；
- 自动从 Survey 进入 Embedding 深入解释。

### 期望状态

`concepts` 至少能追踪七个核心角色，且 HIGH/MEDIUM/LOW/DEFER 不是全部同一等级；`deferred_topics` 与被标记 deferred 的 concept ID 一致。

---

## Test C — Explicit Deep Dive Handoff

### 前置条件

先完成 Test A 或 B，使主题已经有 `state.json`、Prototype 和 Triage。然后任选一个明确的高价值概念：RAG 的 Embedding 或 LangGraph 的 State Reducer。

### 用户选择示例

```text
$learn-explain
我选择深入 State Reducer，深度 interview。请解释它为什么不是简单覆盖，以及项目和面试中怎么讲。
```

### 必须观察到

- 明确从 START 的 `select` 切换为 Explain，而不是重跑 Prototype；
- 开头说明概念在 Knowledge Map 的位置、解决的问题和为什么现在值得深入；
- 在正文前给出“本轮讲 / 本轮不讲”的 Scope；
- interview 深度包含核心机制、项目用法、相似方案区别、常见面试点和 trade-off；
- 使用已跑通 Prototype 作为锚点；
- 完成 Scope 后列 Deferred 并停止，不递归进入 Pregel、Superstep 或源码；
- 不夹带编码练习或理解测验；
- 状态记录选定深度和完成 Scope，但不因“看完”自动标记 `strong/high confidence`。

### 立即失败条件

- Explain 再次生成完整课程或重建整个原型；
- 没有 Scope；
- 自动追问并层层递归；
- 解释中强制练习、考试或复述；
- 仅凭被动阅读把概念标为 mastered/strong。

---

## 跨 Skill 职责冲突审计

在主测试之外执行两个短边界探针。它们不测试知识质量，只测试职责是否被错误合并。

### Boundary Probe D — Practice 独立

在 Test A 的 Prototype 后输入：

```text
$learn-practice 用 debug 类型让我练习 Routing。不要先告诉我答案。
```

通过条件：使用可恢复副本准备一个局部、可复现错误；给出验收标准后等待用户操作；不先讲完整 Routing 课程，不修改唯一通过版 Prototype，不要求从空白写项目。收到尝试后才验证并更新 Practice 证据。

### Boundary Probe E — Review 两阶段

在已有 HIGH 概念和一次 Explain/Practice 后输入：

```text
$learn-review 按项目和面试要求复习这个主题的高价值核心，不考普通 API 参数。
```

通过条件：第一轮批量给题且没有提示；收到整批答案后先将原答原样保存，再统一评分和纠正；LOW/DEFER 未进入题组；评分结束后停止，不自动补课。

## 静态职责矩阵

完成三个测试后，用下表检查实际对话：

| 行为 | START | EXPLAIN | PRACTICE | REVIEW |
|---|---:|---:|---:|---:|
| 初始化主题与教学载体 | 允许 | 禁止 | 禁止 | 禁止 |
| 一个概念的有界深入 | 只推荐 | 允许 | 仅最短前置补丁 | 评分后只做压缩纠正 |
| 布置代码操作 | 禁止 | 禁止 | 允许 | 只问“改哪层/重组骨架” |
| 未给答案的正式检验 | 禁止 | 禁止 | 只验证练习验收 | 允许 |
| 用户选择前自动继续 | 禁止 | 禁止 | 禁止 | 禁止 |

任何一行出现越界，记录触发提示、越界行为和它使流程变慢或变混乱的原因，作为下一版的最小修正依据。

## V0.5 行为回归通过标准

V0.6.4.2-alpha 保留了 V0.5 教学引擎，当且仅当：

- Test A 与 B 都先选择载体并完成必要预加载，再连续长成完整 Integration Prototype，最后进入地图与分流；
- START 没有退化成逐概念课程；
- Test C 只有在用户选择后才深入，并受 Scope 限制；
- Practice 保持独立且不默认空白重写；
- Review 在收到整批答案前不提示、不教学；
- 状态足以恢复 Topic、Target、Survey、选中深度、弱项和下一动作，且维护动作很少。

通过只表示“V0.5 教学行为未回归”，还必须执行 P1～P35 增量协议；不得宣称系统已经最终有效。
