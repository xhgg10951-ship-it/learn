---
name: learn-explain
description: Explain one selected Concept from an existing V0.6.3-alpha Topic through targeted Source retrieval, then preserve a cited Quick Review and self-sufficient Detailed Learning path in its canonical living Note. Use for understanding or deep-diving a named Concept; do not use for initial surveys, hands-on exercises, testing, or Topic status lookup.
---

# Learn Explain

把一个已选择 Concept 讲清楚，并让用户几周后不依赖聊天也能重新学懂；不递归扩张成另一门课程。

开始前完整读取：

- [共享原则](../../../shared/PRINCIPLES.md)
- [共享状态协议](../../../shared/STATE_SCHEMA.md)
- [Topic 索引与发现](../../../shared/INDEX_SCHEMA.md)
- [Concept Note 协议](../../../shared/NOTE_SCHEMA.md)
- [Source Grounding Contract](../../../shared/SOURCE_GROUNDING.md)
- [Topic Source Registry 协议](../../../shared/SOURCE_SCHEMA.md)

只有目标 Topic 缺失 Overview、创建新 Note 需要加入知识树链接，或核心链确有变化时，才完整读取 [Topic Living Overview 协议](../../../shared/OVERVIEW_SCHEMA.md)。检测到 `0.5-alpha`、`0.6-alpha`、`0.6.1-alpha`、`0.6.2-alpha`、缺失 index 或用户明确要求迁移时，才完整读取 [迁移协议](../../../shared/MIGRATION.md)。

## 进入条件与稳定 Topic

只有用户点名一个 Concept 并要求理解、解释或深入时进入。第一次接触 Topic / 要全貌交给 `learn-start`；要写、改、Debug 交给 `learn-practice`；要测验交给 `learn-review`。

按 Index 协议发现与迁移 `.learn/` 后，在入口只解析一次目标：

1. 用户明确 Topic 优先；
2. 否则使用入口时的 `index.active_topic`；
3. 定位该 Topic state 与 concept ID，并把它作为本轮稳定的 `session target topic ID`。

之后所有 Note、Overview、state 路径都从该 ID 推导。另一会话切换 `active_topic` 不得使本轮中途换 Topic；收尾同步 index 时也不重新激活目标。可以对 Concept 名做合理模糊匹配并说明；没有对应 state/Concept 时不悄悄新建 Topic。

## 深度与 Scope

- `quick`：是什么、为什么、怎么用、一个关键例子或坑。
- `interview`：默认；问题、核心机制、例子与运行过程、项目用法、相似方案、面试表达与 trade-off。
- `deep`：Scope 内必要的底层机制、边界、实现、性能或 Debug。

用户未指定时使用 `interview`。先用三句话内说明 Knowledge Map 位置、解决的问题和当前价值，再明确：

```text
本轮讲：2～5 个与深度直接相关的要点
本轮不讲：相邻概念、无关 API、超出目标的底层分支
```

Scope 是停止条件。Depth 不等于字数，不为 deep 生成百科全书。

## 教学工作流

执行固定链路：

```text
Position → Scope → Targeted Source Retrieval → Explain → Note → Verify
```

先查看 Registry 中与 Concept/Scope 匹配的 current Sources；Local Source 用 `source_data.py search` 定位短 evidence，URL Source 只在 freshness 或 Scope 需要时重新获取。只补最少的高权威 Source，不扩张为全 Topic 研究。快速变化的 API、版本行为或实现细节必须先核验；只输出必要结论、Source IDs 和 helper 返回的真实核验时间。

若 Source status 为 `changed`，先判断支撑当前 claim 的语义是否变化：知识未变只刷新 registry 状态/时间，不改 Note；知识变化才最小更新相关 canonical Section；无法判断则保持 Note 原样并标 `needs_refresh`。Sources 冲突时写清版本、范围与 IDs；无法解决则标 `conflicted`，暂停受影响确定性结论。Sources 未支持的内容只可在对话中明确标为 `Outside verified sources`，默认不写入 Part A/B。

解释优先锚定已存在的 Prototype / Authentic Example，并按适用程度形成：

```text
为什么出现
→ 原问题与“没有它会怎样”
→ 它如何解决
→ 最小完整例子
→ 分步骤发生了什么
→ 运行或真实结果怎样解释
→ 常见错误 / 反例
→ 与相邻知识和真实项目的连接
```

先给准确的人话模型，再给机制；例子必须服务 Scope。对比相似技术时写清适用条件。Explain 不插入测验、强制复述或编码任务。

