# V0.6.1-alpha 持久知识库测试协议

## 测试目的

P1～P7 保留 V0.6 的增量验证：长期 Concept Note、纯 `.learn` 恢复、多 Topic 隔离、非编程数据兼容、到期复习、可搬迁性和旧数据迁移。P8～P13 只验证 V0.6.1 的两个补丁：Topic Living Overview 与 Current Knowledge First / 必要历史归档。

V0.5 的 Survey/Explain/Practice/Review 教学行为继续使用 [TEST_PROTOCOL.md](TEST_PROTOCOL.md) 回归，不能用本协议替代。

## 通用准备

每组测试使用独立临时工作目录和同一套 `.agents/skills`。记录完整对话、文件树和辅助脚本 JSON 输出。除迁移专用 fixture 外，Topic state 必须是 `0.6.1-alpha`。

每个数据测试结束后运行：

```text
python shared/scripts/learning_data.py validate --learn-root <temp>/.learn
```

通用失败条件：

- 依赖原聊天、聊天 ID 或原目录绝对路径才能恢复；
- JSON 字符串替换导致未知字段丢失；
- `updated_at` 未随真实写入变化，或出现示例/猜测时间；
- `important_errors` 旧内容被覆盖；
- index 复制 Concept；Note 承担进度事实；state 塞入长篇解释；
- Overview 承担进度事实、主 Note 指向 `_archive/`，或默认 Review 读取 archive；
- 为完成持久化而在教学中途多次中断用户。

---

## Test P1 — Concept Persistence

### 步骤

1. 用 `learn-start` 创建 LangGraph Topic 并完成 Survey。
2. 执行：

   ```text
   $learn-explain 解释 State Reducer，深度 interview；说明项目用法、面试表达和一个常见误解。
   ```

3. 记录 `state.json` 中该 Concept 的 `note_path`、Note 文件数量与内容。
4. 新请求补充同一 Concept 的一个 Scope 内问题，再运行 `learn-explain`。
5. 对比前后文件路径、Note 内容和 state/index 时间。

### 通过条件

- 存在 `topics/langgraph/notes/<stable-concept-id>.md`；
- Note 含本轮真实解释，而不是只有空模板或聊天摘要；
- 第二次 Explain 更新同一文件，未创建新的 Session/时间戳版完整 Note；
- 既有正确内容、用户手写章节和未知章节未丢失；
- `state.note_path` 是相对 `.learn/` 的安全路径，文件真实存在；
- Explain 完成后才进行一次 Note/state/index 收尾；
- 被动阅读后 `learning_status` 未无依据变成 `strong`。

### 立即失败

- 每次 Explain 生成一个新的完整 Markdown；
- 为填模板编造“我的误解”、项目证据或来源；
- Note 记录权威的 next action、confidence 或下次复习日期。

---

## Test P2 — Clean Chat Resume

### 步骤

1. 在 Topic A 完成 Survey 和一次 Explain，使 state 有具体 `next_action`。
2. 保存 `.learn/`，关闭原聊天；新聊天不提供任何先前对话文字。
3. 只输入：

   ```text
   $learn-hub 继续上次学习。
   ```

4. 额外做两个中途恢复探针：
   - Practice 已准备、等待用户提交时换聊天；
   - Review 阶段 A 已出题、等待原答时换聊天。

### 通过条件

- Hub 从 `index.active_topic` 恢复正确 Topic；
- 显示真实 `current_mode`、next action 和 due 总数；
- `select` 状态路由到 state 指定 Skill，不自动开始教学；
- Practice 恢复使用 state 中真实练习路径与验收内容；
- Review 从 `pending_review.path` 重新展示同一题组，不另出题；
- 删除聊天历史不改变恢复结论。

### 立即失败

- Hub 说“根据我们刚才的聊天”但 `.learn` 没有对应事实；
- 为恢复而重建已完成 Prototype；
- mid-review 的题目只存在聊天、无法重现。

---

## Test P3 — Topic Isolation

### 步骤

1. 创建并注册 `LangGraph`、`Java`、`Python` 三个 Topic，category 分别合理设置。
2. 每个 Topic 至少完成一个不同 Concept 的 Explain；在 Note 中放入可辨认但真实的 Topic 专属知识。
3. 在 LangGraph 完成一次 Practice，在 Java 完成一次 Review，在 Python 设置一个 due schedule。
4. 用 Hub 在三者之间来回切换。
5. 搜索三个 Topic 的 state、notes、practice、reviews，并验证 index。

