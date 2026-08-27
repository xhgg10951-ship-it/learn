# AI 学习系统 V0.6.4-alpha

这是一个 **guided、source-grounded、persistent** 的文件系统学习系统。它先让你尽快看到一个完整、真实的核心例子，再根据当前学习范围自动补必要前置、带你按顺序读懂例子，并把下一条推荐路线保存在可搬迁的 `.learn/` 中。

V0.6.4 是 V0.6.3 的 **Guided Learning & Tutorial Patch**。它完整保留 Survey First、五个 Skill、Living Notes、Learning Map、Spaced Review、Source Grounding、无损迁移与并发安全，修复三个教学缺口：

- 完整 Prototype 已经生成，但新手不知道从哪里开始读；
- START 给了多个选项，却没有可直接继续的默认路线；
- Note 足够复习，却不一定能在失去聊天历史后帮助用户重新学会。

系统仍然只有五个 Skill，没有 UI、数据库、服务、第六个 Skill、向量数据库、OCR、云同步或 Git Learning Sync；当前版本不是 V0.7。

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
  → 必要时的 Primer
  → 少量 current Sources
  → Conceptual Preload
  → Complete Prototype / Authentic Example
  → Runtime Verification
  → Guided Walkthrough
  → Knowledge Map + Triage
  → Default Learning Path
  → 用户回复“继续”进入下一 Lesson
```

系统按当前 Scope 自动选择教学策略，不要求用户反复挑模式：

| 模式 | 适用信号 | 行为 |
|---|---|---|
| `novice` | 第一次接触，前置距离大 | 补最小 Primer，提供 5～10 个 Guided 站点和默认路线 |
| `transfer` | 有相邻领域经验 | 主动做有边界的对照，跳过已会的通识，不假设差异也已掌握 |
| `fast` | 已有证据或明确要求快 | 保留完整 Prototype、运行核验和短 Skeleton，给出少量决策选项 |

Mode 不是人格标签。同一 Topic 的 Survey、某个 Explain 和一次 Practice 可以使用不同模式。

Guided Walkthrough 的每个核心站点说明：`Read / 看哪里`、`Understand / 理解什么`、`Why / 为什么`、`Ignore for now / 暂时忽略什么`。站点中的 mental check 只是阅读导航；系统不会停下来等答、评分、提升掌握状态或自动切入 Review。

## 五个 Skill

| Skill | 主要职责 | 停止边界 |
|---|---|---|
| `learn-start` | 自适应前置 → 完整例子 → 运行核验 → Guided Walkthrough → Map → Path | 不逐 Concept 深入，不自动进入第一课 |
| `learn-explain` | 一个选定 Concept 的有界教学与 Tutorial Grade Living Note | Tutorial Gate 完成后停止，不自动出练习 |
| `learn-practice` | modify / rebuild-skeleton / debug / small-feature | `passed` 只来自真实运行证据 |
| `learn-review` | 无提示题组、原答 evidence、统一评估与调度 | mental check 不算 Review，冲突知识不评分 |
| `learn-hub` | 发现、迁移、摘要、切换、due、Weekly 与“继续”路由 | 不批量读取 Sources/Notes，不变成教学 Dashboard |

## Tutorial Grade Living Note

每个 Concept 仍只有一个 canonical Note：

```text
Part A — Quick Review
Part B — Tutorial Artifact
Part C — Personal Evidence
```

Part B 不保存聊天流水账，也不机械复制一次次失败解释。它提炼本轮真正有效的教学路径，最低覆盖：

```text
原问题
→ 为什么会这样
→ 最小例子
→ 分步骤过程
→ 实际输入/输出
→ 如何阅读代码
→ 有用的错误或反例
→ 与前后知识的关系
```

缺少当前 Scope 的关键环节时，`tutorial_quality.status` 必须是 `incomplete`，不能为了模板完整伪造内容，也不能把 Concept 宣称为已完成 Tutorial。旧 Note 不会在迁移时自动扩写；只有下次真正学到相关 Scope 时才增量提升。

## Source 与 Runtime Grounding

Sources 与 Notes 继续分离：Sources 是证据，Notes 是基于证据形成的可教学综合。

- `evidence` Source 支撑 API、版本、行为和事实；
- `teaching` Source 帮助选择例子、顺序和类比；
- 一个 Source 可以同时承担两种用途；
- Teaching Source 不能覆盖更权威 Evidence，也不能降低事实标准；
- START/Explain 只取当前 Scope 所需的少量 Source，不把教学变成研究报告。

`register --checked` 未显式给 status 时保存为 `current`；未 checked 的新 Source 默认为 `unknown`；显式 `changed` 等状态始终优先。重复注册复用稳定 Source ID。

Runnable claim 还必须有独立的 Runtime Verification：真实检查当前安装版本、关键 import/API symbol，或 compile/run 最小文件。Source 说明“应该怎样”；运行证据说明“这台机器现在能否这样做”。无法执行时必须写 `unavailable` 或 `blocked`，不能声称 verified working。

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
    ├── prototype/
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
0.5-alpha / 0.6-alpha / 0.6.1-alpha / 0.6.2-alpha / 0.6.3-alpha
                                 ↓
                            0.6.4-alpha
```

