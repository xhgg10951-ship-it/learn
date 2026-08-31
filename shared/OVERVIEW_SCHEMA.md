# V0.6.4.4.1-alpha Topic Living Overview 协议

## 角色与位置

每个 Topic 长期维护一份人类可读导航：

```text
<learn-root>/topics/<topic-id>/OVERVIEW.md
```

它回答：

> 这个 Topic 的完整地图是什么？应该按什么顺序理解？哪些是前置？我学到哪里，下一步往哪走？

它不是聊天记录、Session 日志、Concept Note 拼接、Review 历史或 `state.json` 的 Markdown 副本。

```text
index.json                    → Topic Registry 与最近激活项
topics/<id>/state.json        → 机器状态、调度、优先级、next action
topics/<id>/OVERVIEW.md       → Topic 当前模型、由浅入深的 Learning Map 与导航
topics/<id>/notes/*.md        → Concept 当前 Quick Review / Detailed Learning / Personal Evidence
topics/<id>/sources/registry.json → Topic durable evidence registry
topics/<id>/sources/index.json    → 可删除重建的 local Source 检索缓存
journals/                     → 跨 Topic 时间总结
practice/、reviews/           → 原始或可复现证据
```

OVERVIEW 不得维护权威的 `learning_status`、`confidence`、`current_mode`、`next_action`、`next_review_on` 或 due 数量。知识树中的状态只是 `state.json` 的人类可读快照。

## 推荐结构

只创建有真实内容的章节：

```markdown
# <Topic Name>

## 一句话理解

## 为什么需要 / 解决什么问题

## 核心链路

## 当前最小教学载体 / Durable Prototype（如有）

## 知识树 / Learning Map

### 文本结构

### Mermaid

## 高价值知识

## 已深入内容

## 重要变化 / 当前版本说明

## Change Log

## Sources
```

- **核心链路**：紧凑说明主要数据流或因果链。
- **教学载体 / Durable Prototype**：写本次 Survey 建立全貌所用的 Micro / Incremental / Diagram / Mixed / Complete 载体及真实验证范围；只有 durable artifact 才写相对路径。Ephemeral Example 只总结关键行为与验证结果，不保存或链接临时路径，也不把本节变成新的机器策略事实源。
- **知识树 / Learning Map**：由浅入深的概念结构、前置关系、Note 链接和轻量状态。
- **高价值知识**：当前最值得掌握的少量 Concept 及原因，不复制全部 Triage 字段。
- **已深入内容**：实际存在的主 Note 链接；不复制 Note 正文。
- **Sources / Change Log**：只引用当前 Topic Registry 中真正支撑总览的 `[Sxxx]`，并保存必要迁移事实；不复制 Source metadata 全表。

## 知识树 / Learning Map

知识树是 V0.6.4 延续的导航能力，不是第二套课程正文，也不是复杂知识图谱。它必须让用户打开 Overview 后立即看清“基础 → 进阶 → 工程/高级”的顺序，以及某个 Concept 在哪一层。

### 文本 fallback 是必需的

普通 Markdown 环境必须可读，例如：

```markdown
### 文本结构

- ① 基础
  - ✅ [函数](notes/function.md)
  - 🟡 [作用域](notes/scope.md)
- ② 函数进阶
  - 🟡 [闭包](notes/closure.md)
  - 🔥 ○ 装饰器（未深入）
- ③ 工程能力
  - ⏸ Typing（Deferred）
```

存在主 Note 的节点使用从 `OVERVIEW.md` 出发的相对链接。没有 Note 时只显示概念名和“未深入”等真实状态，不为树完整批量创建 Note。

### Mermaid 是可选增强

环境适合且不会造成高维护成本时，可以在同一 Section 提供紧凑的 `flowchart TD` 或 `mindmap`：

```mermaid
flowchart TD
  function[函数] --> closure[闭包]
  closure --> decorator[装饰器]
```

Mermaid 不得成为唯一可读版本。若文本与 Mermaid 发生冲突，优先保留简单稳定的文本结构并删除过时 Mermaid；不要维护两份细节不同的地图。

### 状态来源与符号

状态只能从本轮锁定 Topic 的最新 `state.json` 派生：

| state 事实 | 展示符号 |
|---|---|
| `learning_status: strong` | ✅ 已稳定 |
| `exposure: seen` 且没有 Explain evidence | 🗺 仅在 Survey 中见过，尚未正式学习 |
| `learning_status: working` | 🟡 正在学习 / 基本理解 |
| `priority: high` | 🔥 当前高价值（可与学习状态并列） |
| `learning_status: weak` 或 weak area | ⚠️ 薄弱 |
| `priority: defer` / `learning_status: deferred` | ⏸ Deferred |
| `unseen` 或没有深入证据 | ○ 未深入 |

