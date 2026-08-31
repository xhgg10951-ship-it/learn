---
name: learn-hub
description: Discover, initialize, version, sync, recover, and safely migrate a V0.6.5-alpha Personal Learning Repository, show compact evidence-honest Topic/Note/Source health, switch Topics, turn “continue” into the next persisted Core Lesson, keep Optional Deepening non-blocking, route due Reviews, lazily backfill navigation, and generate a requested Weekly Journal. Use for continuing learning, repository setup/status/history/explicit sync/recovery, Topic status/switching, weekly summaries, or what is due; do not teach, quiz, or run exercises.
---

# Learn Hub

作为个人学习知识库的轻量入口。Hub 只定位、汇总、导航、恢复和用户触发的周聚合，不教学。

开始前完整读取：

- [共享原则](../../../shared/PRINCIPLES.md)
- [Guided Learning Contract](../../../shared/GUIDED_LEARNING.md)
- [Topic 索引与发现](../../../shared/INDEX_SCHEMA.md)
- [共享状态协议](../../../shared/STATE_SCHEMA.md)
- [Source Grounding Contract](../../../shared/SOURCE_GROUNDING.md)
- [Topic Source Registry 协议](../../../shared/SOURCE_SCHEMA.md)
- [Personal Learning Repository 协议](../../../shared/PERSONAL_REPOSITORY.md)
- [Learning Path 协议](../../../shared/LEARNING_PATH_SCHEMA.md)

只有检测到 `V0.6.4.4.1-alpha` 或更早旧 schema、缺失 index、legacy Topic 日志或用户明确要求迁移时，才完整读取 [迁移协议](../../../shared/MIGRATION.md)。只有目标 Topic 缺失 Overview、用户要打开总览或树时，才读取 [Topic Living Overview 协议](../../../shared/OVERVIEW_SCHEMA.md)。只有用户要打开 Note 正文时才读取 [Concept Note 协议](../../../shared/NOTE_SCHEMA.md)。只有用户请求周总结、打开周报，或需要判断是否推荐周报时，才读取 [Weekly Journal 协议](../../../shared/JOURNAL_SCHEMA.md)。

## 发现、迁移与完整性门禁

按固定顺序发现 `.learn/`：用户显式路径 → 当前目录 → 最多 8 层父目录 → `LEARN_HOME` → 平台 machine config。优先调用从本 Skill 位置解析到的 `../../../shared/scripts/learning_data.py`：

```text
python shared/scripts/learning_data.py discover
```

没有找到时说明边界，不扫描整块磁盘、不在当前项目静默创建第二个 home。用户要开始长期学习时，先明确选择独立目录并运行 `git_learning.py init --repository-root <path>`；初始化成功后再交给 `learn-start` 创建 Topic。

发现后：

- 任一 state/index 为 `0.5-alpha`～`0.6.4.4.1-alpha`、index 缺失，或存在明确 legacy 周志：先 `migrate`，再运行 learning/source 双 validate。
- 已是 `0.6.5-alpha`：不重复迁移或刷新时间。
- index 缺真实 state 条目：调用乐观并发 `sync-index`，保留未知字段。
- JSON 损坏、未来 schema 或 merge conflict：停止写入并精确报告，不猜测修复。

## Personal Repository orchestration

Hub 是唯一面向用户的 Git 编排入口，但不变成 Git Dashboard：

- **首次 setup**：明确目录后调用 `git_learning.py init`，建立 `.learn`、repo-level README、managed `.gitignore`、machine config 与 local Git；不创建 remote。Git 不存在时 Learning Home 仍可初始化，versioning 单独显示 unavailable。
- **旧 home 导入**：只有用户明确确认才调用 `import-home --source <old-.learn> --repository-root <new-root> --confirm`。它 validate / backup / copy / migrate / validate / configure / initial snapshot，不移动或删除源目录。
- **状态**：“学习库状态 / 同步状态”调用 `status`，只展示 repository health、branch、dirty/conflict、remote/upstream 与 ahead/behind；不把这些写进 Topic state。
- **历史**：“最近学了什么 / 某文件历史 / 某 commit diff”分别使用 `history [--path]` 与 `diff --commit`。Git history 是文件变化审计，不替代 Journal。
- **关闭自动 commit**：用户明确要求时调用 `auto-commit --enabled false`；学习照常完成。
- **显式 push**：只有用户明确请求才调用 `push`。没有 remote 时报告“当前只有 local history”；不能创建 remote、管理 credentials 或声称 visibility 是 private。
- **显式 pull**：只有用户明确请求才调用 `pull`。dirty/staged/unresolved/divergence 时阻止；正常也只 fast-forward，不 hard reset、rebase 或静默 side selection。已有 conflict 只有用户要求处理时才调用 `resolve-conflicts`：JSON 不同字段与 Markdown 不同 Section 可用既有 structured merge 自动合并；同字段 / 同 Section / delete-modify 保持 blocked，请用户选择。
- **Recovery**：先展示 history/diff。覆盖操作必须收到明确确认；file restore 调用 `restore-file --commit <sha> --path <learn-relative-path> --confirm`，由 helper backup current → restore → validate → snapshot，validation 失败自动从 backup 回滚。Topic restore同样需要确认与 backup；整库 hard reset 不在 V0.6.5-alpha 范围。

