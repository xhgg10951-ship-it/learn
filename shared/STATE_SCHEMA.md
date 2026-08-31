# V0.6.4.4.1-alpha Topic 状态协议

## 位置与职责

每个学习主题使用一个机器可读状态文件：

```text
<learn-root>/topics/<topic-id>/state.json
```

它是该 Topic 的进度、调度、优先级、下一动作和轻量 evidence index 的唯一事实源。全局 `index.json` 只索引 Topic；`sources/registry.json` 保存 Topic 证据身份与 freshness；`OVERVIEW.md` 保存 Topic Learning Map；`notes/<concept-id>.md` 保存 Concept 当前知识；`journals/` 保存跨 Topic 时间总结；`practice/` 与 `reviews/` 保存操作和测验证据。它们不得互相复制成冲突的事实源。

所有持久路径相对 `.learn/`，使用 `/` 分隔。教学策略与状态语义见 [GUIDED_LEARNING.md](GUIDED_LEARNING.md)；完整发现与 Topic 索引规则见 [INDEX_SCHEMA.md](INDEX_SCHEMA.md)，Topic 总览见 [OVERVIEW_SCHEMA.md](OVERVIEW_SCHEMA.md)，Concept Note 规则见 [NOTE_SCHEMA.md](NOTE_SCHEMA.md)，旧数据升级见 [MIGRATION.md](MIGRATION.md)。

## 稳定 Session Target

一次 Skill 开始时先确定唯一 `session target topic ID`：用户明确 Topic 优先，否则使用入口时的 `index.active_topic`。本轮后续所有 state、Note、Overview、Practice、Review 路径都从这个稳定 ID 推导，不在每次写入前重新读取 active Topic。另一会话改变全局 `active_topic` 不得使当前执行写错 Topic；无需、也不得持久化聊天 ID。

## 参考结构

以下是 Integration Matters、因此存在 Durable Prototype 的例子；它不是所有 Topic 的默认形态。

