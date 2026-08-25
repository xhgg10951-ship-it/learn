# AI 学习系统 V0.6.1-alpha

这是 **V0.6-alpha 的小型持久知识库补丁**，不是 V0.7、不是重构，也不是最终版本。它完整保留 V0.5 Learning Engine 与 V0.6 Persistent Personal Knowledge Base Infrastructure，只补两个已观察到的缺口：Survey 后缺少长期可读 Topic 总览，以及主 Note 会被过时历史污染。

V0.6.1 保留已经真实验证的核心节奏：

```text
PASS 1 — SURVEY   learn-start
PASS 2 — SELECT   Knowledge Map + Triage + User Choice
PASS 3 — MASTER   learn-explain / learn-practice
VERIFY            learn-review

长期入口          learn-hub
```

目标不是重新发明“怎么学”，而是让几年后的用户无需翻聊天，就能先读 Topic 总览，再进入仍然代表当前正确知识的 Concept Note。聊天记录可以消失；只要 `.learn/` 与同一套 Skills 存在，系统仍能恢复学过什么、做到哪里、下一步与到期复习。

## V0.6.1 相对 V0.6 的唯一增量

| 增量 | 解决的真实问题 | 持久职责 | 对既有行为的影响 |
|---|---|---|---|
| `topics/<id>/OVERVIEW.md` | 只完成 Survey 时没有可长期阅读的学习记录 | 人类可读的 Topic 当前总览；不是状态事实源 | START 完整主流程结束后只写一次；历史 Topic Lazy Backfill |
| Current Knowledge First + `_archive` | 旧 API 与当前知识长期混在主 Note | 主 Note 始终是当前 canonical knowledge；只有有价值的 legacy 才归档 | 按相关 Concept Lazy Refresh；默认 Review 永不读取 archive |

没有加入 UI、新 Skill、数据库、云同步、账号、积分、freshness score、全库自动刷新、复杂图谱或新的 `learn-recall`。V0.6 的 Hub、index、One Concept → One Living Note、spaced review、多 Topic 隔离和非编程兼容全部原样保留。

## 文件结构

```text
./
├── .agents/
│   └── skills/
│       ├── learn-hub/
│       │   └── SKILL.md
│       ├── learn-start/
│       │   └── SKILL.md
│       ├── learn-explain/
│       │   └── SKILL.md
│       ├── learn-practice/
│       │   └── SKILL.md
│       └── learn-review/
│           └── SKILL.md
├── shared/
│   ├── PRINCIPLES.md
│   ├── INDEX_SCHEMA.md
│   ├── STATE_SCHEMA.md
│   ├── OVERVIEW_SCHEMA.md
│   ├── NOTE_SCHEMA.md
│   ├── MIGRATION.md
│   └── scripts/
│       └── learning_data.py
├── README.md
├── TEST_PROTOCOL.md
└── TEST_PROTOCOL_V0.6.md
```

