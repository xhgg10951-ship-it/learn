# V0.5-alpha ～ V0.6.4.4.1-alpha → V0.6.5-alpha 迁移协议

## 目标与非目标

迁移必须保留已有 Topic、Overview、Concept Notes、Prototype、Practice、Review、Source Registry / Index、`important_errors`、用户手写内容和所有未知字段。它只升级机器 schema、规范安全路径、初始化缺失 Registry、标记待 Lazy Grounding、登记早期版本缺失的兼容字段，并处理明确的 legacy Topic 日志污染。

迁移不要求重新学习，不批量刷新知识，也不调用模型生成正文。尤其禁止：

- 把 V0.6.1 摘要 Note 自动扩写成虚假的 Part B；
- 批量生成 Knowledge Tree、Mermaid 或 Weekly；
- 根据旧 state 猜测或生成 `LEARNING_PATH.md`、Guided Walkthrough、Primer 或 teaching mode；
- 根据旧 Prototype、Note 或 Topic 名猜测 Micro / Incremental / Diagram 等 Artifact Strategy；
- 根据旧 `working`、confidence、Note 或聊天痕迹猜测 teaching delivery、understanding、practice、review 或 human validation；
- 回溯旧聊天、猜测旧 Dialogue 是否完整，或伪造 `dialogue_delivered` / Cognitive Unit trace；
- 保存 conversation ID、transcript、prompt、Share Link 或 chain-of-thought；
- 批量注册外部资源、下载文章 / 视频 / 字幕，或自动缩短旧 Note；
- 把旧 `tutorial_quality.status: complete` 转换成 structural passed、self-sufficiency candidate 或 human passed；
- 因版本升级改写 Note、Overview、Practice、Review、Prototype 正文；
- 删除旧 Prototype、把 durable example 自动改成 ephemeral，或把临时运行路径写入 state；
- 把 V0.6.4 的长 Tutorial 自动重排成 Core / Common / Advanced，或批量“优化”全部 Notes；
- 把旧 state 中的 URL、模型记忆或 Topic 名猜成新 Source，或在迁移时联网核验；
- 给旧 Note 自动插入 `[Sxxx]`、Sources Section、evidence anchor 或 Change Log；
- 删除无把握的数据。

旧 Note 没有 Tutorial-grade Detailed Learning/citation、旧 Overview 没有 Learning Map，迁移后都保持原样；V0.6.4.3 Narrative Note 也保持原字节，不自动获得 Dialogue Sufficiency / Cognitive Parity 判定。只有用户真正重新 Start / Explain / 学习当前 Scope，或明确 refresh tutorial 时，V0.6.4.4 Dialogue-first Contract 才作用于受影响部分。V0.6.5 保持 Pedagogy Freeze，不借 migration 重做教学结构。

## 标准入口

五个 Skill 首次读写发现到的 `.learn/` 时检查 schema。遇到 `0.5-alpha`～`0.6.4.4.1-alpha`、缺失 index/Source Registry，或 Topic 根目录的明确 legacy 周志时运行：

```text
python shared/scripts/learning_data.py migrate --learn-root <path-to-.learn>
python shared/scripts/learning_data.py validate --learn-root <path-to-.learn>
python shared/scripts/source_data.py validate --learn-root <path-to-.learn>
```

脚本只依赖 Python 标准库。没有 Python 时必须执行等价的“完整解析 → revision 记录 → 备份 → 结构化修改 → 写前复查 → 原子写入 → 再解析验证”，不得字符串替换。

## 安全顺序

1. 发现并完整解析全部 `topics/*/state.json` 与现有 `index.json`。
2. 记录每个源文件的 SHA-256 revision；未知 schema 或损坏 JSON 立即停止。
3. 在内存中计算全部结果，不覆盖源文件。
4. 识别缺失的 Topic Source Registry，以及 Topic 根目录中精确匹配的 `STUDY-LOG.md`、`WEEKLY-*.md`。
5. 写入前复查文件集合与 revision；任何变化停止并要求重试。
6. 仅在确有变化时备份到：

   ```text
  .learn/backups/migration-to-0.6.5-<real-timestamp>/
   ```

7. 以 expected revision 原子写入 state、index、现有 Source Registry / Index 的 schema 与缺失的空 Registry；写后重新解析。Registry 路径若并发出现则停止，绝不覆盖。
8. 将已备份且 revision 未变的 legacy 日志安全移动到 `journals/legacy/`。
9. 运行 learning/source 双验证；报告备份、迁移 Topic、初始化的 Registry、移动的 legacy 文件与 warning。