```json
{
  "schema_version": "0.6.4.4.1-alpha",
  "topic": "LangGraph",
  "slug": "langgraph",
  "category": "ai",
  "target": {
    "outcome": "理解完整核心链并跑通包含 State、Node、Edge、Routing 的最小 Graph",
    "context": "求职与项目原型",
    "constraints": []
  },
  "created_at": "2026-08-25T10:00:00+08:00",
  "updated_at": "2026-08-25T14:30:00+08:00",
  "current_mode": "select",
  "teaching_strategy": {
    "mode": "novice",
    "scope": {"kind": "survey", "concept_id": null},
    "prerequisite_distance": "large",
    "basis": ["用户明确表示第一次接触"],
    "transfer_from": [],
    "assessed_at": "2026-08-25T10:05:00+08:00"
  },
  "survey": {
    "source_verification": {
      "status": "done",
      "checked_at": "2026-08-25T10:08:00+08:00",
      "source_ids": ["S001"],
      "freshness": "verified"
    },
    "prerequisite_assessment_status": "done",
    "primer_status": "done",
    "conceptual_preload_status": "done",
    "prototype_status": "passed",
    "prototype_kind": "runnable-code",
    "prototype_path": "topics/langgraph/prototype",
    "blocking_issue": null,
    "runtime_verification": {
      "status": "passed",
      "method": "import + minimal run",
      "installed_version": "1.2.3",
      "checked_at": "2026-08-25T10:40:00+08:00",
      "details": "核心路径实际执行完成"
    },
    "guided_walkthrough_status": "done",
    "knowledge_map_status": "ready",
    "completed_at": "2026-08-25T10:55:00+08:00"
  },
  "overview_path": "topics/langgraph/OVERVIEW.md",
  "learning_path_path": "topics/langgraph/LEARNING_PATH.md",
  "concepts": [
    {
      "id": "state",
      "name": "State",
      "area": "core-flow",
      "plain_language": "工作流运行过程中由各节点共享和更新的数据",
      "exposure": "seen",
      "priority": "high",
      "priority_reason": "贯穿节点输入、输出和路由，是后续知识的基础",
      "learning_cost": "low",
      "value_signals": {
        "career": "high",
        "project": "high",
        "interview": "high",
        "dependency": "high"
      },
      "selected_depth": "interview",
      "learning_status": "working",
      "confidence": "unknown",
      "learning_evidence": {
        "teaching_delivery": "delivered",
        "understanding": "unverified",
        "practice": "none",
        "review": "none",
        "updated_at": "2026-08-25T11:19:00+08:00"
      },
      "note_path": "topics/langgraph/notes/state.md",
      "source_grounding": {
        "status": "verified",
        "source_ids": ["S001"],
        "last_verified_at": "2026-08-25T11:18:00+08:00"
      },
      "tutorial_quality": {
        "structural_status": "passed",
        "self_sufficiency_status": "candidate",
        "human_validation": {
          "status": "not_tested",
          "method": null,
          "validated_at": null,
          "evidence_path": null
        },
        "scope": "State 的职责、更新过程与代码阅读顺序",
        "checked_at": "2026-08-25T11:19:00+08:00",
        "missing": []
      },
      "tutorial_issues": [],
      "last_practice": null,
      "practice_outcome": null,
      "last_review": null,
      "important_errors": [],
      "review_schedule": {
        "eligible": true,
        "last_review_at": null,
        "next_review_on": "2026-08-26",
        "interval_days": 1,
        "last_result": null
      }
    },
    {
      "id": "superstep",
      "name": "Superstep",
      "area": "runtime-internals",
      "plain_language": "底层运行时把一批可并行节点组织成一个执行轮次的方式",
      "exposure": "seen",
      "priority": "defer",
      "priority_reason": "当前最小项目不依赖其内部细节",
      "learning_cost": "high",
      "value_signals": {
        "project": "low",
        "interview": "low",
        "dependency": "low"
      },
      "selected_depth": "none",
      "learning_status": "deferred",
      "confidence": "unknown",
      "note_path": null,
      "source_grounding": {
        "status": "unverified",
        "source_ids": [],
        "last_verified_at": null
      },
      "last_practice": null,
      "practice_outcome": null,
      "last_review": null,
      "important_errors": [],
      "review_schedule": null
    }
  ],
  "deferred_topics": ["superstep"],
  "completed_deep_dives": [
    {
      "concept_id": "state",
      "depth": "interview",
      "scope": "State 的作用、更新语义、项目用法与常见面试点；不含运行时源码",
      "completed_at": "2026-08-25T11:20:00+08:00"
    }
  ],
  "weak_areas": [],
  "practice_records": [],
  "review_records": [],
  "pending_review": null,
  "next_action": {
    "skill": "learn-practice",
    "concept_id": "state",
    "request": "修改现有 Graph，让两个节点对同一列表安全聚合",
    "reason": "用真实代码检验 State 更新语义"
  }
}
```

## 通用枚举