`.agents/skills/` 是当前 Codex 的仓库级 Skill 位置。每个 Skill 保持独立、可判别的 frontmatter；共享协议只存一份，通过相对链接读取。结构遵循[官方 OpenAI Skills 文档](https://learn.chatgpt.com/docs/build-skills)。

`learning_data.py` 只处理需要确定性的发现、迁移、Topic 索引同步、due 选择和结构验证；Overview / Note 正文、来源判断与教学判断仍由对应 Skill 完成。它只依赖 Python 标准库。

## 五个职责

| Skill | 什么时候用 | 产出 |
|---|---|---|
| `learn-hub` | 继续上次学习、查看/切换 Topic、查看今天到期 | Topic 摘要、due 数量、准确恢复路由；目标 Topic 缺总览时证据化 Lazy Backfill；不教学 |
| `learn-start` | 第一次接触 Topic、要快速看全貌或跑最小核心链 | 概念预加载、Prototype/真实样例、地图、价值分流、选择项 + 阶段末单次 Overview |
| `learn-explain` | 已明确选择一个 Concept 深入 | 有 Scope 的解释 + 同一 Concept canonical current living Note |
| `learn-practice` | 明确想写、改、重组、调试或加小功能 | 安全练习副本、真实运行证据、压缩后的 Note 更新 |
| `learn-review` | 手动/Topic/面试/到期复习 | 无提示题组、原答 evidence、统一评估、间隔更新 |

职责边界仍是 V0.5 的核心不变量：START 不逐概念授课，Explain 完成 Scope 即停，Practice 只在用户 opt-in 后开始，Review 收到整批答案前不提示和教学。

## `.learn` 数据包

```text
.learn/
├── index.json
├── backups/
└── topics/
    ├── langgraph/
    │   ├── state.json
    │   ├── OVERVIEW.md
    │   ├── notes/
    │   │   ├── state.md
    │   │   ├── routing.md
    │   │   └── _archive/
    │   ├── prototype/
    │   ├── practice/
    │   └── reviews/
    ├── java/
    └── english/
```

数据职责严格分开：

| 数据 | 权威内容 |
|---|---|
| `.learn/index.json` | Topic 列表、category、status、active Topic、相对路径 |
| `topics/<id>/state.json` | Topic 进度、Concept 状态、优先级、调度、next action、轻量 evidence index |
| `topics/<id>/OVERVIEW.md` | Topic 当前一句话模型、核心链、Prototype、紧凑地图、高价值方向、Note 链接与来源 |
| `notes/<concept-id>.md` | 当前应该学习和复习的 Concept canonical knowledge |
| `notes/_archive/<concept-id>/` | 仅在仍有维护、项目、工程/面试或用户指定价值时保留的 legacy 参考 |
| `practice/`、`reviews/` | 可复现练习与完整 Review 原始证据 |

index 不复制 Concept，Overview / Note 不维护掌握状态，state 不塞长篇知识正文，archive 不参与默认 Review。

## 使用

从本目录或其子目录启动 Codex，使 `.agents/skills` 可被发现。首次或陌生 Topic：

```text
$learn-start 第一次接触 LangGraph。请快速跑通包含 State、Node、Edge、Routing 的最小 Graph。
```

长期入口：

```text
$learn-hub 继续我上次的学习。
$learn-hub 我现在有哪些学习主题？
$learn-hub 今天有什么需要复习？
```

按需深入、实践与复习：

```text
$learn-explain 深入讲 State Reducer，深度 interview。
$learn-practice 用 modify 练习刚才的 State 更新语义。
$learn-review due
```

创建非编程 Topic 时，数据模型不会强制 `project/interview`：

```text
$learn-start 新建 English Topic，目标是提高日常与职业表达。
```

V0.6.1 继续只保证 Topic/category/value signals/Overview/Notes/Review 基础设施兼容非编程领域，不宣称已经设计出完整英语教学法。

## Discovery 与可搬迁限制

查找顺序为：用户明确路径 → 当前目录 `.learn/` → 最多 8 层父目录。没有全盘扫描，也没有 home-level registry。

因此以下场景可以自动恢复：

```text
复制 .learn/ 到新工作目录
安装或带上同一套 Skills
从新目录启动 Codex
$learn-hub 继续上次学习
```

若 `.learn/` 留在另一个完全无关的目录，需要在请求中给出路径。这是 V0.6.1 对平台能力的明确边界，不用隐式绝对路径换取“看起来自动”。

## 0.5 / 0.6 → 0.6.1 迁移

Hub 与四个教学 Skill 都会先检查 schema。也可以显式运行：

```text
python shared/scripts/learning_data.py migrate --learn-root <path-to-.learn>
python shared/scripts/learning_data.py validate --learn-root <path-to-.learn>
```

迁移先解析全部 JSON，再备份到 `.learn/backups/`，然后结构化升级 state 与 index。`0.6-alpha` 只增加可空 `overview_path`；迁移不会据此批量生成 Overview，也不会扫描或改写 Notes。旧价值字段、`important_errors` 与未知字段原样保留，Prototype/Practice/Review 正文不改。第二次运行不会重复迁移或刷新时间戳。

完整规则见 [shared/MIGRATION.md](shared/MIGRATION.md)。

## Spaced Review

调度只使用简单阶梯：

```text
1 → 3 → 7 → 14 → 30 → 60 天
```

`strong` 前进一阶，`partial` 保持短间隔或退一阶，`incorrect/unknown` 回到 1 天。默认 due 批次 5 个、最多 7 个，排序为 weak → HIGH → 逾期最久。不会生成记忆强度百分比，也不会一次考试全部积压。

Review 默认只读取 `state.note_path` 指向的当前主 Note，不扫描 `_archive/`。若题目依据被官方证据证实过时，先刷新相关 Concept；受影响题不按旧知识判错，也不改变原调度，刷新后再复习。调度阶梯本身没有变化。

## 性能护栏

- START 仍然一次性 Conceptual Preload → 完整 Prototype → Map/Triage，不沿途停课。
- Explain 仍然只讲一个已选 Concept，Scope 完成即停止。
- Practice 与 Review 仍然是 opt-in，Review 仍然先原答后评分。
- START 不为地图批量建 Note。
- START 的 Overview 只在完整主流程结束后一次性持久化，不在 Preload / Prototype / Map 之间写文档。
- Explain/Practice/Review 先完成用户内容，再在阶段收尾按实质变化至多一次写 Overview、一次写 Note/Evidence、一次写 Topic state、一次同步 index。
- Hub 只读必要 state，不预读所有 Notes。
- 知识刷新按相关 Concept Lazy Refresh；不因框架发布新版本自动改写整个 Topic。

## Alpha 测试

- [TEST_PROTOCOL.md](TEST_PROTOCOL.md) 保留 V0.5 的 Survey/Explain/Practice/Review 基线回归测试。
- [TEST_PROTOCOL_V0.6.md](TEST_PROTOCOL_V0.6.md) 保留 P1–P7，并新增 P8–P13：Topic Overview Persistence、Living Update、Obsolete Replacement、Valuable Legacy Archive、No False Obsolescence 与 Survey Speed Regression。

通过只表示可以进入下一轮真实长期使用实验。当前版本明确标记为 **V0.6.1-alpha**，不得自动规划 V0.7，也不得宣称已经是最终个人知识库。