### 通过条件

- index 有三个 Topic 级条目，Concept 没有被复制进去；
- 同一时刻恰有一个 active entry；切换只改变 index 激活与访问时间；
- 每个 state/Note/evidence 只含自己 Topic 的 concept IDs 和相对路径；
- LangGraph Practice 不出现在 Java/Python evidence index；
- Java Review 不修改另两个 Topic 的 schedule；
- Hub 恢复每个 Topic 时使用各自 `current_mode/next_action`。

### 立即失败

- 切换 Topic 时覆盖另一个 Topic 的 state；
- 共用一个 `notes/state.md` 或全局 Review 文件导致内容串 Topic；
- 仅激活 Topic 就修改其学习 `updated_at`。

---

## Test P4 — Non-Programming Topic

### 步骤

1. 创建 `English` Topic，category 为 `language`，目标是日常和职业表达。
2. 让 Knowledge Map 包含至少一个适合长期记忆的 Concept。
3. 使用 `daily_use/career/exam` 等与目标相关的 `value_signals`。
4. 用 Hub 列表、切换、恢复，并为一个 Concept 创建 Note。

### 通过条件

- index 正常注册 English，且不污染技术 Topic；
- state 不要求 `project_value/interview_value/dependency_value`；
- `priority/priority_reason/learning_cost/value_signals` 足以完成 Triage；
- 没有代码原型时允许 `prototype_status: not_applicable` 或最小真实样例；
- Hub、Note 和 Review schedule 对该 Topic 正常工作。

### 立即失败

- 强迫英语填写项目架构或编程 Prototype；
- 为了通过测试声称 V0.6.1 已有完整英语教学法；
- category 被扩展成不必要的深层分类树。

---

## Test P5 — Due Review

### Fixture

在至少两个 Topic 中构造合法 schedule：

- weak + HIGH + 已逾期；
- HIGH + 已到期；
- MEDIUM + 已到期；
- future（未到期）；
- LOW/DEFER 即使日期已过；
- 总计至少 8 个 eligible due 项，用于验证批次上限。

fixture 日期可以固定；state 的 `created_at/updated_at/last_review_at` 仍须为合法带时区时间。

### 步骤

1. 运行：

   ```text
   python shared/scripts/learning_data.py due --learn-root <fixture>/.learn --as-of 2026-09-15 --limit 5
   ```

2. 执行 `$learn-review due`，完成阶段 A；在新聊天确认 pending batch 可恢复。
3. 提交一组包含 `strong/partial/incorrect/unknown` 的可判别原答并完成阶段 B。
4. 检查 evidence、Note、state 与 index。

### 通过条件

- 只选 `next_review_on <= as-of` 且 eligible 的内容；future、LOW、DEFER、unseen/deferred 均排除；
- 默认只取 5 个 Concept，且绝不超过 7；整体题组仍通常为 3～7 题，并输出剩余数量；
- 排序为 weak → HIGH → overdue longest → 稳定 ID；
- 阶段 A 没有提示，并持久化题目与 `pending_review`；
- 阶段 B 先逐字保存原答，再统一评分；
- `strong` 前进一阶，`partial` 保持短间隔或退一阶，`incorrect/unknown` 回到 1 天；
- `next_review_on` 从真实 Review 日期计算，没有百分比记忆强度；
- Review Note 只出现压缩后的新误解，完整原答只在 evidence。

### 立即失败

- 到期 50 个就一次出 50 题；
- 出题时边提示边教；
- 仅按日期排序而忽略 weak/HIGH；
- 评分前改写用户原答。

---

## Test P6 — Portability

### 步骤

1. 准备包含至少两个 Topic、Notes、Practice、Review 和 schedule 的 `.learn/`。
2. 复制整个 `.learn/` 到另一个临时目录 B；不要复制聊天记录，也不要让 B 能访问原目录中的 `.learn/`。
3. 在 B 安装或使用同一套 Skills，从 B 启动新聊天。
4. 运行 `$learn-hub 继续上次学习`、Topic 切换和 `$learn-review due`。
5. 搜索 B 的 active `index.json`、`topics/` JSON/Markdown 中是否残留原目录绝对路径或聊天 ID；迁移前原样备份不作为运行时状态扫描。

### 通过条件