Overview 不反向覆盖 state。普通 confidence、单次 Review 结果或小状态波动不触发整棵树重写；下一次出现新 Note、新核心 Concept、结构关系变化、显著 weak/strong 里程碑或用户明确刷新时，才最小更新相关分支。

树的分组和先后属于 Topic 的人类可读知识结构，可以根据 Survey Knowledge Map、Concept 的 `area`、真实前置关系与当前 Target 整理；不得凭空扩写成完整课程。没有证据的前置关系不写。

## 创建与 Living Update

有效 Survey 至少完成必要的 Conceptual Preload、Artifact Selection、Smallest Useful Learning Artifact、Knowledge Map 与 Value Triage。有 runnable claim 时继续完成或如实记录 Runtime Verification。Durable Prototype 可以是 `passed`、有明确外部阻塞的 `blocked`，或因当前载体为 Micro / Incremental / Diagram 而合理地 `not_applicable`；`not_applicable` 不妨碍 Survey 完成。

`learn-start` 必须先一次性交付完整面向用户流程，再在阶段收尾：

1. 创建或最小更新唯一 `OVERVIEW.md`；
2. 用本轮已经形成的 Knowledge Map 生成文本知识树；节点链接仅指向实际存在的 Note；
3. 写入成功后，才在 state 设置固定 `overview_path`；
4. 最后同步 index。

不得执行“讲一点 → 写 Overview → 再讲一点 → 再写 Overview”。START 每轮最多写一次 Overview，不为地图批量创建 Notes。

以下实质变化可以触发阶段结束时一次最小更新：

- 新的高价值核心 Concept 或真实前置关系出现；
- 新 Living Note 已创建，需要把节点从纯文本变为链接；
- Concept 达到显著 weak / strong 里程碑，且刷新该分支有导航价值；
- 核心链、官方推荐入口或 Durable Prototype 经权威证据发生变化；
- 本次真实学习使 Survey 载体从 ephemeral 升级为有长期导航价值的 durable artifact。

普通 Practice、小措辞、一次 Review 或单纯访问不触发全文重写。只更新受影响 Section 或树分支，不复制 Note 正文。

## 历史 Topic 的 Lazy Backfill

0.5 / 0.6 / 0.6.1 / 0.6.2 → 0.6.3 迁移不生成或扩写 Overview。已完成 Survey但缺少 Overview 的 Topic，在下一次被 Hub/Start/Explain 实际恢复，或用户明确请求时，才基于当前持久证据创建一次最小版本。

Backfill 只能使用：

- state 中的 Target、Survey、Concept 名称、`area`、人话说明与 Triage；
- Topic Source Registry 中仍可用的 metadata 与 Source IDs；
- 真实存在的 Durable Prototype / Example 路径与验证范围，或 Note / state 中已有的 ephemeral runtime 结果摘要；不得恢复已经清理的临时路径；
- 实际存在的主 Note 路径；
- 当前仍可核验的相关来源。

不得从已经不存在的聊天补写知识，不得仅凭 Topic 名称扩写百科内容。旧 Overview 已存在但没有知识树时，也只在该 Topic 下一次发生实质学习或用户明确请求时渐进补树，不在迁移中批量生成。

## Current Knowledge First

OVERVIEW 与主 Concept Note 一样默认表示当前应该理解的知识。核心架构、推荐入口或关系经当前 Topic Sources 确认变化时，更新相应主章节和知识树分支；Source revision 变化但知识未变时不重写 Overview。旧内容只留简短 Change Log。详细 legacy 若仍有真实价值，进入相关 Concept 的 `notes/_archive/`，默认导航和 Review 不指向 archive。

判定过时、同时有效方案、归档条件与来源门禁统一遵循 [Concept Note 协议](NOTE_SCHEMA.md)。

## Section-aware Merge 与冲突

修改前必须完整读取当前 `OVERVIEW.md`，再调用共享脚本的 `inspect-markdown` / `merge-markdown`，用完整 heading path 与读取时的 Section hash 更新“知识树”“已深入内容”或其他确有变化的 Section。

- 用户手写章节、未知章节和不相关 Section 原样保留；
- 代码块中的 `#` 不当作 heading；
- 文件并发变化但目标 Section 未变时安全 rebase；
- 同一目标 Section 已变化时停止并报告冲突，不整文件覆盖；
- 知识树是一个 Section；不得因为状态小改动重建其他 Overview 内容。

无法使用脚本时执行等价的完整读取、精确 heading 合并、写前复查与原子写入。始终更新同一个 `OVERVIEW.md`，不得创建 `OVERVIEW-2.md` 或 Session 副本。
