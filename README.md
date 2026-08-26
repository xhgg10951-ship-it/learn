# AI 学习系统 V0.6.2-alpha

这是 **V0.6.1-alpha 的 Knowledge Usability Patch**。不是 V0.7、不是重新设计教学流程、不是 UI。

V0.6.1 解决“知识不会丢”；V0.6.2 解决：

> 知识保存后仍能重新学懂、能找到、能串起来，并且多会话写入不静默丢数据。

## 完整保留的 V0.6.1 基线

```text
PASS 1 — SURVEY   Conceptual Preload → Minimal Complete Prototype / Authentic Example
PASS 2 — SELECT   Knowledge Map → Value Triage → AI Recommends, User Decides
PASS 3 — MASTER   Explain opt-in / Practice opt-in
VERIFY            Review 独立

长期入口          learn-hub
```

以下能力默认原样保留：Survey First、完整 Prototype、Knowledge Map、Value Triage、Explain/Practice opt-in、Review 两阶段、portable `.learn`、multi-topic isolation、Topic Overview、One Concept → One Living Note、Canonical Current Knowledge、Obsolescence / Archive、`1 → 3 → 7 → 14 → 30 → 60`、Migration、Topic Registry。

## V0.6.2 的四个最小 Delta

| 修改 | 真实问题 | 本版解决方式 |
|---|---|---|
| Concept Note 三部分 | 旧 Note 只有复习提纲，忘记后无法独立重学 | Part A Quick Review + Part B Detailed Learning + Part C Personal Evidence；保留有效教学路径，不复制聊天 |
| Overview Learning Map | Note 很多但不知道顺序、前置和入口 | 由浅入深的文本知识树、真实 Note 链接、state 状态快照；Mermaid 仅可选增强 |
| Weekly Journal | 缺少跨 Topic 的阶段总结 | 用户触发或 Hub 推荐后生成唯一 `journals/<ISO-year>/Wxx.md`；默认不建 Daily |
| Data Integrity Patch | index/state lost update、伪时间、数组覆盖、Markdown 整文件误删 | SHA-256 乐观并发、JSON 三方合并、append-only 错误保护、真实时间 helper、Section-aware Markdown merge |

没有加入新 Skill、React/Vue、Dashboard、数据库、Graph DB、embedding、云同步、账号、通知、服务、watcher 或后台进程。

## 仓库结构

```text
.
├── .agents/skills/
│   ├── learn-hub/SKILL.md
│   ├── learn-start/SKILL.md
│   ├── learn-explain/SKILL.md
│   ├── learn-practice/SKILL.md
│   └── learn-review/SKILL.md
├── shared/
│   ├── PRINCIPLES.md
│   ├── INDEX_SCHEMA.md
│   ├── STATE_SCHEMA.md
│   ├── OVERVIEW_SCHEMA.md
│   ├── NOTE_SCHEMA.md
│   ├── JOURNAL_SCHEMA.md
│   ├── MIGRATION.md
│   └── scripts/
│       └── learning_data.py
├── tests/
│   └── test_learning_data.py
├── README.md
├── TEST_PROTOCOL.md
└── TEST_PROTOCOL_V0.6.md
```

`.agents/skills/` 继续只有五个 Skill。共享 schema 存一份；确定性文件操作集中在只依赖 Python 标准库的 `learning_data.py`。

## 最终 `.learn` 结构

```text
.learn/
├── index.json
├── backups/
├── journals/
│   ├── 2026/
│   │   └── W35.md
│   └── legacy/
└── topics/
    ├── python/
    │   ├── state.json
    │   ├── OVERVIEW.md
    │   ├── notes/
    │   │   ├── closure.md
    │   │   ├── decorator.md
    │   │   └── _archive/
    │   ├── prototype/
    │   ├── practice/
    │   └── reviews/
    ├── langgraph/
    └── java/
```

Topic 根目录不创建 `STUDY-LOG.md`、`WEEKLY-*.md` 或 Daily。时间总结统一进入全局 `journals/`。

## 文件职责

