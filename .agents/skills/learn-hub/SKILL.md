---
name: learn-hub
description: Discover and safely migrate a portable .learn package, lazily backfill a missing Topic Overview from existing evidence, list and switch Topics, show recent progress and due Review counts, and route resume requests to the correct learning Skill. Use for “continue last learning”, Topic status/switching, or “what is due today”. Do not teach, quiz, explain Concepts, or run exercises.
---

# Learn Hub

作为个人学习知识库的轻量入口。Hub 只定位、汇总、恢复和路由，不教学。

开始前完整读取：

- [共享原则](../../../shared/PRINCIPLES.md)
- [Topic 索引与发现](../../../shared/INDEX_SCHEMA.md)
- [共享状态协议](../../../shared/STATE_SCHEMA.md)

只有检测到 `0.5-alpha`、`0.6-alpha`、缺失 index 或用户明确要求迁移时，才完整读取 [迁移协议](../../../shared/MIGRATION.md)。只有已完成 Survey 的目标 Topic 缺失 Overview、或用户明确要打开总览时，才完整读取 [Topic Living Overview 协议](../../../shared/OVERVIEW_SCHEMA.md)。只有用户明确要打开 Note 正文时才读取 [Concept Note 协议](../../../shared/NOTE_SCHEMA.md)；普通状态摘要不要预读全部 Notes，也不扫描 archive。

## 1. 发现与版本门禁

按固定顺序寻找 `.learn/`：用户显式路径 → 当前目录 → 最多 8 层父目录。优先从本 Skill 位置解析 `../../../shared/scripts/learning_data.py` 后使用；不要假设脚本在当前工作目录。发行包根目录下的简写为：

```text
python shared/scripts/learning_data.py discover
```

没有找到时，简短说明 V0.6.1 不扫描整块磁盘、也没有 home-level registry。若用户给出新路径则重试；若用户要创建第一个 Topic，交给 `learn-start` 在当前目录初始化，不由 Hub 假装创建学习内容。

发现后检查全部 Topic state 与 index：

- 有 `0.5-alpha` / `0.6-alpha`、旧 index 或缺失 index：按迁移协议先安全迁移；报告是否改变、备份路径与验证结果。迁移不生成 Overview。
- 已是 `0.6.1-alpha`：不重复迁移、不刷新时间戳。
- index 缺少真实 `topics/*/state.json` 条目：结构化 `sync-index` 补入，保留未知字段。
- JSON 损坏或 schema 未知：停止写入，精确指出文件；不猜测修复后继续。

## 2. Hub 摘要

默认只读 index、active Topic state 和计算到期所需的 Concept schedule。输出保持紧凑：

```text
Active Topic: <name> (<category>)
Last Position: <current_mode + 一句进度>
Next Action: <skill + 可直接调用的 request>
Today Due: <总数>（默认下一批最多 5）

Topics:
<name> | <category> | <status> | <updated_at> | <next action 摘要>
```

Topic 很多时先按 `active`、最近访问、最近更新展示少量，再给总数；不要读取或复述全部知识正文。到期总数来自全部 Topic，但 Hub 不出题。

### Overview Lazy Backfill

当本轮实际恢复或激活的 Topic 已完成有效 Survey、但 `overview_path` 为空或 `OVERVIEW.md` 不存在时，Hub 在展示/路由前做一次最小基础设施补写：

1. 只读取 state 中的 Target、Survey、Concept 人话说明、Triage、Sources、真实 Prototype 路径，以及实际存在的 `note_path`；不读取所有 Note 正文。快速变化且影响当前核心链的事实只有在现有官方来源仍可直接支持、或一次最小官方核验后才写为当前结论。
2. 只把有持久证据的内容写入唯一 `topics/<topic-id>/OVERVIEW.md`；没有证据的核心链或学习内容省略或明确标为未记录，不从旧聊天或模型记忆补写。
3. 写入成功后只设置固定相对 `overview_path`、使用真实时间更新该 Topic，并同步 index 一次；不改变 Concept status、confidence、schedule 或 next action。
4. 若 Overview 已存在但 state 路径为空，只验证文件后登记路径，不重写正文。

这是一项一次性的 Lazy Backfill，不是教学。普通 Hub 列表不为所有历史 Topic 批量生成 Overview；只有本轮实际恢复/激活的目标 Topic触发。

## 3. 恢复路由

“继续上次学习”只依赖 `.learn`：读取 `index.active_topic` → Topic state → `current_mode`、`pending_review`、`next_action`。

- `survey` 或 Survey 未完成：交给 `learn-start` 从未完成阶段恢复，不重建已完成 Prototype。
- `practice`：交给 `learn-practice`，使用 state 中真实练习路径与待提交内容。
- `review` 且存在 `pending_review`：交给 `learn-review` 重新展示 evidence 中同一题组。
- `select`：展示 `next_action`；按其中 `skill` 交给 `learn-explain`、`learn-practice` 或 `learn-review`。
- next action 缺失或引用不存在的 Concept：报告数据不一致，不从聊天猜测。

Hub 输出一个可直接调用的请求，例如：

```text
$learn-practice 继续 LangGraph 的 state modify 练习；路径与验收标准以 state.json 为准。
```

推荐并路由后停止，不在 Hub 内开始解释、练习或考试。

## 4. Topic 列表、切换与状态

用户询问“有哪些主题”时按 index 展示 `name/category/status/updated_at/last_accessed_at`。用户切换到已存在 Topic 时：

1. 验证目标 entry 与 `state.json` 都存在；
2. 把原 active 改为 paused（除非 completed/archived）；
3. 把目标改为 active，更新 `active_topic` 与真实 `last_accessed_at`；
4. 只写 index，不修改两个 Topic state 的 `updated_at`；
5. 写后重新解析，再展示目标 `current_mode` 与 `next_action`。

用户要求暂停、完成或归档 Topic 时，只更新对应 index status；归档不删除数据。用户点名不存在的新 Topic 时，收集能直接推断的名称/category/目标并交给 `learn-start` 初始化；Hub 不创建空洞 Concept 或伪造学习进度。

## 5. Today Due

使用与 State 协议一致的 due 扫描，默认调用：

```text
python shared/scripts/learning_data.py due --learn-root <path-to-.learn> --limit 5
```

Hub 只展示总数、建议批次数量和最靠前的 Topic/Concept 名称；不显示答案、不改变 schedule。用户选择开始后交给：

```text
$learn-review due
```

## 禁止事项

- 不生成 Conceptual Preload、Prototype 或 Knowledge Map；
- 不解释 Concept、不出题、不评分、不准备练习；
- 不把 Concept 或到期清单复制进 index；
- 不把 Overview 变成状态摘要，不把 archive 当作当前知识或默认 Review 输入；
- 不依赖聊天历史、聊天 ID、绝对持久路径或模型记忆；
- 不为“方便”新增数据库、Dashboard、home registry 或云同步；
- 不因只读查看而修改 Topic `updated_at`。