备份 manifest 的时间来自 helper 真实系统时间，记录来源 schema、目标 schema 与复制文件。并发冲突时不静默覆盖；已经完成的单文件原子写入可由幂等重跑安全收敛。

## 0.6.4.4.1-alpha → 0.6.5-alpha

这是本版直接迁移，仍是严格 Lazy / safe migration：

- state、global index、Source Registry 与已有 Source Index 的 `schema_version` 升级为 `0.6.5-alpha`，未知字段保留；
- 每条 Source 只增加保守 `sync_policy`：URL 为 `metadata_only`；`.learn` 内用户拥有且不在 raw materials 的 Markdown / text / code 为 `tracked`；其他 local material 为 `local_only`；
- 不改写 Note、Overview、Learning Path、Prototype、Practice、Review、Journal、archive 或 raw material 正文；
- 不修改 confidence、understanding、practice/review evidence、schedule、next action 或 Lesson 边界；
- 不移动 project-local `.learn`、不初始化 nested Git、不创建 remote、不 push；
- 只有用户明确执行 Personal Home import 时，才按“validate old → backup old → copy → migrate copy → validate new → configure machine path → Git init/reuse → initial snapshot”执行；源目录保留，不 silent move；
- 第一次 Git snapshot 只使用 `init: import existing learning memory`，不伪造历史学习日期。

Learning Home 绝对路径只写机器配置，不进入 Personal Repository。`repository.json` 只保存 repository mode 与 `auto_commit`，不进入 Topic state，也不保存 Git SHA、remote、credentials 或 conversation metadata。

## 0.6.4.4-alpha → 0.6.5-alpha

这是本补丁的直接迁移，也是严格 Lazy Migration：

- state、global index、Source Registry 与已有可重建 Source Index 的 `schema_version` 只升级为 `0.6.5-alpha`；全部已知和未知字段保留；
- Note、Overview、Learning Path、Prototype、Practice、Review、archive 与 Source materials 字节不变；尤其不自动合并旧 B+ Tree Notes 或旧五课路线；
- 不根据旧 Lesson 标题、Concept family、`seen`、Note 内容或 next action 猜测哪些 Lesson 应合并、哪些 Concept 应改为 Optional；
- 不新增持久 Lesson / Pace 算法字段，不伪造 Main Question、Target Capability、Required CUs 或 Capability Closure evidence；
- 只有新 Topic、新 Learning Path、用户明确 refresh，或继续尚未完成路线时，才按当前 Target 做 Lesson Cohesion 与 Core / Optional 判断；
- 已完成或历史 Learning Path 保持原样，用户旧状态与历史 next action 不批量改写。

## 0.6.4.3-alpha → 0.6.5-alpha

这是本补丁的主要迁移，也是严格 Lazy Migration：

- state、global index、Source Registry 与已有可重建 Source Index 的 `schema_version` 只升级为 `0.6.5-alpha`；全部已知和未知字段保留；
- Note、Overview、Learning Path、Prototype、Practice、Review、archive 与 Source materials 字节不变；
- 不检查或猜测旧 Dialogue 是否充分，不创建 CU trace，不增加 `last_teaching_surface`；现有 Path / Note 已足够恢复，因此 state 保持最小；
- 不把旧 `teaching_delivery: delivered` 重新解释为 Conversation Sufficiency passed；它只保留当时语义；
- 不批量选择或注册 Teaching Resource，不缩短旧 Note，不改变旧 Source roles；
- 新 Explain / refresh 才执行 Teaching Surface Selection、Conversation Sufficiency、Cognitive Parity 与 Persistence Fidelity gates；
- Review 只有获得真实用户反馈时才记录 `dialogue_teaching_gap / note_relearning_gap / resource_selection_gap`，不回溯猜测。

## 0.6.4.2-alpha → 0.6.5-alpha

这是本补丁的主要迁移：