| 文件/目录 | 回答的问题 | 层 |
|---|---|---|
| `index.json` | 有哪些 Topic？最近激活哪个？ | Topic Registry |
| `state.json` | 系统下一步做什么？用户当前状态如何？ | 机器状态事实源 |
| `OVERVIEW.md` | Topic 完整地图、理解顺序、前置与学到哪里？ | 导航层 |
| Concept Note Part A | 我学过，现在如何快速回忆？ | 快速复习层 |
| Concept Note Part B | 我忘了，如何仅靠文档重新学懂？ | 教学知识层 |
| Concept Note Part C | 我以前哪里误解、踩坑、实践过？ | 个人证据摘要层 |
| `journals/` | 最近一段时间跨 Topic 学了什么、整体怎样？ | 时间总结层 |
| `reviews/` / `practice/` | 当时真实表现与原始 evidence 是什么？ | 原始证据层 |
| `notes/_archive/` | 仍有真实维护价值的旧版本知识是什么？ | legacy 参考层 |

Overview、Note、Journal 都不是第二份状态事实源。默认学习与 Review 使用当前主 Note，永不扫描 archive。

## 三部分 Concept Note

每个 Concept 始终只有一个主文件：

```text
topics/<topic>/notes/<stable-concept-id>.md
```

- Part A 短、高密度，约 3 分钟恢复。
- Part B 保存“问题 → 没有它会怎样 → 机制 → 最小例子 → 分步骤过程 → 结果 → 错误/反例 → 连接”的真实有效部分。
- Part C 只保存用户真实误解、踩坑、Practice evidence 与代码位置。

如果解释 A 没帮助、解释 B + 例子 C 才建立理解，Note 提炼 B/C 的有效教学路径，不保存完整 A/B/C 对话。只有有内容的 Section 才创建；禁止“暂无”、空章节和猜测。

旧 V0.6.1 摘要迁移后保持原样。只有用户以后再次 Explain 该 Concept，才用本轮真实教学逐渐补 Part B。

## Overview Learning Map

Overview 增加普通 Markdown 可读的由浅入深知识树：

```text
① 基础
├── ✅ [函数](notes/function.md)
└── 🟡 [作用域](notes/scope.md)

② 函数进阶
├── [闭包](notes/closure.md)
└── 🔥 ○ 装饰器（未深入）
```

Note 存在才链接；未深入节点不自动建 Note。状态符号来自 `state.json` 快照，state 始终是事实源。Mermaid 可选，但文本 fallback 必须存在。普通小状态变化不重写整棵树。

## Weekly First

用户明确请求“总结本周 / 生成学习周报”时，由 `learn-hub` 聚合本周多个 Topic。Hub 发现至少两个 Topic 或三个实质 evidence 时可以推荐一次，但未经用户决定不写。

周报只链接 Concept / Practice / Review，压缩关键理解、误解、Practice、Review、weak area、due 与下阶段建议，不复制 Note 正文。路径和 ISO week 由真实时间 helper 生成。同周只更新一个文件，不新增 `learn-journal` Skill。

## 五个 Skill

| Skill | 负责 | 明确不负责 |
|---|---|---|
| `learn-hub` | 发现/迁移、Topic、due、恢复、导航、Lazy Overview、用户触发 Weekly | 教学、出题、自动日志 |
| `learn-start` | Source Check、Preload、完整 Prototype/样例、Map、Triage、一次 Overview + Learning Map | 深挖、练习、考试、批量 Note |
| `learn-explain` | 一个 Concept 的有界教学、Part A/B 提炼、真实 Part C | 初始化 Topic、练习、测验、聊天归档 |
| `learn-practice` | 安全副本、真实验证、Part C evidence | 默认空白项目、未验证 passed |
| `learn-review` | 无提示题组、原答、统一评估、原调度 | 边考边教、考尽 Part B、读取 archive |

每个 Skill 在入口锁定稳定 `session target topic ID`。用户明确 Topic 优先，否则使用入口时 active。另一会话切换 global active 不能使正在执行的 Skill 写错 Topic；不持久化聊天 ID。

## Data Integrity

选择 **SHA-256 content revision**：mtime 精度和跨平台稳定性不足；持久 revision 字段会制造新的写竞争。标准流程：

