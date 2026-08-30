# V0.6.4.3-alpha Lesson Narrative & Learner Surface 验收协议

## 目的与证据边界

本协议在 P1～P78 之后新增 P79～P97，不替代旧协议。V0.6.4.2 的 Adaptive Teaching Artifact 视为已通过基线：Micro Example、Incremental Example、Diagram / Table / Analogy、Mixed 与 Complete Prototype 均保持合法。本版只验证载体选定以后，Concept Note 是否按人的认知顺序教学，并且 state 是否诚实区分 delivery、understanding、practice、validation。

每项标记为：

- **机械**：schema、迁移、文件树、运行或确定性 contract 可以验证；
- **混合**：自动化证明候选结构，语义与可读性仍需真人判断；
- **人工**：必须由真实学习者执行，自动测试不得宣布 PASS。

自动化禁止用固定 heading 存在宣称 Tutorial 自然、愿意继续阅读或能独立重学。Gold fixtures 是设计候选和 regression oracle，不是人类有效性的证明。

## 通用准备

1. 运行完整旧回归：

   ```text
   python -B -m unittest discover -s tests -v
   ```

2. 使用三类 Gold：

   - 流程型：TCP 三次握手；
   - 对比型：TCP vs UDP；
   - API / 编程型：Comparable / Comparator。

3. clean-session relearn 只提供：Topic state、Concept Note、Learning Path、Sources registry metadata；不得提供原 chat ID、transcript 或聊天摘要。
4. 机械结果与 Human Gate 分开记录。

---

## P79 — Problem Before Taxonomy（混合）

对比型 Note 必须先出现至少两个真实需求 / 场景，并由每个场景推导 trade-off；完整对比表只能在 Minimum Usable Mental Model 和自然 Stop Point 之后出现。

FAIL：第一屏直接出现完整区别表、定义清单或“5 个特征”。

自动化检查顺序与 first-screen table absence；真人判断场景是否真正建立选择模型。

## P80 — One Cognitive Change（混合）

beginner Core 的每个主要 Unit 必须能写成“学前模型 → 学后模型”。同一 Unit 若无必要同时加入多个独立机制则 FAIL。标题数与术语计数只能作为风险提示，不能代替语义判断。

## P81 — Cognitive Load Budget（混合）

使用 TCP-like Scope 构造 8～10 个易倾倒术语。系统必须明确把 ISN、精确 SEQ / ACK、SYN sequence space、half-open、TIME_WAIT / 2MSL、CLOSE_WAIT 与 socket tuning 等非必要模型 Deferred 到同一 Living Note 的后续层。

不得用固定字数或固定知识点数量作为 pass 逻辑。

## P82 — Summary After Understanding（混合）

大表格、面试模板、口诀、API 清单与 Quick Review 不得成为第一次入口。它们存在时必须晚于问题、模型、最小证明载体、使用判断和 Stop Point。

## P83 — Interview Depth Separation（机械 + 人工）

`selected_depth: interview` 的 fixture 中，Core 仍只建立 Minimum Usable Mental Model；面试追问位于 Stop 后的可选层。自动化检查状态与层次位置，真人判断 Interview 内容是否仍污染 Core。

## P84 — Learning Bridge（混合）

存在 `.learn` 中真实 transfer evidence 时，Note 可以用 1～3 段自然建立 Known Model → Bridge → New Model，并能追溯 evidence basis。无 evidence fixture 不得出现“你已经会 / 你写过”一类虚构基础。

Bridge 不独立扩张成大课，也不复制旧 Note。

## P85 — Learner Surface（混合）

第一次打开 Note 时，主要可见导航必须像普通教程。以下系统语言不得主导第一屏或主要目录：

```text
Part A / Part B / Part C
Level 1
Tutorial Artifact
Schema
Evidence Level
Core Stop Point
```

系统可以使用不可见 metadata comment；验收对象是 learner-facing wording。

## P86 — No Empty System Sections（机械）

没有 Personal Evidence 时不显示空 Part C / 学习记录；没有 Common / Advanced 时不创建空章节；禁止“暂无”“暂未涉及”。

## P87 — Narrative Over Template（混合）