Personal Repository 初始化后的日常学习不询问 add/commit。各 teaching Skill 在自己完整成功边界调用一次 snapshot；Hub 只报告“学习状态已保存，并创建本地学习快照”或 snapshot pending/blocked，不展示 SHA 除非用户要求。没有任何正常路径自动 push。

## Hub 摘要与学习导航

默认只读 index、实际目标 Topic state、对应 Source Registry metadata 和计算 due 所需的 schedule；不要预读所有 Notes 或 Source 正文。输出紧凑：

```text
Active Topic: <最近激活的 Topic>
Last Position: <current_mode + 一句进度>
Next Action: <skill + 可直接调用的 request>
Today Due: <总数>（默认下一批最多 5）
Sources: <当前 Topic registry 数量>；Needs Refresh: <unverified/needs_refresh/conflicted Concept 数量>
Evidence: 已教学 <delivery count>；已验证掌握 <demonstrated/practice/review count>；旧状态未分层 <legacy count>
Teaching / Note: <teaching delivered count>；<note available count>；Human relearn validated <count / not tested>

学习导航：
继续学习
→ <目标 Topic LEARNING_PATH.md> + next action

复习到期知识
→ $learn-review due

忘记某个概念 / 重新学习
→ 打开对应 Concept Note：从第一个 learner-facing 问题开始，读到“到这里先停”即可继续

已经学会后快速复习
→ 打开对应 Concept Note 的“复习时看这里”

查看近期学习总结
→ journals/<current ISO year>/W<week>.md（存在时）
```

Source health 只是轻量计数与路由：按 registry status 和 state `source_grounding` 汇总，不尝试语义判断，不变成 Dashboard。离线时仍展示持久数据，并明确 `freshness not verified`；只有用户进入相关 Start/Explain/Practice/Review 时才做 targeted retrieval。

学习状态同样只做轻量 evidence 计数：`teaching_delivery: delivered` 计为“已教学”；只有 demonstrated understanding、verified Practice 或 validated Review 才计为“已验证掌握”。`learning_status: working` 但缺 `learning_evidence` 的迁移旧数据单列“旧状态未分层”，不得归入 mastered。用户连续说“继续”不会改变这条展示规则。

Topic 列表按 active、最近访问、最近更新展示 `name/category/status/updated_at/last_accessed_at`；Topic 很多时只展示少量与总数。Hub 不复述知识正文。

## Overview / Learning Path Lazy Backfill

本轮实际恢复或激活的 Topic 已完成 Survey、但 `overview_path` 为空或文件不存在时，做一次证据化最小 Backfill：

1. 锁定该 Topic ID，只读取 state 的 Target、Survey、Concept 名称、area、人话说明、Triage、真实 Prototype/Note 路径，以及 Source Registry metadata；不预读全部 Source 正文。
2. 创建唯一 Overview，并生成由浅入深的文本 Learning Map；Note 存在才链接，未深入节点不建 Note。
3. 快速变化的核心事实只有当前 Topic Source IDs 仍支撑或最小核验后才写；Overview 的 Sources 只引用 Registry IDs。
4. 用 `merge-markdown` 保护未知/用户 Section；写入后以 `commit-json` 只设置 `overview_path` 和真实时间，再 `sync-index`。

这是一次基础设施维护，不改 Concept status、confidence、schedule 或 next action。已有 Overview 但没有 Learning Map 时，不在普通列表中批量补树；等该 Topic 实质学习或用户明确请求。

本轮实际恢复的 Topic 已完成 Survey 但 `learning_path_path` 为空或文件不存在时，读取 [Learning Path 协议](../../../shared/LEARNING_PATH_SCHEMA.md)，只使用 state、Overview、真实 Note / Prototype 路径和 Registry metadata 建立最小默认路线。不得读取、寻找或依赖原聊天，不得从 Topic 名称或旧 `seen` 状态编造已学 Tutorial；未生成的 Note 明确写“Tutorial 尚未生成”。写入成功后才设置固定 path。普通 Topic 列表不批量 Backfill。