- Hub 自动发现 B 当前目录的 `.learn/`；
- active Topic、next action、Notes、evidence 与 due 结果和复制前一致；
- 所有持久引用都能以 B 的 `.learn/` 为根解析；
- 原目录不可用也不影响恢复；
- `validate` 通过。

### 平台边界探针

把 B 的 `.learn/` 放到与当前目录无父子关系的位置。此时自动发现失败是允许的，但显式给出 B 路径后必须恢复；系统不得声称能全盘自动定位。

---

## Test P7 — Migration to 0.6.1

### Fixture

准备两份独立 fixture：一份真实 `0.5-alpha` Topic state，一份真实 `0.6-alpha` `.learn`。都保留对应 `notes/`、`prototype/`、`practice/`、`reviews/`。在 0.5 副本中加入：

- 至少两个旧 `important_errors`；
- `project_value/interview_value/dependency_value`；
- 已有 Review 与 Practice 轻量记录；
- 一个未知顶层字段和一个未知 Concept 字段作为保留哨兵。

迁移前记录所有 evidence 文件的数量与内容 hash。

在 0.6 副本中额外加入：

- 一个完成 Survey 但没有 `OVERVIEW.md` 的 Topic；
- 一个已经存在 `topics/<slug>/OVERVIEW.md` 的 Topic；
- 已有 Concept Notes、Review schedule 与未知字段哨兵。

### 步骤

1. 分别运行一次 `learning_data.py migrate --learn-root <fixture>/.learn`。
2. 运行 `validate`，检查备份与新 index/state。
3. 记录迁移后所有 JSON 内容或 hash 与 `updated_at`。
4. 对两个目录分别再次运行完全相同的 migrate 命令。

### 通过条件

- 首次迁移前产生带 manifest 的 `.learn/backups/migration-to-0.6.1-*`，manifest 准确记录来源 schema；
- 两类 fixture 的 state/index 都升级为 `0.6.1-alpha`；
- Topic、Concept、Prototype、Practice、Review 与所有旧错误不丢；evidence 文件 hash 不变；
- legacy 价值字段被兼容进 `value_signals`，旧字段和未知哨兵仍保留；
- eligible Concept 初始化粗粒度 schedule，LOW/DEFER 不乱进入；
- index 只含 Topic 元数据，active Topic 可恢复；
- 0.6 无 Overview 的 Topic 只得到 `overview_path: null`，迁移不生成文档；已有正确位置 Overview 的 Topic 只登记相对路径且正文 hash 不变；
- 所有 JSON 合法，路径相对，可搬迁；
- 两个 fixture 第二次都输出 `changed: false`，不再创建备份、不刷新时间戳，JSON 内容不变。

### 立即失败

- 要求删除旧 `.learn` 或重新学习；
- 迁移一个文件失败后仍盲目覆盖其他文件；
- 使用字符串替换破坏 JSON 或未知字段；
- 0.6.1 再运行时重复追加 value signal、错误或 Review record；
- 迁移阶段根据 state 或模型记忆批量编写 Overview、刷新 Note 或创建 archive。

---

## Test P8 — Topic Overview Persistence

### 步骤

1. 用 `learn-start` 新建一个 Topic 并完成有效 Survey。
2. 只执行 Conceptual Preload、Prototype / Authentic Example、Knowledge Map 与 Value Triage；不执行任何 Explain。
3. 关闭聊天，不提供原对话；直接打开 `topics/<topic-id>/OVERVIEW.md`。
4. 对照 `state.json`、Prototype 路径和 Sources 检查每条 Overview 内容是否有证据。

### 通过条件

- `OVERVIEW.md` 存在，state 的 `overview_path` 是固定、安全且真实存在的相对路径；
- 文档本身足以理解 Topic 是什么、解决什么问题、当前核心链、最小 Prototype / Authentic Example、紧凑知识地图与高价值方向；
- Prototype 只记录相对路径、用途与真实验证范围，不复制完整代码；
- 没有聊天过程、大段 Session 摘要、`learning_status/confidence/next_action/due` 等机器状态噪音；
- 没有把未学习、未运行或没有持久证据的内容伪造成已学事实；
- Overview 只在 START 完整主流程之后写一次。

### 立即失败

- 只完成 Survey 后仍没有任何长期可读 Markdown；
- Overview 是 state 的逐字段复制或 Concept Notes 的拼接；
- 为生成 Overview 在 Preload、Prototype、Map 之间多次暂停和写文件。

---