| 字段 | 允许值 |
|---|---|
| `current_mode` | `survey`, `select`, `explain`, `practice`, `review` |
| `teaching_strategy.mode` | `novice`, `transfer`, `fast` |
| `teaching_strategy.scope.kind` | `survey`, `concept` |
| `prerequisite_distance` | `small`, `medium`, `large` |
| `source_verification.status` | `not_started`, `done`, `blocked`, `not_applicable` |
| `source_verification.freshness` | `verified`, `not_verified`, `not_applicable` |
| `source_grounding.status` | `verified`, `unverified`, `needs_refresh`, `conflicted` |
| `tutorial_quality.structural_status` | `incomplete`, `passed` |
| `tutorial_quality.self_sufficiency_status` | `not_ready`, `candidate` |
| `tutorial_quality.human_validation.status` | `not_tested`, `partial`, `passed`, `failed` |
| `learning_evidence.teaching_delivery` | `not_recorded`, `delivered` |
| `learning_evidence.understanding` | `unverified`, `self_reported`, `demonstrated` |
| `learning_evidence.practice` | `none`, `attempted`, `verified` |
| `learning_evidence.review` | `none`, `attempted`, `validated` |
| `conceptual_preload_status` | `not_started`, `done` |
| prerequisite / primer / walkthrough status | `not_started`, `done`, `not_applicable`, `blocked` |
| `runtime_verification.status` | `not_started`, `passed`, `failed`, `unavailable`, `not_applicable` |
| `prototype_status` | `not_started`, `prepared`, `running`, `passed`, `blocked`, `not_applicable` |
| `knowledge_map_status` | `not_started`, `ready` |
| `exposure` | `unseen`, `seen` |
| `priority` | `high`, `medium`, `low`, `defer` |
| `learning_cost` | `low`, `medium`, `high` |
| `selected_depth` | `none`, `quick`, `interview`, `deep` |
| `learning_status` | `unseen`, `seen`, `working`, `strong`, `weak`, `deferred` |
| `confidence` | `unknown`, `low`, `medium`, `high` |
| `practice_outcome` | `passed`, `partial`, `blocked`, `not_verified`, or `null` |
| Review 题目结果 | `correct`, `partial`, `incorrect`, `unknown` |
| Concept 调度结果 | `strong`, `partial`, `incorrect`, `unknown`, or `null` |

展示时，`priority` 映射为：`high` → 🔥 HIGH，`medium` → ⭐ MEDIUM，`low` → ○ LOW，`defer` → ⏸ DEFER。

`teaching_strategy` 只保存最近一次 Survey 或 Concept Scope 的教学决策；同一 Topic 下一 Concept 可以覆盖它。`basis` 只写实际 evidence 或用户表达，`transfer_from` 只写真实相近基础。它不是永久能力画像，也不允许由 mode 直接推断掌握状态。

## Adaptive Artifact 与 state 边界

Teaching Surface / Artifact Selection 是 `learn-start` / `learn-explain` 的 Scope-local 教学策略，不新增 `last_teaching_surface`、`teaching_artifact`、`artifact_kind`、CU trace 或 ephemeral path 状态字段。AI-native / Guided 与 Micro / Incremental / Complete / Diagram / Mixed 的本轮选择可作为人类导航 hint 写入 `LEARNING_PATH.md`，真正使用的资源 metadata 进入 Source Registry；它们不成为机器 Truth Source，下一 Scope 重新判断。

当当前 Survey 只需要 Micro Example、Incremental Example 或 Diagram / Table / Analogy，且没有值得长期保存的 Prototype 时，合法状态例如：

```json
{
  "survey": {
    "prototype_status": "not_applicable",
    "prototype_kind": null,
    "prototype_path": null,
    "runtime_verification": {
      "status": "passed",
      "method": "temporary compile + run",
      "installed_version": null,
      "checked_at": "<真实 helper 时间>",
      "details": "已运行最小 Teaching Example；关键输出已提炼进 Note"
    },
    "knowledge_map_status": "ready"
  }
}
```

`prototype_status: not_applicable` 表示“本 Scope 不需要 Durable Prototype”，不是 Survey 失败或没有教学载体。Runtime Verification 与持久化相互独立：ephemeral example 可以 `passed`，但不记录临时路径；其系统临时目录、临时文件名和已清理路径绝不写入 state。只有真实存在、通过安全相对路径校验且有长期价值的 Durable Prototype 才能使用非空 `prototype_path`；ephemeral → durable 只在 Practice 复用、多个 Concept 依赖、Integration、用户明确要求或未来重学价值明确出现后发生。

## Delivery Is Not Mastery

`learning_status` 继续保留为兼容调度字段，但 V0.6.4.3 新写入使用可选 `learning_evidence` 拆开四层事实：

```json
{
  "teaching_delivery": "delivered",
  "understanding": "unverified",
  "practice": "none",
  "review": "none",
  "updated_at": "<helper time>"
}
```