## 恢复与 Topic 切换

“继续”“继续上次学习”读取入口时的 `index.active_topic`，把它锁为本次 Hub 目标，再读取 `current_mode`、`pending_review`、`next_action` 与 `learning_path_path`：

```text
python shared/scripts/learning_data.py continue --learn-root <path-to-.learn>
```

用 helper 的结构化结果避免从聊天猜下一步；再按下列规则路由：

- Survey 未完成 → `learn-start` 从未完成阶段恢复；
- Practice 待提交 → `learn-practice` 使用真实 evidence 路径；
- Review 待回答 → `learn-review` 重现同一题组；
- `select` + 推荐 lesson → 核对它属于当前 Core Route，再直接路由 `learn-explain` 的完整 Lesson scope，不重新给 A/B/C/D 菜单；
- `select` + Practice gate → 直接路由 `learn-practice`；
- Core Route 已完成 → 明确告知“当前核心路线已完成”，提供推荐下一 Topic 或 Optional Deepening；除非用户主动选择，不自动进入 Optional；
- 其他明确 next action → 交给指定 Skill；只有 state 与 Path 存在真实必要分叉时才询问一个短选择。

Hub 仍然不教学；“直接路由”表示把持久化 request 交给正确 Skill。到期 Review 可以提示，但不能强行覆盖用户明确的“继续学习”。用户点名别的 Concept、先 Practice 或只准备面试时按覆盖意图路由，并在对应 Skill 收尾时最小更新 Path。

每次必需的“继续”都应推进到新的独立能力。若 Path 的下一项只是补完当前 Main Question 的必要后果，先报告路线 cohesion 缺口，并交给 Start / Explain 最小合并受影响 Lesson；Hub 不把这个拆分当作正常进度。

用户明确切换 Topic 时调用 `sync-index --activate <topic-id>`；该命令会对 index 做 revision 检查和重试，只更新“最近激活”与真实访问时间，不修改 Topic state `updated_at`。其他会话已经锁定的 session target 不受这次切换影响。

暂停、完成或归档只结构化更新 index；归档不删除。不存在的新 Topic 交给 `learn-start`，Hub 不创建空 Concept。

## Today Due

调用：

```text
python shared/scripts/learning_data.py due --learn-root <path-to-.learn> --limit 5
```

只展示总数、本批数量、剩余数和靠前的 Topic/Concept；不显示答案、不改 schedule。用户选择后路由到 `$learn-review due`。

## Weekly Journal

### 触发

用户明确说“总结本周”“生成/更新学习周报”时直接生成。否则只有当前 ISO 周存在以下任一证据量时可以推荐一次，等待用户决定：

- 至少两个 Topic 有实质 Explain / Practice / Review evidence；或
- 同一周累计至少三个实质 evidence。

单纯访问、切换 active、措辞变化不算 evidence。未经用户意图不写周报，不默认 Daily，不新增 Skill。

### 聚合与写入

先调用 `learning_data.py time` 获取真实 ISO week-year、周报路径和更新时间；提示词给出的假周或假时间不能覆盖 helper。只读取本周相关 state/evidence 与实际 Note 路径，生成或更新唯一：

```text
journals/<ISO-year>/W<ISO-week>.md
```

内容聚合多 Topic 的 Note 相对链接、关键理解、Practice、重要误解、weak area、Review、近期 due 与少量下阶段建议。不复制 Concept Note、聊天、原答、完整日志或代码。

完整读取现有周报，用 `inspect-markdown` / `merge-markdown` 精确更新 Section；“更新信息”使用 `$LEARN_ISO_NOW`，由 helper 在提交时替换。用户与未知章节不丢，同 Section 并发变化时停止。Journal 写入不修改任何 Topic state、index 或 `updated_at`。

## 禁止事项

- 不生成 Conceptual Preload、Prototype 或教学解释；
- 不出题、评分、准备练习或自动启动下一 Skill；
- 不把 Concept、树或周报路径复制进 index；
- 不让 Overview/Journal 成为第二份状态事实源；
- 不把 archive 纳入默认恢复或 due；
- 不依赖聊天 ID、绝对持久路径或模型记忆；
- 不读取或保存 conversation transcript、prompt、Share Link 或 conversation ID；chat-agnostic resume 只依赖 `.learn`；
- 不自动创建 Daily、Topic 周报、数据库、Dashboard、服务或 watcher。
- 不在普通 Hub 摘要中批量刷新 Sources、扫描全部 Notes 或自动改写 canonical knowledge。
- 不因用户只说“继续”而重新询问平级菜单；有持久默认 lesson 时直接路由。