迁移先备份并做 revision 审计，再结构化升级且可重复执行。它不改写旧 Note、Overview、Prototype、Practice 或 Review，不联网，不猜 Source role，不伪造 Primer/Walkthrough/Tutorial，也不创建空 `LEARNING_PATH.md`。新字段先保持 `null` / `unverified`，下次相关学习时 Lazy Backfill。

## 测试

```text
python -B -m unittest discover -s tests -v
```

- [TEST_PROTOCOL.md](TEST_PROTOCOL.md)：早期 Survey/Explain/Practice/Review 教学基线；
- [TEST_PROTOCOL_V0.6.md](TEST_PROTOCOL_V0.6.md)：P1～P22 持久化、恢复、并发、时间与精确合并；
- [TEST_PROTOCOL_V0.6.3.md](TEST_PROTOCOL_V0.6.3.md)：P23～P35 Source Grounding、portability 与 Git 审计；
- [TEST_PROTOCOL_V0.6.4.md](TEST_PROTOCOL_V0.6.4.md)：P36～P50 自适应教学、Tutorial、路线、“继续”与 Runtime。

自动化只能证明 schema、迁移、路径、Source status/roles、runtime fixture 与 Skill 契约等机械事实。教学是否好懂、Primer 是否合适、Tutorial 能否让真实学习者重新学会、Transfer 类比是否有帮助，以及“继续”是否自然，必须人工验收。

## 设计资料

- [Guided Learning Contract](shared/GUIDED_LEARNING.md)
- [Learning Path Schema](shared/LEARNING_PATH_SCHEMA.md)
- [Source Grounding Contract](shared/SOURCE_GROUNDING.md)
- [Project Evolution](docs/PROJECT_EVOLUTION.md)
- [Source/Note Separation ADR](docs/adr/0001-source-note-separation.md)
- [Reference Review](docs/REFERENCES.md)

开发方式是 **Human-directed, AI-assisted**：用户定义问题与验收标准，AI 协助研究、设计、实现和测试，再以真实使用反馈迭代。Git 文档只引用真实可验证对象；早期没有独立 commit 的版本不会被伪造。

## 已知限制

- URL Source 不默认缓存全文；关键词检索不是语义检索；citation verifier 不证明自然语言蕴含；
- PDF/document 可读性取决于环境，没有 OCR；
- Runtime helper 当前只提供 Python import、compile 和最小文件运行；外部服务、凭据与网络仍可能阻塞；
- 没有 UI、数据库、向量库、watcher、自动全库 refresh、云同步或 Git Learning Sync；
- 机械测试通过不等于教学质量已经通过，alpha 仍需真实学习者长期使用验证。

当前版本止于 **V0.6.4-alpha**。