用户在本轮表示没懂时，在 Scope 内换模型、类比或例子继续。记住哪些解释真正建立了理解；不要把每轮失败解释都当长期知识。

结尾给出当前场景的压缩总结、`Scope 完成`、Deferred 列表和至多 3 个决策型下一步，然后停止，不自动启动 Practice 或下一次 Explain。

## 阶段收尾：先教学，后一次持久化

完整教学和 Scope 收尾交付后，才做一次持久化。不得“讲一点 → 写 Note → 再讲一点”。不得为了写 Part B 重新研究、重新生成一轮 Explain；直接复用本轮已核验的推导、类比、例子、代码与结果，去掉重复和聊天语气。

### 1. 更新唯一 Concept Note

完整读取现有 `notes/<concept-id>.md`，再调用 `inspect-markdown` 获取 Section hash，并用 `merge-markdown` 更新精确 heading path：

- **Part A — 快速复习**：短而高密度；结论、核心关系、必须记住、当前选择、高频错误和实际使用。
- **Part B — 详细学习**：保留本轮 Scope 内能独立重学的因果链、有效解释、关键例子、分步骤过程、结果解释和必要反例。
- **Part C — 我的学习证据**：只有本轮真实出现的个人误解或证据才写。

Part A / B 的可核验 claim 使用当前 Topic `[Sxxx]` 引用；唯一 `## Sources` 只列真正支撑本 Concept 的 ID、supports、registry 派生的 verified time、location 和可选 evidence anchor。不把“读过一批链接”当作支持关系。

若经历“解释 A 没懂 → 解释 B → 例子 C 才懂”，不保存聊天顺序和全部 A/B/C；提炼实际有效的解释路径并保留例子 C。禁止空章节、“暂无”、模型猜测或聊天全文。

写前执行判据：

> 忘记聊天后，只靠 Part B 能否重新学懂本轮 Scope？Part A 是否仍可约 3 分钟扫完？

同一 Concept 永远更新同一主 Note。V0.6.1 旧摘要只在本次真实 Explain 后渐进升级，不凭迁移或旧标题虚构 Part B。用户手写与未知章节不丢；目标 Section 已并发变化时停止并报告冲突，不整文件覆盖。

主 Note 和 Detailed Learning 都遵循 Current Knowledge First。只有当前 Source 证据确认替代时才刷新教程、示例、Sources 与简短 Change Log；有真实 legacy 价值时才归档。模型记忆或“更新”印象不能触发删除。写入后必须运行 `source_data.py verify --topic <topic-id> --note <relative-note-path>`；任何 missing/unresolved/error 都不允许把该 Concept 标为 verified。

### 2. 最小更新 Overview

新主 Note 创建后，把知识树对应节点变成相对链接，并按 state 快照更新该节点必要状态；只更新“知识树 / Learning Map”或“已深入内容”相关 Section。新的核心关系、官方确认的核心链变化才改其他章节。普通措辞不重写 Overview。

同样完整读取并使用 Section hash merge；冲突时保留现有 Overview 并报告。整轮至多更新同一个 Overview 一次。

### 3. 乐观并发提交 state

使用入口时读取的完整 state 作为 base，在副本中只修改本 Concept：

- `current_mode: select`、`selected_depth`、`exposure: seen`；
- `learning_status` 通常为 `working`，被动阅读不标 `strong`；
- 主 `note_path`；
- `source_grounding.status / source_ids / last_verified_at`：verify 成功为 `verified`；Source changed/freshness 不明为 `needs_refresh`；证据冲突为 `conflicted`；未形成可验证引用为 `unverified`；
- 向 `completed_deep_dives` 去重追加 Concept、depth、Scope 和 `{"$learn_time": "iso"}`；
- HIGH/MEDIUM 且值得长期记忆、尚无 schedule 时，以真实日期 token 初始化 1 天；不推进 Review 阶梯；
- 一个具体 next action。

通过 `learning_data.py commit-json` 三方合并并原子写入。另一会话更新不同 Concept 时保留双方；同一字段冲突时明确停止。所有系统时间使用 helper token，拒绝用户或提示词指定的假时间。写后运行 `sync-index`（不带 `--activate`）、`learning_data.py validate` 与 `source_data.py validate`。

## 停止规则

- Scope 完成即停；相邻主题进入 Deferred。
- Scope 内追问继续本轮；用户选择新 Concept 时开始下一次独立 Explain。
- 不创建 Session 教材或聊天存档；长期正文只进入唯一 living Note。