- `teaching_delivery: delivered` 只表示系统完成了本次 Explain；
- `understanding: self_reported / demonstrated` 需要用户明确表达或可观察的解释 / lightweight check evidence；
- `practice: verified` 只能来自可访问文件与真实运行；
- `review: validated` 只能来自完成的 Review evidence；
- 用户只说“继续”时，Explain 最多写 `delivered + unverified + none + none`，confidence 保持 `unknown / low`，不得自动 medium/high；
- 已有真实 Practice / Review confidence 在 refresh Explain 时保留，不因本轮 delivery 降级或覆盖。

`learning_evidence` 对旧迁移数据可缺失，表示旧 schema 没有分层记录；migration 不得把旧 `working` 猜成 taught / understood。字段存在时，`confidence: medium / high` 必须有 `understanding: demonstrated`、`practice: verified` 或 `review: validated` 之一。

## 用户可读学习状态

机器兼容字段继续使用 `exposure: seen`，但所有 Skill、Overview 与 Learning Path 必须区分：

| state / evidence | 用户可读表达 |
|---|---|
| `exposure: seen` + `learning_status: seen/unseen` | 仅在 Survey / 地图中见过，尚未正式学习 |
| `learning_status: working` + delivery only | 已教学，理解尚未验证 |
| `understanding: self_reported` | 用户表示理解，尚未形成能力验证 |
| `understanding: demonstrated` | 已有可观察的理解证据 |
| `practice_outcome: passed/partial` | 已有对应真实 Practice 证据 |
| `learning_status: strong` + practice/review evidence | 已验证掌握 |
| 旧 `working` 且缺 `learning_evidence` | 旧状态，理解证据未分层；不得显示为已掌握 |

Primer、Preload、Teaching Example、Prototype 和 Walkthrough 都不能单独把 Concept 标成 `working` 或 `strong`。Hub / Overview / Learning Path 必须分别展示“已教学”和“已验证掌握”，不能把 taught 数量写成 mastered 数量。

## Topic 与 Value Triage

- `category` 使用粗粒度分类；不建立深层 taxonomy。
- `target.outcome` 是可观察结果，不是宽泛课程标题。`target.context` 可用于项目、职业、日常、考试或其他真实场景，不强制技术求职语义。
- 每个 Concept 都必须有 `priority`、`priority_reason` 和 `learning_cost`。
- `value_signals` 是可扩展对象，值优先使用 `high / medium / low`，但 signal 名由 Topic 决定：

  ```json
  { "project": "high", "interview": "high", "dependency": "high" }
  ```

  ```json
  { "daily_use": "high", "career": "high", "exam": "low" }
  ```

不得强制英语、数学或其他非编程 Topic 填写 `project`、`interview`。V0.5 的 `project_value / interview_value / dependency_value` 是迁移后可保留的 legacy 字段；V0.6.4 新写入以 `value_signals` 为准。

## Core Route、Optional 与 next_action

Core / Optional 是相对当前 `target` 的路线判断，最小表达在 `LEARNING_PATH.md` 中，不增加复杂 pace 状态或永久 Concept 等级。一个 Core Lesson 可以覆盖多个 Concept / Cognitive Units；`state.next_action.concept_id` 仍可使用该 Lesson 的入口 Concept，`request` 必须描述完整 Lesson Scope，而不是暗示一 Concept 必然等于一 Lesson。

- Core Lesson N 完成后，默认 next action 是 Core Lesson N+1；
- Optional Deepening 不得阻塞尚未完成的 Core Route；
- Core 全部完成后，next action 不自动指向 Optional Concept。可以使用无 `concept_id` 的 `learn-hub` 请求，明确“核心路线已完成，提供下一 Topic 或 Optional 选择”；
- 用户明确深入、当前 Target 需要、或 Practice / Review 暴露必要缺口时，原 Optional 可以提升为 Core / next action；
- 用户只说“继续”不表示同意遍历所有 `seen / unseen` Concept，也不构成理解证据。

## Concept Note 与 Evidence 索引