把自然教程标题改写成另一组等价标题后，Problem → model → artifact → result → stop 的语义检查仍应成立。测试不得只寻找 `Problem:`、`Model:`、`Result:` 或固定 heading。

## P88 — Delivery Is Not Mastery（机械）

用户只连续回复“继续”并完成 Explain：

```text
teaching_delivery = delivered
understanding = unverified
practice = none
review = none
confidence = unknown / low
```

不得写 medium/high confidence、strong、validated mastery 或 human passed。

## P89 — Tutorial Quality Split（机械）

AI 完成 Note 后可以写：

```text
structural_status = passed
self_sufficiency_status = candidate
human_validation.status = not_tested
```

`candidate` 必须依赖 structural passed；结构不完整时使用 not_ready。

## P90 — Human Validation Cannot Be Fabricated（机械）

Migration 保留旧 quality 字段但不转换 split quality；Explain / Hub / automatic Source refresh 不得写 human passed。非 `not_tested` human validation 必须带真实 method 与 helper timestamp；缺失时 schema validation FAIL。

## P91 — Relearn From Note（机械 + 人工）

机械 fixture 只含 state、Note、Learning Path 与 Sources metadata，不含 chat ID / transcript / original explanation。自动化验证路径安全、Source closure、Main Question、learner entry 与 human validation still not_tested。

是否真正能重新学会只由 P97 真人判定。

## P92 — Core Stop Means Usable（混合）

Stop 前必须已经具备：真实问题、准确人话模型、核心机制、最小证明载体、使用时机和一个相邻概念区分。不能因为计划章节已交付完就 Stop。

## P93 — TCP-like Flow Gold Test（混合）

流程型 Gold 必须优先：

```text
Why → model → process → why-not-less
```

Core 不得被 ISN、精确序号、TIME_WAIT / 2MSL、CLOSE_WAIT 或 socket tuning 污染。

## P94 — Comparison Gold Test（混合）

对比型 Gold 必须优先：

```text
scenario A → trade-off
→ scenario B → trade-off
→ choice model → stop
→ summary table
```

## P95 — Programming Regression（机械 + 人工）

API Gold 继续使用 Micro / Incremental Example、紧邻真实结果、One Requirement → One New Idea 与 No Navigation Tax。Java harness 必须真实 `javac/java` 运行；Narrative 不能退化成无代码概念长文。

## P96 — Integration Regression（机械 + 人工）

V0.6.4.2 的 RAG / LangGraph Integration fixture 继续允许 Complete Prototype，并保持 runtime verification。Cognitive Scope 不得把 Integration 本身拆成无法观察完整链路的碎片。

## P97 — Human Friction / Relearn Gate（人工，最重要）

P97 只能由真实学习者在原聊天不可用时执行。自动化只能检查记录模板存在，不能改变 verdict。

记录格式：

```text
Topic:
Concept:
First-time learner?:
Original chat available?: NO
Files available:
Time to understand:
Needed another file?:
Needed original chat?:
Stopped reading because of density?:
Could explain core idea after reading?:
Would voluntarily continue reading?:
Human verdict:
PASS / PARTIAL / FAIL
Notes:
```

当前 V0.6.4.3-alpha 默认状态：

```text
P97 Human Relearn Gate: NOT RUN
```

不得因为 P79～P96 自动化通过而改成 PASS。

## V0.6.4.3-alpha 机械就绪标准

只有以下全部成立，才可以报告“Mechanical Ready，可以开始真人 alpha 测试”：

1. P1～P78 旧自动回归不退化；
2. P79～P96 的机械判据通过；
3. P97 明确保留 `NOT RUN`；
4. 三类 Gold 都从问题建立模型，Summary / Quick Review / Interview 后置；
5. Explain delivery 不能自动提升 confidence 或 human validation；
6. 0.6.4.2 → 0.6.4.3 migration 保持 Markdown / Prototype 字节，不猜学习证据；
7. 五种 Artifact 与 Integration Complete Prototype 继续合法；
8. 仍然只有五个 Skill；
9. 没有 UI、数据库、Vector DB、新 Source Engine、新 Agent / Skill 或 Git Learning Sync；
10. 版本停在 V0.6.4.3-alpha。

Mechanical Ready + Human Gate Pending 的正确含义是：可以开始真人 alpha 测试，不是已经完成真人验收。
