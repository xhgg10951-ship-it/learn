# AI 学习系统 V0.6.3-alpha

这是 V0.6.2 的增量 **Source Grounding & Traceable Evolution Patch**。它保留已经验证的 Survey First、五个 Skill、可教学 Living Notes、Learning Map、Weekly Journal、Spaced Review、无损迁移与并发安全，只解决一个新的长期问题：

> 我凭什么相信这份知识，未来又怎样重新验证它？

系统仍是可搬迁的 `.learn/` 文件系统知识库。没有 UI、数据库、服务、向量数据库、OCR、云同步或第六个用户级 Skill；当前版本不是 V0.7。

## 本版增量

| 问题 | V0.6.3 的最小决策 | 可验证产物 |
|---|---|---|
| Note 只有链接，没有稳定证据身份 | 每个 Topic 一个 Source Registry，使用稳定 `S001`… | `sources/registry.json` |
| Source 与 Note 生命周期混在一起 | Sources = Evidence；Notes = mutable synthesis | `SOURCE_GROUNDING.md`、ADR |
| 本地资料变化后会重复全量处理 | SHA-256 增量索引，只重建变化 Source | `sources/index.json`、`source_data.py index` |
| Note 引用可能失效 | 校验 Topic 内 Source ID、locator、status、hash 与可选 anchor | `source_data.py verify` |
| Source 变化容易被误当成知识变化 | changed 只触发复核；语义未变不重写 Note | Skill contract、P27/P28 |
| 旧 Topic 没有 Sources | 空 Registry + Concept `unverified`，以后按 Scope Lazy Grounding | 0.5～0.6.2 → 0.6.3 migration |
| 项目演化无法从 Git 解释 | 每个真实增量独立提交，历史缺口明确标注 | `PROJECT_EVOLUTION.md`、Git log |

## 学习链与职责边界

```text
PASS 1 — SURVEY   learn-start
PASS 2 — SELECT   Knowledge Map + Triage + User Choice
PASS 3 — MASTER   learn-explain / learn-practice
VERIFY            learn-review
LONG-TERM ENTRY   learn-hub

SOURCE
  ↓ targeted retrieval / verification
EXPLAIN
  ↓
CANONICAL NOTE
  ↓ current Note + current Sources
REVIEW
```

| Skill | 主要职责 | Source 行为 |
|---|---|---|
| `learn-start` | Preload → 完整 Prototype/真实样例 → Map → Triage → Options | 在 Preload 前只注册支撑核心链的少量 current Sources，保护 Survey 速度 |
| `learn-explain` | 一个已选 Concept 的有界教学与 living Note | 按 Scope 复用/检索 Sources，写 Section/claim 级引用，写后 verify |
| `learn-practice` | modify / rebuild-skeleton / debug / small-feature | Sources 只核验 API/参数/行为；passed 仍由真实代码和真实运行决定 |
| `learn-review` | 无提示题组、原答 evidence、统一评估与调度 | Answer key 来自 grounded current Note + current Sources；冲突项不评分、不改 schedule |
| `learn-hub` | 发现、迁移、摘要、切换、恢复、due 与 Weekly | 只显示 Registry 数量和 needs-refresh 数量，不批量读取正文或刷新知识 |

职责仍严格分离：START 不逐概念授课，Explain 不布置练习，Practice 不代替 Review，Review 在收到整批答案前不教学，Hub 不吞并任何教学流程。

## `.learn` 数据模型

```text
.learn/
├── index.json
├── backups/
├── journals/<ISO-year>/W<week>.md
└── topics/<topic-id>/
    ├── state.json
    ├── OVERVIEW.md
    ├── sources/
    │   ├── registry.json       # durable evidence metadata
    │   ├── index.json          # rebuildable local search cache
    │   └── materials/          # optional portable local Sources
    ├── notes/
    │   ├── <concept-id>.md     # canonical current knowledge
    │   └── _archive/           # only valuable legacy knowledge
    ├── prototype/
    ├── practice/
    └── reviews/
```

| 数据 | 回答的问题 | 性质 |
|---|---|---|
| `index.json` | 有哪些 Topic，最近激活哪个？ | durable Topic navigation |
| `state.json` | 学到哪里、调度怎样、下一动作是什么？ | durable progress truth |
| `sources/registry.json` | 证据是谁、在哪里、何时核验、当前状态？ | durable evidence registry |
| `sources/index.json` | 哪个本地 chunk 与查询有关？ | rebuildable cache |
| `OVERVIEW.md` | Topic 的当前结构、核心链与学习顺序？ | living navigation |
| `notes/<concept>.md` | 当前应该怎样理解、复习和重新学习？ | living synthesis |
| `practice/`、`reviews/` | 用户实际做过什么、怎样回答？ | durable raw evidence |

Source 和 Note 不能互相替代。Registry 不保存掌握状态；Note 不维护 Source freshness 的第二份权威表；index 删除后可重建。

## Source Registry

每个 Source 至少记录：

```text
source_id, title, type, url | relative_path, authority,
added_at, last_checked_at, content_hash | revision, status
```

状态只用 `current / changed / unavailable / superseded / unknown`，不使用伪精确置信度。同一 Topic 内 locator 去重，重复注册保留原 ID 与 `added_at`。不同 Topic 的 `S001` 彼此隔离。

公开网页默认只保存 URL、metadata、revision/hash 和必要的短 evidence metadata，不镜像整站。Local Source 必须使用 `.learn/` 内安全相对路径；V0.6.3 原生索引 UTF-8 Markdown、text 与 code。PDF/document 可登记 metadata，但环境不可读时必须标明状态；本版不加入 OCR。

常用命令：