```text
读取完整文件与 revision
→ 构造局部候选
→ 写前复查
→ 未变化：原子写入
→ 已变化：重新读取并三方合并
→ 同字段/Section 冲突：停止并报告
```

最终 revision-check / atomic replace 的极短窗口使用操作系统临时目录中的本机 advisory commit guard 封闭；它不进入 `.learn/`、不承载业务状态、没有 daemon，也不是分布式锁。主要合并机制仍是 content-hash optimistic concurrency。

常用命令：

```text
python shared/scripts/learning_data.py time
python shared/scripts/learning_data.py revision --learn-root <.learn> --path <relative-path>
python shared/scripts/learning_data.py commit-json --learn-root <.learn> \
  --path topics/<topic>/state.json --base-file <base.json> --candidate-file <candidate.json>
python shared/scripts/learning_data.py inspect-markdown --learn-root <.learn> --path <note-or-overview.md>
python shared/scripts/learning_data.py merge-markdown --learn-root <.learn> \
  --path <note-or-overview.md> --updates-file <sections.json>
```

`commit-json` 对 Topic/Concept/record keyed arrays 做结构化合并，对 `important_errors` 和 deep-dive records 做去重追加保护。候选遗漏旧错误会报冲突。

所有 `created_at / updated_at / answered_at / completed_at / last_review / last_practice / migration / journal` 时间来自 helper。JSON 新时间使用 `{"$learn_time":"iso"}` 或 date + offset token；字面假时间被拒绝。Markdown 可使用 `$LEARN_ISO_NOW` token。

`merge-markdown` 按完整 heading path 和 Section body hash 修改；代码块中的 heading 不误识别，用户/未知 Section 不丢。同一 Section 并发修改无法安全合并时停止。

## 使用

```text
$learn-start 第一次接触 LangGraph；请快速跑通 State、Node、Edge、Routing 的最小 Graph。
$learn-explain 深入 State Reducer，深度 interview。
$learn-practice 用 modify 练习 State 更新语义。
$learn-review due
$learn-hub 继续我上次的学习。
$learn-hub 总结本周学习。
```

## 迁移

支持：

```text
0.5-alpha   → 0.6.2-alpha
0.6-alpha   → 0.6.2-alpha
0.6.1-alpha → 0.6.2-alpha
```

```text
python shared/scripts/learning_data.py migrate --learn-root <path-to-.learn>
python shared/scripts/learning_data.py validate --learn-root <path-to-.learn>
```

迁移先解析、revision 检查和备份，再结构化写入。Notes、Overview、Prototype、Practice、Review 不被生成式改写；未知字段、错误和用户内容保留。Legacy `STUDY-LOG.md` / `WEEKLY-*.md` 先备份，再原文移动到 `journals/legacy/<topic>/`，重名使用 hash 后缀；无法安全移动则保留并警告。

第二次迁移应 `changed: false`，不刷新时间。

## Review 与速度护栏

调度完整保留：

```text
1 → 3 → 7 → 14 → 30 → 60 天
```

Review 默认考 Part A + state + 真实 evidence，不考尽 Part B；Concept weak 时建议先读 Part B 再 Practice，不自动补课。

硬规则：

> Learning First, Persistence After.

Start 仍一次性 Preload → Prototype → Map/Triage；Explain 仍先完成完整 Scope。Note、Tree、Journal、并发合并都是阶段收尾或基础设施动作。Part B 复用本轮解释，不做第二轮研究。

## 测试

- [TEST_PROTOCOL.md](TEST_PROTOCOL.md)：V0.5 Survey/Explain/Practice/Review 行为基线。
- [TEST_PROTOCOL_V0.6.md](TEST_PROTOCOL_V0.6.md)：P1–P13 持久知识库回归，P14–P22 覆盖 Detailed Learning、解释提炼、Knowledge Tree、Weekly、并发、真实时间、Section merge 与速度。
- `python -B -m unittest discover -s tests -v`：确定性 helper 的自动回归。

当前版本明确标记为 **V0.6.2-alpha**。通过只表示可进入下一轮真实长期使用测试，不自动设计 V0.7。