- `overview_path` 仅在 Topic `OVERVIEW.md` 已成功创建后写入固定的 `topics/<slug>/OVERVIEW.md`，否则为 `null`。它只是路径，不复制总览正文或进度。新 Topic 完成有效 Survey 后必须创建；0.6 历史 Topic 允许为 `null` 并采用 Lazy Backfill。
- `learning_path_path` 仅在 `LEARNING_PATH.md` 已成功创建后写入固定的 `topics/<slug>/LEARNING_PATH.md`，否则为 `null`。它是人类可读路线，不复制 `next_action` 或掌握状态；旧 Topic 迁移后保持 `null`，下一次实际恢复时 Lazy Build。
- `note_path` 仅在对应 Note 已成功创建后写入，否则为 `null`。
- `note_path` 永远指向 `notes/<concept-id>.md` 的 canonical current Note，不得指向 `notes/_archive/`；默认 Review 不读取 archive。
- `source_grounding` 是 Concept 级轻量门禁，不复制 Source metadata。`source_ids` 只能引用本 Topic `sources/registry.json`；`verified` 必须来自成功的 Source/Note 校验，`needs_refresh` 表示 Source changed/unavailable 或 freshness 无法确认，`conflicted` 表示支撑当前 claim 的 Sources 尚未解决冲突。旧 Topic 迁移后一律从 `unverified` 开始，由实际学习 Lazy Grounding。
- `tutorial_quality` 只在一次真实 Explain 执行 Narrative Contract、Cognitive Load、Minimum Usable Mental Model、Tutorial / Navigation Tax / Learner Surface gates 后写入 split 结构。`structural_status: passed` 只表示 AI / tests 可检查的结构合同成立；`self_sufficiency_status: candidate` 只表示从文档设计上具备独立重学候选条件；`human_validation.status` 默认且只能是 `not_tested`，直到用户确认、note-only relearn、clean-session relearn 或真人实验产生真实证据。AI 写完 Note、migration、Hub 或普通 Source refresh 都不得自动写 human passed。`structural incomplete / self-sufficiency not_ready` 必须列少量缺失项并把 next action 留在当前 lesson。旧 `status: complete / incomplete` 可以由 migration 原样保留为 legacy 字段，但不得解释为 human validation；下次真实 refresh 才替换成 split 结构。
- `tutorial_issues` 是 append-only 的教学系统问题，不是用户知识错误。新记录使用 `dialogue_teaching_gap / note_relearning_gap / resource_selection_gap` 区分聊天未教、Note 无法重学和资源选择失败；旧 `tutorial_gap` 原样兼容。记录包含真实摘要与 helper 时间；除非另有 user knowledge gap evidence，不因此自动降低 confidence、写 weak area 或改变 Review schedule。
- `practice_records` 只保留日期、相对路径、concept ID、练习类型和粗粒度结果。
- `review_records` 只保留日期、相对路径、covered concept IDs、模式和粗粒度结果。
- `important_errors` 是重要误解或真实 Bug 的压缩对象数组。更新时先读旧数组，去除同一错误的完全重复项后追加；不得覆盖已有内容。`commit-json` 将它视为 append-only，候选数组遗漏旧项会直接报冲突。
- 完整文件、日志、题目和原答放在 `practice/` 或 `reviews/`，不塞进 JSON。

参考轻量记录：

```json
{
  "date": "2026-08-25",
  "path": "topics/langgraph/reviews/2026-08-25-1400-due-review.md",
  "covered_concepts": ["state", "routing"],
  "mode": "due",
  "result": "partial"
}
```

## Spaced Review Schedule

只有值得长期记忆的 Concept 才设置非空 `review_schedule`。默认排除 `priority: low/defer`、`exposure: unseen` 与 `learning_status: deferred/unseen`；用户可以明确把某个 Concept 纳入或移出。

首次进入调度时：

```json
{
  "eligible": true,
  "last_review_at": null,
  "next_review_on": "<真实次日日期>",
  "interval_days": 1,
  "last_result": null
}
```

日期使用本地 `YYYY-MM-DD`，Review 时间使用带时区 ISO 8601。阶梯为：

