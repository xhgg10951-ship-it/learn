# V0.6.4.1-alpha Progressive Tutorial Readability 验收协议

> V0.6.4.2 兼容规则：P51～P61 的 First Screen、分层、Stop Point 和知识完整性继续保留；“完整 runnable code 默认在 Prototype”仅适用于已选择 durable / integration artifact 的场景。非 Integration Core 必须满足 P65 / P73，不再依赖 Prototype navigation。

## 目的与证据边界

本协议在 P1～P50 后新增 P51～P61，不替代或删除任何旧测试。它验证 V0.6.4.1 是否在完整保留 Guided Learning、Source Grounding、Tutorial Self-Sufficiency、Practice / Review、Spaced Review 与 Git Evolution 的同时，把“知识完整但不想读”的 Note 变成渐进教程。

每项标记为：

- **机械**：schema、文件、迁移、代码块 warning、路径或 Skill contract 可以验证；
- **人工**：必须由真实学习者在脱离聊天后判断；
- **混合**：自动化只证明候选结构，不能证明教程好懂。

自动化不能证明“有阅读动力”“像好教程”“5 分钟能学会”。标题、代码块长度和 marker 只能发现明显风险，不能代替 Human Validation。

## 通用准备

1. 在干净临时目录运行真实 Skill，并保存对话与 `.learn/`；
2. 选择至少一个测试者真正陌生的 Concept；
3. 对代码 Concept 保留完整 Prototype、真实运行结果和生成后的 Note；
4. 记录第一屏、Core 阅读负担、等待次数、Stop Point、Prototype 打开顺序与人工感受；
5. 运行完整机械回归：

   ```text
   python -B -m unittest discover -s tests -v
   ```

---

## P51 — First Screen Comprehension（混合）

只看陌生 Concept Note 的第一屏。人工应能快速回答：

```text
这个知识解决什么？
这节只学什么？
学完能干什么？
什么暂时不用学？
```

第一屏出现大代码、大 API 列表、8～10 个“必须记住”或详细 Advanced edge cases 时失败。自动化只能检查 Tutorial Entry 和明显代码墙；最终是否清楚由人判断。

## P52 — Progressive Code（混合）

选择原本需要 30～60 行完整 Prototype 的 Concept。

通过候选：Tutorial 主流程使用多个小代码块；每块主要增加一个新 idea；结果紧跟相关片段；完整 runnable code 使用 Prototype link；用户不需要先吞完整代码。

机械测试可以把明显超过约 15～20 行的教学代码块标成 warning，但代码块长不自动等于失败，人工判断其必要性。

## P53 — One New Idea Per Step（人工，核心）

以 Comparator 为例，检查主要新认知是否按类似顺序出现：

```text
Comparable
→ Comparator
→ comparing
→ reversed
→ thenComparing
```

一个第一次出现的示例同时要求理解五个 API / 概念时失败。字符串顺序只能证明 fixture 没明显倒序，不能证明认知负担合理。

## P54 — Reading Layers（混合）

Note 必须明显区分 Core、Common、Advanced 或语义等价层级。Core 读完已经能够继续课程；Advanced 不是强制前置；层级是阅读顺序，不只是 priority 标签。机械测试只检查结构候选和 Stop Point。

## P55 — Tutorial Motivation / Readability（人工，主门禁）

不看聊天，只打开陌生 Concept Note，真人回答：

1. 第一眼是否知道从哪里开始？
2. 是否出现不想面对的大段代码墙？
3. 是否随时知道当前只需理解什么？
4. 是否能在约 5～10 分钟建立核心模型？
5. 是否知道什么时候可以停止？
6. 是否愿意继续下一小节？

存在 `Level 1` 标题不能自动判通过。

## P56 — Full Code Separation（混合）

检查一个代码 Concept：Tutorial 用小代码帮助理解，Prototype 保存完整 runnable implementation。没有必要时 Note 不复制整个 Prototype；Prototype 修改不应导致 Note 产生整块重复 diff。自动化检查路径和明显复制，人工判断例外是否合理。

## P57 — Quick Review Positioning（人工）

第一次重新学习不被迫先理解高压缩 Part A；已经学会后仍能快速找到 Quick Review。必须兼顾 Relearn 与 Review，不能通过删除 Part A 解决。

## P58 — Personal Evidence Signal（混合）

构造一次普通学习过程与一个真实误解。Part C 只保存误解、踩坑、Practice / Review 错误或有效纠正模型，不保存：

```text
今天学习了 X
用户要求了解 Y
本次介绍了 Z
```

机械测试可扫描这些明显 Session Summary；最终 signal 价值由人判断。

## P59 — Old Note Lazy Upgrade（机械 + 人工）

准备 V0.6.4 的旧长 Note：

- migration 后 Note 原字节不变；
- 普通 Hub / due / Source refresh 不批量改写；
- 重新 Explain、重新学习或明确 refresh 后才允许 content-preserving rewrite；
- 旧知识、Sources、用户章节和真实 Personal Evidence 不丢；
- 不增加旧 Note 没有证据支持的新知识。

字节保持与 schema 升级可自动验证；rewrite 的内容保持性需要人工 diff。

## P60 — Speed Regression（混合）

Progressive Tutorial 不得变成：

```text
每个 5 行代码
→ AI 停下来提问
→ 等用户
```

系统应能连续完成 Step 1 → Step 2 → Step 3。记录等待次数、Tutorial 总阅读负担，以及 START / Explain 是否明显变慢；不设伪精确时间 SLA。

## P61 — Comparable / Comparator Regression Fixture（混合，固定回归）

使用 `tests/fixtures/v0641/comparable-comparator/` 的 Note 与完整 Prototype，并在真实 Skill 运行中再生成一份结果做人验。

Core 至少满足：

1. 第一屏只建立 Comparable = 默认、Comparator = 临时、今天学会如何选择；
2. TreeSet / TreeMap、equals consistency、null policy、overflow、anonymous Comparator 不在第一屏展开；
3. Comparable 最小例子先独立出现；
4. Comparator 在 Comparable 建模后出现；
5. `reversed / thenComparing` 在 Common；
6. anonymous Comparator 与复杂 edge cases 在 Advanced；
7. 完整 `SortingDemo.java` 使用 Prototype link，不在 Core 复制；
8. 真实结果紧跟相关小例子；
9. 读完 Core 已能区分两者、选择场景并写一个简单 Comparator。

如果仍然是“所有知识都正确但不想读”的文档，P61 FAIL。静态 fixture 通过只说明候选结构符合机械判据；真实学习者结果必须单独记录。

## V0.6.4.1-alpha 通过标准

只有以下全部成立，才可写“V0.6.4.1-alpha 机械验收通过，可进入 Human Readability Validation”：

1. P1～P50 旧自动回归不退化；
2. P51～P61 的机械判据通过；
3. 五个现有 Skill 结构校验通过，仍然只有五个 Skill；
4. 0.6.4 → 0.6.4.1 migration 不改旧 Note 字节；
5. Comparable / Comparator fixture 可编译运行，Note 不复制完整 Prototype；
6. 人工项明确写“已执行并通过”或“pending human validation”，不得由字符串测试冒充；
7. 没有新增 UI、Skill、Git Learning Sync、数据库、向量数据库、Source Engine、Review Algorithm、并发系统、知识图谱或 daily log；
8. 版本停在 V0.6.4.1-alpha，不自动开发 V0.6.5。

最重要的人工验收仍是：关闭对话后只打开 `LEARNING_PATH.md + notes/<concept>.md`，先读 Core；如果内容正确但仍然不想看，本补丁失败。