```text
python shared/scripts/source_data.py register --help
python shared/scripts/source_data.py index --learn-root <path-to-.learn> --topic <topic-id>
python shared/scripts/source_data.py search --learn-root <path-to-.learn> --topic <topic-id> --query <scope>
python shared/scripts/source_data.py verify --learn-root <path-to-.learn> --topic <topic-id> [--note <relative-note.md>]
python shared/scripts/source_data.py validate --learn-root <path-to-.learn>
```

索引使用 content hash：未变跳过，新增/修改只重建对应 Source，删除或不可读会标 `unavailable` 并清理 cache entry。没有 Chroma、FAISS、Pinecone 或 embedding 依赖。

## Grounded Note

Concept 主 Note 继续保持三部分：

```text
Part A — Quick Review
Part B — Detailed Learning
Part C — Personal Evidence
```

Part B 仍优先“能学懂”，引用以 Section / 关键 claim 为粒度：

```markdown
## thread_id 如何工作

...可独立学习的解释...

Sources: [S001][S002]

## Sources

- [S001] Official Persistence Guide
  - authority: official_docs
  - location: https://...
  - verified: <registry last_checked_at>
  - supports: Checkpointer 基本职责；thread_id 规则
  - evidence-anchor: `short verifiable anchor`
```

`verify` 检查 Source ID、Topic 归属、metadata/locator、local file/hash、status、Sources Section 和可选 anchor。它只能证明引用与定位完整，不能自动证明语义蕴含；支撑性判断仍由执行 Skill 完成。

## Source 变化与知识更新

```text
Source hash/revision changed
        ↓
mark Source changed
        ↓
inspect affected claim and scope
        ├── meaning unchanged → refresh Source metadata; do not rewrite Note
        ├── knowledge changed → minimally update canonical Sections
        └── unresolved/conflict → keep visible; mark needs_refresh/conflicted
```

Sources 没有支持的事实不能静默进入 Part A/B；可在对话中明确标 `Outside verified sources`。Obsolescence/Archive 只能由与当前 Scope 直接相关的 current evidence 触发。旧知识只有仍有维护、现有项目、工程/面试或用户指定价值时才归档。

## 离线与可搬迁

Discovery 顺序仍是：用户显式路径 → 当前目录 `.learn/` → 最多 8 层父目录。没有全盘扫描或 home-level registry。

复制整个 `.learn/` 后，state、Overview、Notes、Registry、local Sources、Practice 与 Review 都可从新根恢复。网络不可用时，已有 Note 与 local index 仍可读；需要重新确认在线 freshness 时必须说明 `freshness not verified`，不能用模型记忆冒充 current。互联网 URL 可以在未来重新获取。

仓库根 `.gitignore` 排除 `.learn/`，避免提交私人笔记、原答、private Sources 或凭据。

## 无损迁移

支持：

```text
0.5-alpha
0.6-alpha
0.6.1-alpha
0.6.2-alpha
    ↓
0.6.3-alpha
```

```text
python shared/scripts/learning_data.py migrate --learn-root <path-to-.learn>
python shared/scripts/learning_data.py validate --learn-root <path-to-.learn>
python shared/scripts/source_data.py validate --learn-root <path-to-.learn>
```

迁移先做 SHA-256 revision 审计与真实时间备份，再结构化升级。旧 Note/Overview/Prototype/Practice/Review 不改写；每个 Topic 只创建空 Registry，每个旧 Concept 标 `unverified`。旧 inline URL 不自动变成 Source，迁移不联网、不批量插 citation、不建 local index。下一次相关学习时才 Lazy Grounding。第二次迁移返回 `changed: false`。

## 测试

```text
python -B -m unittest discover -s tests -v
```

- [TEST_PROTOCOL.md](TEST_PROTOCOL.md)：V0.5 Survey/Explain/Practice/Review 教学基线。
- [TEST_PROTOCOL_V0.6.md](TEST_PROTOCOL_V0.6.md)：P1～P22 持久知识、恢复、并发、真实时间与 Section merge 回归。
- [TEST_PROTOCOL_V0.6.3.md](TEST_PROTOCOL_V0.6.3.md)：P23～P35 Source Grounding、portability 与 Git 审计。

自动化覆盖 Registry、ID 稳定性、Topic 隔离、增量索引、citation/anchor、Source changed 门禁、迁移、离线复制与五 Skill 契约。教学可读性、语义支持性、知识变更和 Git 历史质量保留明确人工验收，不用假自动化结论代替。

## 设计与演化证据

- [Source Grounding Contract](shared/SOURCE_GROUNDING.md)
- [Source Registry Schema](shared/SOURCE_SCHEMA.md)
- [Source/Note Separation ADR](docs/adr/0001-source-note-separation.md)
- [Reference Review](docs/REFERENCES.md)
- [Project Evolution](docs/PROJECT_EVOLUTION.md)

开发方式是 **用户定义问题与验收标准，AI 协助研究、方案生成、实现和测试，再以真实反馈继续迭代**。早期版本若缺少独立 Git 对象，演化文档会明确标为历史设计记录重建；不会伪造 commit、author 或 timestamp。

## 已知限制

- URL Source 没有默认全文缓存；离线时不能重新验证其正文 anchor。
- 关键词/chunk search 不做语义检索；本版没有 vector DB。
- Citation verifier 不判断自然语言 claim 是否被证据充分蕴含。
- PDF/document 是否可读取取决于当前环境；没有 OCR。
- 没有 watcher、自动全库刷新或批量 ground 旧 Notes。
- alpha 通过只表示可进入真实长期使用测试，不代表知识绝对正确或系统最终有效。

当前版本止于 **V0.6.3-alpha**。
