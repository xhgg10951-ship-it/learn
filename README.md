# AI 学习系统 V0.6.4.3-alpha

这是一个 **adaptive、guided、source-grounded、persistent** 的文件系统学习系统。它先判断当前 Scope 最小需要哪种教学载体，再从真实问题进入，每次只建立一个主要认知变化，把摘要、大表和面试层后置。下一条推荐路线与证据状态保存在可搬迁的 `.learn/` 中。

V0.6.4.3 是 V0.6.4.2 之上的 **Lesson Narrative & Learner Surface Patch**。V0.6.4.2 已通过的 Adaptive Teaching Artifact 选择完整保留：Micro Example、Incremental Example、Diagram / Table / Analogy、Mixed 和 Integration Complete Prototype 都仍然合法。Survey First、novice / transfer / fast、Primer、Runtime Verification、Learning Path、“继续”路由、五个 Skill、Living Notes、Spaced Review、Source Grounding、无损迁移与并发安全也不变。

本补丁处理一个真实人类教程失败：V0.6.4.2 已经选对载体，但 Lesson 仍可能从 taxonomy、定义、大表或系统模板开场，一次倾倒多个独立模型，并把“AI 已交付教程”误写成“学习者已掌握”。V0.6.4.3 因此增加 Problem Before Taxonomy、One Cognitive Change、Cognitive Load Budget、Learning Bridge、Minimum Usable Mental Model、Learner Surface 与诚实的 Tutorial Validation。

系统仍然只有五个 Skill，没有 UI、数据库、服务、第六个 Skill、artifact dashboard、向量数据库、OCR、云同步或 Git Learning Sync；当前版本不是 V0.6.5 或 V0.7。

## 最短使用方式

```text
$learn-start
我第一次学 C#，请让我尽快看到完整例子，并带我读懂。
```

START 结束后，沿推荐路线学习只需要回复：

```text
继续
```

系统会从 `.learn` 中找到当前 Topic、`LEARNING_PATH.md` 和下一 Lesson。你仍可随时说“先练习”“复习”“解释某个概念”“切换 Topic”或“只给我快速原型”来覆盖默认路线。第一次使用建议阅读 [学习者 QUICKSTART](docs/QUICKSTART.md)。

## 引导式学习链

```text
Target
  → Prerequisite Assessment
  → 少量 current Sources
  → Artifact Selection
  → 必要时的 Primer / Conceptual Preview
  → Main Question + Cognitive Scope
  → Micro / Incremental / Complete Prototype / Diagram / Mixed
  → Runnable 时做 Runtime Verification
  → Problem → Model → Artifact → Result
  → Minimum Usable Mental Model + Natural Stop
  → Summary / Quick Review / Optional Layers
  → Knowledge Map + Triage
  → Default Learning Path
  → 用户回复“继续”进入下一 Lesson
```

系统按当前 Scope 自动选择教学策略，不要求用户反复挑模式：

| 模式 | 适用信号 | 行为 |
|---|---|---|
| `novice` | 第一次接触，前置距离大 | 补最小 Primer，按选定载体提供引导和默认路线 |
| `transfer` | 有相邻领域经验 | 主动做有边界的对照，跳过已会的通识，不假设差异也已掌握 |
| `fast` | 已有证据或明确要求快 | 使用最小足够载体；runnable claim 仍核验，并给出少量决策选项 |

Mode 不是人格标签。同一 Topic 的 Survey、某个 Explain 和一次 Practice 可以使用不同模式。

完整 Prototype 的 Guided Walkthrough 仍用 `Read / Understand / Why / Ignore for now` 站点。Micro / Diagram 使用局部 Example Walkthrough；Incremental 说明每一步增加了什么、为什么增加、最后是否组合。mental check 仍只是非阻塞导航。

## 五个 Skill

| Skill | 主要职责 | 停止边界 |
|---|---|---|
| `learn-start` | 自适应前置 → 载体选择 → Main Question → 最小学习表面 → 运行核验 → Map → Path | 不默认强制 Prototype，不逐 Concept 深入，不自动进入第一课 |
| `learn-explain` | 为一个 Concept 选择最小载体，并按一个认知变化生成人类可读教程 | MUM / Learner Surface / Navigation Tax Gate 完成后停止，不自动出练习或宣告掌握 |
| `learn-practice` | modify / rebuild-skeleton / debug / small-feature | `passed` 只来自真实运行证据 |
| `learn-review` | 无提示题组、原答 evidence、统一评估与调度 | mental check 不算 Review，冲突知识不评分 |
| `learn-hub` | 发现、迁移、摘要、切换、due、Weekly 与“继续”路由 | 不批量读取 Sources/Notes，不变成教学 Dashboard |