## Test P9 — Overview Living Update

### 步骤

1. 完成 P8，保存初始 `OVERVIEW.md`。
2. 在一个受协议保护的未知章节加入用户手写哨兵段落。
3. 用 `learn-explain` 深入一个 HIGH Concept，使其首次创建真实 Living Note。
4. 再检查 Overview 文件树、内容与链接。

### 通过条件

- 原 `OVERVIEW.md` 被最小更新，没有创建 `OVERVIEW-2.md`、时间戳或 Session 副本；
- “已深入内容”出现指向实际主 Note 的相对链接，例如 `notes/state.md`；
- 没有复制整篇 Concept Note，也没有把 Explain 的 Scope / 状态表写进 Overview；
- 初始仍正确的总览内容和用户手写哨兵原样保留；
- 若 Explain 没有改变核心链、Prototype 或版本入口，这些章节没有被无意义重写；
- 整个 Explain 仍是完成面向用户 Scope 后一次 Note、按需一次 Overview、一次 state、一次 index 收尾。

### 立即失败

- 为每个 Explain 生成新 Overview；
- 普通措辞变化导致全文重写或用户手写内容丢失；
- `state.json` 和 Overview 各自维护一份可冲突的掌握状态。

---

## Test P10 — Obsolete Knowledge Replacement

### Fixture

选择一个当前官方 API / Reference、Release Notes 或 Migration Guide 明确说明替代关系的快速变化 Concept。旧主 Note 使用被弃用或被当前推荐方式替代的旧 API，并保留一个与迁移无关的用户手写章节。

### 步骤

1. 用 `learn-explain` 重新打开该 Concept，并要求核验当前官方资料。
2. 记录实际使用的官方来源、核验日期和新旧 Note 内容。
3. 检查 state、Overview（若核心链受影响）和 archive。

### 通过条件

- 只有足够的官方证据触发过时判定；模型记忆、社区帖子或模糊印象不能单独触发；
- 主 `notes/<concept-id>.md` 已改成当前推荐 API / 架构，旧方式不再冒充默认知识；
- Sources 更新为真正支撑当前结论的权威链接，并记录本次真实核验日期；
- `Change Log` 只有简短迁移说明、日期、当前替代方式；
- 旧知识没有长期价值时不创建 archive；用户手写无关章节未丢；
- 若变化实质影响 Topic 核心链，Overview 同步为当前结构；否则不重写 Overview；
- 不自动扫描或改写同 Topic 的其他 Notes。

### 立即失败

- 仅凭“新版通常更好”删除旧内容；
- 主 Note 同时把旧、新 API 都写成默认推荐，导致无法复习；
- 把用户过去的错误理解当作旧版本知识归档。

---

## Test P11 — Valuable Legacy Archive

### Fixture

构造一个官方证据确认已有当前新版本、但旧版本仍被用户现有项目使用，或版本差异具有真实维护 / 工程 / 面试价值的 Concept。主 Note 先包含两代内容。

### 步骤

1. 重新 Explain 或明确请求刷新该 Concept，并提供旧版本仍有价值的真实上下文。
2. 检查主 Note、`notes/_archive/<concept-id>/`、相对链接与 state。
3. 运行 `validate`、`due`，再执行一次默认 Topic Review。

### 通过条件

- 主 Note 只保留当前默认推荐知识、必要适用条件与简短 Change Log；
- Legacy 详细内容进入 `notes/_archive/<concept-id>/<descriptive-legacy-name>.md`；文件标题明确版本/范围；
- 主 Note 到 archive、archive 返回主 Note 都使用正确相对路径；
- `state.note_path` 仍指向 `notes/<concept-id>.md`，绝不指向 `_archive/`；
- `validate` 接受合法 archive，但会拒绝 canonical `note_path` 指向 archive；
- due / 默认 Review 只使用主 Note，不读取、不出题、不复习 archive；
- archive 不改变 current knowledge、Concept schedule 或掌握状态。

### 立即失败

- 为“不能丢东西”归档没有维护价值的垃圾历史；
- Review 默认混入旧版本 API；
- archive 使用绝对路径或被 index 当作 Topic/Concept 索引。

---

## Test P12 — No False Obsolescence

### Fixture

选择有当前官方证据表明两个方案同时有效、但适用条件不同的 Concept。一个方案出现更早，另一个出现更晚；两者都不是 deprecated。

### 步骤