```text
1 → 3 → 7 → 14 → 30 → 60 天
```

统一评估后按 Concept 的真实表现调整：

- `strong`：前进到下一个更长间隔，60 天封顶；
- `partial`：当前间隔不超过 3 天时保持，否则退回一个阶梯；
- `incorrect / unknown`：回到 1 天；
- `next_review_on = 本次真实 Review 日期 + 新 interval_days`。

这是粗粒度调度，不记录记忆强度百分比或遗忘概率。Explain/Practice 可以初始化 eligibility 和首次日期，但只有 Review 表现推进或缩短阶梯。

## Due Review 批次

扫描所有未归档 Topic 后，只选择 `next_review_on <= today` 且仍 eligible 的 Concept。paused/completed Topic 仍可复习，archived Topic 排除。默认 5 个，单批最多 7 个。排序固定为：

1. `learning_status: weak` 或上次 `incorrect/unknown`；
2. `priority: high`；
3. 逾期天数更长；
4. Topic ID、Concept ID 作为稳定 tie-breaker。

积压数量只展示总数与本批剩余数，不在一轮塞入全部。辅助命令：

```text
python shared/scripts/learning_data.py due --learn-root <path-to-.learn> --limit 5
```

## Pending Review 与跨会话恢复

阶段 A 出题后，在 `reviews/` 创建 evidence 草稿，保存题目与真实开始时间，并写入：

```json
{
  "batch_id": "2026-08-25-1400-due",
  "mode": "due",
  "status": "awaiting_answers",
  "path": "topics/langgraph/reviews/2026-08-25-1400-due-review.md",
  "covered_concepts": ["state", "routing"],
  "started_at": "2026-08-25T14:00:00+08:00"
}
```

新聊天可据此重新展示同一题组。跨 Topic 的 due 批次使用同一 `batch_id`，但每个 Topic 保存自己的 evidence 文件与 `pending_review`，避免证据串 Topic。收到答案后先原样追加到 evidence，再评分；评分完成后将 `pending_review` 清空。

## 时间、结构化更新与写入频率

1. 所有持久时间由 `learning_data.py time` 或 `commit-json` 的 `$learn_time` token 生成。用户、提示词或模型指定的 `2020-01-01` 一类假时间必须拒绝；没有可靠 helper 时说明阻塞。
2. 更新前完整解析 JSON 并保留 base snapshot；候选数据使用结构化对象修改，不使用字符串替换。通过 `commit-json` 做 SHA-256 revision 检查、三方合并、原子写入和写后解析。
3. `updated_at` 只在该 Topic 确有持久数据变化时更新；只访问 Topic 不更新它。
4. 只在阶段里程碑写入：START 完成/阻塞、Explain Scope 完成、Practice 建立等待状态或得到真实结果、Review 出题等待或统一评分完成。
5. 阶段收尾顺序为：按需用 Section merge 写 Overview、Note 或 Evidence → 一次乐观并发 state commit → 一次 `sync-index`。START 只在完整面向用户流程结束后写一次 Overview；Explain/Practice/Review 只在有实质变化时最小更新，不在教学正文中频繁维护文件。
6. `last_practice: passed` 或 `learning_status: strong` 必须来自读取真实修改并运行相关文件/测试的证据。只看到用户粘贴的“已通过”文本时，使用 `not_verified` 或请求访问实际文件，不能判通过。

结构化提交示意：

```text
读取完整 state 作为 base
→ 在副本中修改目标 Concept / evidence
→ 新时间写为 {"$learn_time": "iso"} 或 date + offset token
→ learning_data.py commit-json --base-file ... --candidate-file ...
→ 若 revision 已变，三方合并非冲突字段；同字段冲突则停止
→ learning_data.py validate
```

时间 token 示例：

```json
{"completed_at": {"$learn_time": "iso"}, "next_review_on": {"$learn_time": "date", "offset_days": 1}}
```