## Narrative Living Note

每个 Concept 仍只有一个 canonical Note：

```text
真实问题 / 选择场景
→ 学前模型 → 学后模型
→ 核心机制 + 最小证明载体 + 紧邻结果
→ 何时有用 + 一个相邻概念区分
→ 自然 Stop Point
→ Summary / 后续路线 / Quick Review / 可选深层
→ Sources / Change Log
```

不再要求把 `Part A / B / C`、`Level 1`、`Tutorial Artifact` 等系统语言当作学习者的主要导航；机器需要时可用隐藏 metadata comment。没有 Personal Evidence 或高级内容就不创建空章节。教学代码块只服务当前认知变化；非 Integration Core 局部自包含，完整代码只有具备长期复用或 Integration 价值时才作为 Optional Deep Context。

Tutorial 质量分为三层：`structural_status` 只表示结构合同是否通过，`self_sufficiency_status: candidate` 只表示独立重学候选，`human_validation.status` 默认为 `not_tested`。AI 写完 Note 不等于真人重学已通过。旧 Note 只在真实 Start / Explain / refresh 时 Lazy Upgrade。

## Source 与 Runtime Grounding

Sources 与 Notes 继续分离：Sources 是证据，Notes 是基于证据形成的可教学综合。

- `evidence` Source 支撑 API、版本、行为和事实；
- `teaching` Source 帮助选择例子、顺序和类比；
- 一个 Source 可以同时承担两种用途；
- Teaching Source 不能覆盖更权威 Evidence，也不能降低事实标准；
- START/Explain 只取当前 Scope 所需的少量 Source，不把教学变成研究报告。

`register --checked` 未显式给 status 时保存为 `current`；未 checked 的新 Source 默认为 `unknown`；显式 `changed` 等状态始终优先。重复注册复用稳定 Source ID。

Runnable claim 还必须有独立的 Runtime Verification：真实检查当前安装版本、关键 import/API symbol，或 compile/run 最小文件。可运行不等于必须完整或持久化；ephemeral example 可以在临时目录执行，把必要结果保存进 Note 后清理源码。无法执行时必须写 `unavailable` 或 `blocked`。

## `.learn` 数据模型

```text
.learn/
├── index.json
├── backups/
├── journals/<ISO-year>/W<week>.md
└── topics/<topic-id>/
    ├── state.json
    ├── OVERVIEW.md
    ├── LEARNING_PATH.md
    ├── sources/
    │   ├── registry.json
    │   ├── index.json
    │   └── materials/
    ├── notes/<concept-id>.md
    ├── notes/_archive/
    ├── prototype/                 # 仅在 durable / integration 有价值时
    ├── practice/
    └── reviews/
```

| 文件 | 回答的问题 |
|---|---|
| `index.json` | 有哪些 Topic，当前是哪一个？ |
| `state.json` | 学到哪里、证据怎样、下一动作是什么？ |
| `OVERVIEW.md` | Topic 当前结构和知识树是什么？ |
| `LEARNING_PATH.md` | 接下来按什么顺序学，每课看哪里？ |
| `sources/registry.json` | 证据是谁、用途是什么、当前状态如何？ |
| `notes/<concept>.md` | 现在应该怎样理解、复习和重新学习？ |
| `practice/`、`reviews/` | 用户实际做过什么、怎样回答？ |

`seen` 只表示“在 Survey / 地图中见过，尚未正式学习”。只有真实 Explain、Practice 或 Review evidence 才能逐级提升，不能把地图曝光伪装成掌握。

V0.6.4.3 额外分开 `teaching_delivery`、`understanding`、`practice` 和 `review`。用户只说“继续”并收到了教程，最多记为 `teaching_delivery: delivered`；没有自报、演示、实作或复习证据时，不得自动提高 confidence 或写 `strong`。Hub 会分开显示已交付与已验证；Review 发现教程缺口时记入 append-only `tutorial_issues`，不伪装成学习者知识失败。

## 常用数据命令

```text
python shared/scripts/learning_data.py continue --learn-root <path-to-.learn>
python shared/scripts/learning_data.py migrate --learn-root <path-to-.learn>
python shared/scripts/learning_data.py validate --learn-root <path-to-.learn>
python shared/scripts/source_data.py register --help
python shared/scripts/source_data.py index --learn-root <path-to-.learn> --topic <topic-id>
python shared/scripts/source_data.py search --learn-root <path-to-.learn> --topic <topic-id> --query <scope>
python shared/scripts/source_data.py verify --learn-root <path-to-.learn> --topic <topic-id> [--note <relative-note.md>]
python shared/scripts/source_data.py validate --learn-root <path-to-.learn>
python shared/scripts/runtime_verify.py --help
```

