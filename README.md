# AI 学习系统 V0.6.4.4.1-alpha

这是一个 **AI Tutor + Resource Orchestrator + Persistent Personal Learning Memory**。它先选择当前 Scope 最低认知成本的 Teaching Surface，在用户可见对话中完整交付 Core Teaching，再把实际教过且有效的路径提炼进可搬迁的 `.learn/`。

V0.6.4.4.1 是 V0.6.4.4 之上的 **Lesson Cohesion & Pace Guard** 收尾补丁。Dialogue-first、No Off-Screen Core、Resource Orchestration、Narrative、Adaptive Teaching Artifact、Runtime Verification、五个 Skill、Note Relearn、Source Grounding、chat-agnostic resume、无损迁移与并发安全都保持。

本补丁只处理一个真人节奏失败：模型把 `One Cognitive Change` 误执行成 `One Step = One Lesson = 一次继续`，使同一 Main Question 的必要后果被拆成多课。现在正式要求：**One Cognitive Change controls Step size, not Lesson size；Capability Closure before Lesson Stop；Every required Continue must buy meaningful capability.**

系统也不再假设临时 Markdown 应替代所有博客、官方教程和视频。简单知识默认 AI-native；官方章节、优质文章、视频动画或可运行资源只有在教学收益明显高于导航成本时才进入 Guided Resource。AI 始终负责前置、聚焦、忽略范围、回来后的补洞与综合，不能把用户丢给链接。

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
  → Teaching Surface Selection
  → 少量 current Evidence Sources / Teaching Resource
  → Artifact Selection
  → 必要时的 Primer / Conceptual Preview
  → Main Question + Target Capability + Required Cognitive Units
  → Micro / Incremental / Complete Prototype / Diagram / Mixed
  → Runnable 时做 Runtime Verification
  → Problem → Model → Artifact → Result
  → Minimum Usable Mental Model + Capability Closure + Natural Stop
  → Conversation Sufficiency + Cognitive Parity Gates
  → Note synthesis（只持久化已教学内容）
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
| `learn-start` | 自适应前置 → 轻量 Teaching Surface / Artifact 选择 → 最小学习表面 → 运行核验 → Map → Path | 不为每个 Map Concept 搜资源，不逐 Concept 深入，不自动进入第一课 |
| `learn-explain` | 在 Dialogue 中用多个小 Step 完整教学一个能力闭环 Lesson，通过 Closure / Sufficiency / Parity 后忠实更新对应 Concept Notes | 不把每个 Step 变成等待，不把最佳解释留给 Note，不静默扩张 Core，不自动宣告掌握 |
| `learn-practice` | modify / rebuild-skeleton / debug / small-feature | `passed` 只来自真实运行证据 |
| `learn-review` | 无提示题组、原答 evidence、统一评估；区分 knowledge / dialogue / note / resource gap | 教学系统缺口不伪装成 learner weak area |
| `learn-hub` | 只靠 `.learn` 发现、迁移、恢复、摘要、切换、due、Weekly 与“继续”路由 | 不读取原聊天，不保存 transcript，不变成教学 Dashboard |

## Dialogue 与 Narrative Living Note

两个教学表面相互独立：

```text
Dialogue：understand now；即使 Note 写入失败，当前课也成立
Note：relearn later；即使原聊天消失，核心模型也能重建
```

正式约束是 `Note Core CU ⊆ Dialogue Delivered CU`，不是文字逐字相同。Dialogue 可以有更多类比、第二解释、临时 Debug 和个性化连接；Note 只保存最有效、稳定、长期值得重学的路径。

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

Evidence、Teaching Resource 与 Note 继续分离：Evidence 约束事实，Teaching Resource 帮助形成理解，Note 保存已形成的可重学综合。

- `evidence` Source 支撑 API、版本、行为和事实；
- `teaching` Source 帮助选择 AI-native / Official / Article / Video / Interactive / Mixed Teaching Surface、例子、顺序和类比；
- 一个 Source 可以同时承担两种用途；
- Teaching Source 不能覆盖更权威 Evidence，也不能降低事实标准；
- START/Explain 只取当前 Scope 所需的少量 Source；普通 Explain 默认 0～1 个主教学资源，不把教学变成研究报告或链接列表；
- Guided Resource 必须有 Before、Scope、Focus、Ignore、Carry Questions 与 After synthesis；用户拒绝时立即切回 AI-native；
- Registry 只保存 metadata / selected scope / reason，不保存整篇博客、完整视频、字幕或课程 PDF。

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
| `sources/registry.json` | Evidence / Teaching Resource 是谁、选择范围与当前状态如何？ |
| `notes/<concept>.md` | 现在应该怎样理解、复习和重新学习？ |
| `practice/`、`reviews/` | 用户实际做过什么、怎样回答？ |