- state、global index、Source Registry 与已有可重建 Source Index 的 `schema_version` 只升级为 `0.6.5-alpha`；全部已知和未知字段保留；
- Note、Overview、Learning Path、Prototype、Practice、Review、archive 与 Source materials 字节不变；不增加 Main Question，不重排 Part A/B/C，不删除空章节；
- 旧 `learning_status`、confidence、Practice / Review 记录保持原样，不新增 `learning_evidence`，因为 migration 无法诚实判断 delivery、understanding、practice 或 review 层次；
- 旧 `tutorial_quality.status: complete / incomplete` 原样保留为 legacy quality，验证器只提示下次 Lazy Refresh；不自动转换 split quality，更不生成 `human_validation: passed`；
- 不新增或猜测 `tutorial_issues`，不把旧 weak area 重新分类；
- 下一次用户真正 Explain / refresh 当前 Concept 时，才用 Problem Before Taxonomy、Cognitive Units、Learning Bridge、Learner Surface 与 split quality 最小更新受影响部分；
- 下一次 Review 明确暴露 Note 本身无法重学时，才记录 `tutorial_gap`；不得回溯猜测。

## 0.6.4.1-alpha → 0.6.5-alpha

这是本补丁的主要迁移：

- state、global index、Source Registry 与已有可重建 Source Index 的 `schema_version` 只升级为 `0.6.5-alpha`；全部已知和未知字段保留；
- Note、Overview、Learning Path、Prototype、Practice、Review、archive 与 Source materials 字节不变；
- 不删除历史 Prototype，不根据其存在与否推断新的 Artifact Strategy，也不创建 ephemeral example；
- 不向 state 增加猜测性的 `teaching_artifact`，不记录临时目录或临时源码路径；
- 下次用户真正 Start / Explain / 重新学习当前 Scope 时，Skill 才按当前证据选择 Micro、Incremental、Complete Prototype、Diagram / Table / Analogy 或 Mixed；
- 普通 migration、Hub 列表、due Review 与 Source refresh 都不能触发批量 Note 重排或 Artifact 转换。

## 0.6.4-alpha → 0.6.5-alpha

这是本补丁的主要迁移：

- state、global index、Source Registry 与已有可重建 Source Index 的 `schema_version` 只升级为 `0.6.5-alpha`；全部已知和未知字段保留；
- Note、Overview、Learning Path、Prototype、Practice、Review、archive 与 Source materials 字节不变；
- 不扫描 Markdown 代码块，不生成 Tutorial Entry、Reading Levels、Stop Point 或新的 `tutorial_quality`；
- 下次用户真正 Explain / 重新学习该 Concept，或明确 refresh tutorial 时，才完整读取旧 Note 并执行 content-preserving readability rewrite：保留 current knowledge、Sources、用户章节与真实 Personal Evidence，不凭模型补知识；
- 普通 migration、Hub 列表、due Review 与 Source refresh 都不能触发批量 Tutorial rewrite。

## 0.6.3-alpha → 0.6.5-alpha

这是本次增量的主要迁移：

- state、global index、Source Registry 与已有可重建 Source Index 的 `schema_version` 升级为 `0.6.5-alpha`；Source IDs、metadata、roles 缺失状态、chunks 与未知字段保留；
- state 缺字段时增加 `learning_path_path: null` 与 `teaching_strategy: null`；
- 不生成 `LEARNING_PATH.md`，不根据旧 `seen` 猜课程进度或 teaching mode；
- 不自动给旧 Source 增加 `roles`；缺失 roles 按旧 Evidence 语义兼容，下一次真实使用时才最小标注；
- 不改 Note / Overview / Prototype / Practice / Review 字节，不给旧 Note 添加 Tutorial Quality、代码阅读顺序或运行结果；
- 下一次用户真实进入 Topic 时，才基于当前 state、Overview、Notes、Prototype 与 Sources Lazy Build Learning Path；下一次 Explain 才能升级 Tutorial。

## 0.6.2-alpha → 0.6.5-alpha

这是本次增量升级的主要迁移：

- state 与 index 的 `schema_version` 升级为 `0.6.5-alpha`；
- 每个 Topic 创建唯一空 `sources/registry.json`，时间来自迁移 helper；已有 Registry 不覆盖；
- 每个缺失新字段的 Concept 增加 `source_grounding: {status: unverified, source_ids: [], last_verified_at: null}`；
- 旧 `survey.source_verification` 若存在，只保留为历史 metadata，并增加空 `source_ids` 与 `freshness: not_verified`；不把 inline URL 自动导入 Registry；
- 已有 Note、Overview、Prototype、Practice、Review、archive 和未知字段保持原样；Note 字节与 hash 不因迁移变化；
- 不创建 `sources/index.json`，因为它是需要真实 local Source 才能构建的可重建缓存。

迁移后的 `unverified` 不是损坏。下一次 Start/Explain/Practice/Review 只对当前 Scope 注册 Sources、补 citation 并验证；Hub 不批量扫描重写。

## 0.6.1-alpha → 0.6.5-alpha