Discovery 顺序是：用户显式路径 → 当前目录 `.learn/` → 最多 8 层父目录。系统不扫描整块磁盘，也不假设 home-level registry。复制整个 `.learn/` 后可以在新工作目录恢复；仓库根 `.gitignore` 排除私人 `.learn/`。

## 无损迁移

```text
0.5-alpha / 0.6-alpha / 0.6.1-alpha / 0.6.2-alpha / 0.6.3-alpha / 0.6.4-alpha / 0.6.4.1-alpha / 0.6.4.2-alpha
                                                                  ↓
                                                             0.6.4.3-alpha
```

迁移先备份并做 revision 审计，再结构化升级且可重复执行。它不改写旧 Note、Overview、Prototype、Practice 或 Review，不联网，不猜 Source role、Artifact Strategy、understanding 或 human validation，不删除旧 Prototype，也不创建空 `LEARNING_PATH.md`。历史 Markdown 与 durable artifact 保持原字节。

## 测试

```text
python -B -m unittest discover -s tests -v
```

- [TEST_PROTOCOL.md](TEST_PROTOCOL.md)：早期 Survey/Explain/Practice/Review 教学基线；
- [TEST_PROTOCOL_V0.6.md](TEST_PROTOCOL_V0.6.md)：P1～P22 持久化、恢复、并发、时间与精确合并；
- [TEST_PROTOCOL_V0.6.3.md](TEST_PROTOCOL_V0.6.3.md)：P23～P35 Source Grounding、portability 与 Git 审计；
- [TEST_PROTOCOL_V0.6.4.md](TEST_PROTOCOL_V0.6.4.md)：P36～P50 自适应教学、Tutorial、路线、“继续”与 Runtime。
- [TEST_PROTOCOL_V0.6.4.1.md](TEST_PROTOCOL_V0.6.4.1.md)：P51～P61 First Screen、Progressive Code、Reading Layers、Lazy Upgrade 与 Comparable/Comparator regression。
- [TEST_PROTOCOL_V0.6.4.2.md](TEST_PROTOCOL_V0.6.4.2.md)：P62～P78 Artifact Selection、MVP Optional、No Navigation Tax、Ephemeral Runtime 与 Gold regressions。
- [TEST_PROTOCOL_V0.6.4.3.md](TEST_PROTOCOL_V0.6.4.3.md)：P79～P97 Problem-first Narrative、Cognitive Scope、Learner Surface、诚实状态、三类 Gold 与 Human Relearn Gate。

自动化只能证明 schema、迁移、路径、Source status/roles、runtime fixture、代码分离与 Skill 契约等机械事实。教学是否好懂、是否有阅读动力、能否仅从 Note 重学，以及用户是否愿意继续，必须由 P97 真人验收。P97 默认且当前保持 `NOT RUN`；机械测试通过只表示可以开始真人 alpha。

## 设计资料

- [Guided Learning Contract](shared/GUIDED_LEARNING.md)
- [Progressive Concept Note Contract](shared/NOTE_SCHEMA.md)
- [Learning Path Schema](shared/LEARNING_PATH_SCHEMA.md)
- [Source Grounding Contract](shared/SOURCE_GROUNDING.md)
- [Project Evolution](docs/PROJECT_EVOLUTION.md)
- [Source/Note Separation ADR](docs/adr/0001-source-note-separation.md)
- [Reference Review](docs/REFERENCES.md)

开发方式是 **Human-directed, AI-assisted**：用户定义问题与验收标准，AI 协助研究、设计、实现和测试，再以真实使用反馈迭代。Git 文档只引用真实可验证对象；早期没有独立 commit 的版本不会被伪造。

## 已知限制

- URL Source 不默认缓存全文；关键词检索不是语义检索；citation verifier 不证明自然语言蕴含；
- PDF/document 可读性取决于环境，没有 OCR；
- Runtime helper 当前只提供 Python import、compile 和最小文件运行；其他语言的 ephemeral example 依赖本机工具链，外部服务、凭据与网络仍可能阻塞；
- 没有 UI、数据库、向量库、watcher、自动全库 refresh、云同步或 Git Learning Sync；
- Artifact 是否选对、示例是否真的最小、Lesson Narrative 与阅读摩擦仍需真人判断；自动测试不能证明 P78 / P97 的人类有效性。

当前版本止于 **V0.6.4.3-alpha**，不自动开发 V0.6.5。