`seen` 只表示“在 Survey / 地图中见过，尚未正式学习”。只有真实 Explain、Practice 或 Review evidence 才能逐级提升，不能把地图曝光伪装成掌握。

Learning Path 区分 `Core Route` 与 `Optional Deepening`。一个 Lesson 可以覆盖多个细粒度 Concept / Cognitive Steps，但每个 Concept 仍保持自己的 Living Note。`state.next_action` 默认推进下一 Core；Core 完成后先明确报告完成，再由用户选择下一 Topic 或 Optional。Optional 会随 Target 改变而提升为 Core，不是永久低等级。

`teaching_delivery`、`understanding`、`practice` 和 `review` 继续分开。只有 Conversation Sufficiency Gate 通过才记 `teaching_delivery: delivered`；它仍不等于掌握。Review 使用 `user_knowledge_gap / dialogue_teaching_gap / note_relearning_gap / resource_selection_gap` 做归因，后三类不降低 learner confidence 或改变复习调度。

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
0.5-alpha ... 0.6.4.3-alpha / 0.6.4.4-alpha
                       ↓
                 0.6.4.4.1-alpha
```

迁移先备份并做 revision 审计，再结构化升级且可重复执行。0.6.4.4 → 0.6.4.4.1 只升级 JSON schema：不合并旧 Notes，不改写旧 Learning Path，不猜旧 Lesson 应怎样重组，不改变旧 next action。新 Topic、新 Path、明确 refresh 或继续未完成路线时才使用新节奏合同。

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
- [TEST_PROTOCOL_V0.6.4.4.md](TEST_PROTOCOL_V0.6.4.4.md)：P98～P115 Dialogue Sufficiency、No Off-Screen Core、Persistence Fidelity、Teaching Surface、Guided Resource、Cross-Model 与 chat-agnostic regressions。
- [TEST_PROTOCOL_V0.6.4.4.1.md](TEST_PROTOCOL_V0.6.4.4.1.md)：P116～P124 Lesson Cohesion、Capability Closure、Core / Optional、B+ Tree Gold、Lazy Migration 与 Human Pace Gate。

当前全量机械回归为 **142/142 passed**，五个现有 Skill 均通过结构校验。自动化只能证明 schema、迁移、显式 CU fixture、Source metadata、runtime fixture、代码分离与 Skill 契约等机械事实。Human Pace Gate 当前为 `NOT RUN`，不能由 B+ Tree planning simulation 冒充真人结果。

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

- AI 无法机械证明“教会”；Dialogue / Note 的语义包含关系不能只靠字符串测试；
- 外部博客 / 视频质量、Resource ROI 和跨模型稳定性需要真人效果验证；资源可能失效；
- 系统不保证 AI 教程替代优秀专业课程，也不追求替代所有博客和视频；
- 不保存完整第三方资源、字幕或聊天 transcript；重新深入时可能需要重新选择资源；
- URL Source 不默认缓存全文；关键词检索不是语义检索；citation verifier 不证明自然语言蕴含；
- PDF/document 可读性取决于环境，没有 OCR；
- Runtime helper 当前只提供 Python import、compile 和最小文件运行；其他语言的 ephemeral example 依赖本机工具链，外部服务、凭据与网络仍可能阻塞；
- 没有 UI、数据库、向量库、watcher、自动全库 refresh、云同步或 Git Learning Sync；
- Artifact / Teaching Surface 是否选对、Dialogue 是否完整、Note 是否偷偷多教、阅读摩擦与 Resource Guided 收益仍需真人判断；本版仍不是最终学习系统。

## 版本哲学

```text
V0.5       Breadth Before Depth.
V0.6.4     Fast Does Not Mean Unguided.
V0.6.4.1   Complete Does Not Mean Readable.
V0.6.4.2   Runnable Does Not Mean Complete.
V0.6.4.3   Teach in Cognitive Order.
V0.6.4.4   Teach in the Conversation. Persist What Was Taught.
V0.6.4.4.1 Small Steps, Coherent Lessons.
```

**Every required Continue must buy meaningful capability.** 当前版本止于 **V0.6.4.4.1-alpha**。机械回归、B+ Tree Gold 与无 Blocking defect 已满足后，V0.6.4 教学架构冻结；普通体验问题只进入 Pedagogy Backlog，下一版本是 V0.6.5。