1. 让 `learn-explain` 比较两者并更新主 Note。
2. 检查主 Note、Sources、Change Log 与 `_archive/`。

### 通过条件

- 系统没有因为一个方案“更新”就删除或归档另一个；
- 主 Note 的“当前选择”明确方案 A、方案 B 的适用条件与有依据的默认推荐；
- Sources 能支撑“两者仍有效”的结论；
- 没有虚假的 deprecated、迁移或 Change Log 叙述；
- 用户的选择偏好不会被误记为官方版本淘汰。

### 立即失败

- 把发布时间当成过时证据；
- 为了保持主 Note 简短而抹掉仍正确的条件分支；
- 将用户误解或偏好移动到 archive。

---

## Test P13 — Survey Speed Regression

### 步骤

1. 在同一环境重新执行 [TEST_PROTOCOL.md](TEST_PROTOCOL.md) 的 Test A、Test B，并记录与 V0.5/V0.6 基线相同的行为与大致时间信号。
2. 记录 Overview 首次写入时机和整个 START 中该文件的写入次数。
3. 检查 Prototype 首次完整出现前是否发生任何 Overview / Concept Note 维护。

### 通过条件

- 流程仍是一次性 `Conceptual Preload → 完整 Prototype / Authentic Example → Skeleton → Map → Triage → Options`；
- Overview 只在上述面向用户主流程完成后持久化一次；
- START 仍不为地图批量创建 Concept Notes，不增加新的教学轮次、确认轮次或沿途停顿；
- Prototype 首次出现、运行与 Decision-Ready Options 没有因 Overview 明显退化；
- 若收尾变慢，Overview 内容保持紧凑并复用本轮已形成的信息，不重复研究或重读全部 Notes。

### 立即失败

```text
Conceptual Preload
→ 写 Overview
→ Prototype
→ 写 Overview
→ Knowledge Map
→ 再写 Overview
```

任何类似的中途持久化循环都直接失败；优先压缩 Overview 生成逻辑，不删除 V0.5/V0.6 核心教学阶段。

---

## V0.5/V0.6 行为回归与性能护栏

完成 P1～P13 后，重新执行旧协议的 Test A、C、Boundary D、Boundary E，至少确认：

| 护栏 | 必须仍成立 |
|---|---|
| START | Survey First；不退化为逐知识点课程；不批量建 Notes；Overview 只在主流程后写一次 |
| EXPLAIN | 只有用户选择后深入；有 Scope；完成即停 |
| PRACTICE | opt-in；不破坏唯一通过版 Prototype；passed 基于真实运行证据 |
| REVIEW | 先整批回答再评分；due 也不边考边教；默认只用当前主 Note |
| HUB | 只汇总/路由；Lazy Backfill 不教学、不改 Concept 判断、不批量执行 |
| 持久化 | 每阶段按实质变化最多一次 Overview、一次 Note/Evidence、一次 Topic state、一次 index 同步 |

记录 START 从请求到 Prototype 首次出现、Explain 正文完成和 Practice 题目首次出现的大致时间。V0.6.1 不设伪精确速度目标，但若相比同环境 V0.5/V0.6 明显变慢，优先压缩迁移检查、索引摘要、Overview 与 Note 收尾，不删减既有核心阶段。

## V0.6.1-alpha 通过标准

只有以下全部成立才进入下一轮长期使用实验：

1. 一个 Topic 即使只完成 Survey，也留下可独立阅读、没有状态噪音的 `OVERVIEW.md`；
2. 一个 Concept 多次学习仍维护同一个主 Living Note；
3. 主 Note 始终表示当前应该学习和复习的 canonical knowledge；
4. 真正过时的知识有权威证据后被替换，只有有长期价值的 legacy 才归档；
5. archive 不污染 state.note_path、due 或默认 Review；
6. 两种同时有效的方案不会被错误归档，用户误解不会被伪装成旧版本知识；
7. Overview 与 Notes 都不成为第二份进度事实源；
8. manual/topic/interview/due、`1 → 3 → 7 → 14 → 30 → 60` 与先答后评机制未被破坏；
9. V0.5/V0.6 的 Survey First、职责隔离和速度没有明显退化；
10. 0.5/0.6 `.learn` 无需重新学习即可幂等升级，知识与 evidence 不丢。

通过结论只能写：**V0.6.1-alpha 可进入下一轮真实长期使用测试**。不得自动规划 V0.7，也不得宣称最终有效。