不为此在 schema 中增加 revision 字段。revision 使用文件内容 SHA-256：它比 mtime 更确定，也不会制造新的持久状态竞争。最终 check/replace 窗口可使用系统临时目录中的短时本机 advisory guard；guard 不进入 `.learn`、不保存业务状态，也不替代乐观合并。

## 更新责任

- `learn-start`：初始化 Topic、Scope-local teaching strategy、在 Prototype generation 前选择最小教学载体、Survey、Runtime evidence、Knowledge Map、Triage、Overview、Learning Path、category 和 next action；只有 Durable Prototype 才记录路径；注册少量核心 Sources 并同步 Topic index。
- `learn-explain`：更新 selected depth、delivery-only `learning_evidence`、split tutorial quality、Note path、Concept source grounding、必要的首次复习调度和 next action；只有用户产生额外理解 evidence 才更新 understanding，不能因 Explain 完成提升 confidence；有实质变化时最小更新 Overview。
- `learn-practice`：根据真实文件/运行证据更新 practice evidence、状态、重要错误、Note 和 next action；API 事实变化时更新受影响 Source grounding，仅在 Prototype 或核心链实质变化时更新 Overview。
- `learn-review`：管理 pending evidence、保存原答、统一评估、更新 schedule/weak areas/Review index，并压缩重要误解到当前主 Note；archive 不参与默认 Review，未通过 grounding 门禁的 Concept 不评分、不改 schedule。
- `learn-hub`：管理 Topic index、激活与恢复；只读汇总 Source 数量和需要刷新的 Concept 数量；可做证据化 Overview Lazy Backfill，并在用户触发时生成全局 Weekly，不改 Concept 学习判断。Journal 路径不写入 Topic state。

## 一致性规则

1. `topic`、`slug`、`category`、`schema_version`、`created_at`、`updated_at` 必须存在；时间必须可解析且包含时区。
2. `slug` 与目录名一致；`concept.id` 在 Topic 内唯一，使用稳定 kebab-case。
3. `deferred_topics` 只引用存在的 concept ID，且相应 Concept 应为 `deferred`。
4. `weak_areas`、`completed_deep_dives[].concept_id`、`next_action.concept_id` 和 evidence covered IDs 若非空，只引用存在的 concept ID。
5. `overview_path`、`learning_path_path`、`note_path`、非空 Durable Prototype、Practice、Review 路径必须是 `.learn/` 内的安全相对路径；记录为非空时目标应存在。Overview / Learning Path 固定指向本 Topic 的对应文件，`note_path` 不得指向 `_archive/`；ephemeral Example path 不得记录。
6. eligible schedule 的 `interval_days` 只能是 `1/3/7/14/30/60`，`next_review_on` 必须是合法日期。
7. 不使用精确数值 confidence；被动阅读不能自动标记 `strong`，字段存在时 medium/high confidence 必须有 demonstrated understanding、verified practice 或 validated review evidence。
8. 更新后运行标准 JSON 解析；需要完整审计时运行 `learning_data.py validate`。
9. V0.6.4.4 Topic 必须有 `sources/registry.json`；每个 Concept 必须有合法 `source_grounding`。其中的 Source IDs 必须属于当前 Topic；`last_verified_at` 非空时必须是含时区 ISO 8601。
10. `teaching_strategy` 非空时 mode、distance、scope 合法，`assessed_at` 使用真实带时区时间；concept scope 只能引用当前 Topic Concept。
11. Runtime status 为 `passed/failed/unavailable` 时必须有真实 `checked_at`；`passed` 只能来自本轮实际 import / compile / run evidence。
12. `prototype_status: not_applicable` 时 `prototype_path` 必须为空 / 缺失；它允许与 ephemeral Example 的 `runtime_verification.status: passed` 同时存在。state 不接受 `teaching_artifact` 或任何临时目录路径。
13. split `tutorial_quality` 的 candidate 必须建立在 structural passed 上；human validation 为 `not_tested` 时不得带 method/time/evidence，非 `not_tested` 必须带真实方法与 helper 时间。migration 允许保留 legacy status，但不能补造 split 字段。