### Topic state 与 index

- 先保留 V0.6.2 已验证的结构兼容升级，再加入上述 V0.6.3 空 Registry 与 Lazy Grounding 标记。
- `overview_path`、Concept、schedule、evidence index、`important_errors` 与未知字段原样保留。
- 若正确位置已有 Overview 但 state 路径为空，可只登记安全相对路径；不改正文。
- `updated_at` 只在 JSON 实际升级时由 helper 写入真实时间。
- index 继续只保存 Topic 元数据，不加入 Note、树或 Journal 路径。

### Markdown 与 evidence

- 不扫描或改写已有 Note/Overview 内容，不自动创建 Part A/B/C 标题。
- 不把旧摘要误标成 Detailed Learning。
- 不生成 Learning Map 或 Weekly。
- 不修改 `notes/_archive/`、Prototype、Practice、Review 的内容或 hash。

## 0.6-alpha → 0.6.5-alpha

在保留 0.6 已有字段和未知字段的基础上：

- 升级 schema；
- 若真实 `topics/<slug>/OVERVIEW.md` 存在则登记，否则 `overview_path: null`；
- 保留 note path、schedule、错误与 evidence；
- 不根据 state 生成 Overview、Tree、Note 或 Journal。

完成 Survey 但缺 Overview 的 Topic 以后按 Overview 协议做证据化 Lazy Backfill。`overview_path: null` 是合法迁移结果。

## 0.5-alpha → 0.6.5-alpha

继续保留 V0.6 已验证的兼容映射：

- 缺少 `category` 时使用中性 `other`；
- 缺少 `target.context` 且有 `target.project_context` 时复制兼容值，旧字段保留；
- 缺少 `pending_review` 时初始化为 `null`；
- 已知绝对 `.learn` 路径只规范为包内相对路径，目标正文不改；
- 旧 `project_value / interview_value / dependency_value` 只用 `setdefault` 兼容到 `value_signals`，旧字段与现有 signal 都保留；
- `important_errors` 完整保留，绝不替换；
- 只有已有真实 Note 时登记 `note_path`；
- 值得长期记忆的旧 Concept 可初始化粗粒度 1 天 schedule；LOW/DEFER/unseen/deferred 不进入；
- 有真实 `last_review` 时从其日期初始化，否则以迁移真实日期计算；迁移不伪装成 Review。

全局 index 从真实 Topic state 构建；若没有旧 active 信息，选择真实 `updated_at` 最新 Topic 作为“最近激活”。Concept、Overview 正文、Journal 都不复制进 index。

## Legacy STUDY-LOG / WEEKLY

迁移只识别：

```text
topics/<topic>/STUDY-LOG.md
topics/<topic>/WEEKLY-*.md
```

对每个文件：

1. 纳入 migration backup；
2. 保留原始字节，不解析或重写内容；
3. 移动到 `journals/legacy/<topic>/<original-name>.md`；
4. 目标重名时加入源内容 hash 后缀，绝不覆盖；
5. 文件在迁移期间变化、目标异常或无法原子移动时，保留原位并报告 warning / conflict。

Legacy 内容不自动合并到当前 `journals/<year>/Wxx.md`，因为无法可靠判断旧日期、证据范围与重复内容。迁移后的 legacy 路径保留来源 Topic 和原文件名。`validate` 对仍留在 Topic 根目录的 legacy 文件给 warning，不把它们当 Topic 正式结构。

## 幂等、并发与恢复

- 全部 JSON 已为合法 `0.6.5-alpha`、每条 Source 已有合法 `sync_policy`、每个 Topic 已有 Registry、index 同步且没有待移动 legacy 时，再运行返回 `changed: false`；不建新备份、不刷新时间。
- 每次写入使用读取时的 SHA-256 revision。源变化时停止，不用 mtime 猜测，也不增加持久 revision 字段。
- 未知未来 schema 必须停止，不能降级。
- 迁移失败时可从 manifest 指向的 backup 恢复 JSON/legacy 原文；知识与 evidence 正文不会被迁移逻辑改写。
- `backups/` 可能包含旧绝对路径，只用于恢复；Hub、due 和未来 UI 不扫描它作为 active state。

只有 `learning_data.py validate` 与 `source_data.py validate` 都无 error 才继续写入。缺少 Part B、citation、Knowledge Tree、Weekly、Source index 或 `overview_path: null` 可以是渐进补齐状态，不是数据损坏；Concept `unverified` 会在相关学习/Review 前触发 Lazy Grounding。
