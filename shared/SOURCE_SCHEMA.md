# V0.6.5-alpha Topic Source Registry 协议

## 角色与位置

每个 Topic 有且只有一个 durable Source Registry：

```text
<learn-root>/topics/<topic-id>/sources/registry.json
```

它回答“当前 Topic 的长期知识依据哪些证据、证据在哪里、最后何时核验、内容
revision 是否变化”。它不保存学习进度，不替代 Note，也不默认镜像公开网页全文。

同目录允许存在可重建缓存：

```text
sources/
├── registry.json  # durable
└── index.json     # rebuildable；可以删除后重建
```

本协议与 [Source Grounding Contract](SOURCE_GROUNDING.md) 一起读取。

## Registry 结构

```json
{
  "schema_version": "0.6.5-alpha",
  "topic_id": "langgraph",
  "created_at": "2026-08-26T16:00:00+08:00",
  "updated_at": "2026-08-26T16:00:00+08:00",
  "sources": [
    {
      "source_id": "S001",
      "title": "LangGraph Persistence",
      "type": "official_docs",
      "url": "https://docs.langchain.com/oss/python/langgraph/persistence",
      "authority": "official_docs",
      "added_at": "2026-08-26T16:00:00+08:00",
      "last_checked_at": "2026-08-26T16:00:00+08:00",
      "content_hash": null,
      "revision": null,
      "status": "current",
      "sync_policy": "metadata_only",
      "version": null,
      "language": "en",
      "tags": ["persistence"],
      "roles": ["evidence", "teaching"]
    }
  ]
}
```

## Source sync policy

`sync_policy` 是必填最小枚举，只允许：`tracked / metadata_only / local_only`。它控制 Git candidate selection，不改变 Source 的 evidence/teaching 角色、freshness 或 citation 语义。

- HTTP(S) URL metadata 默认 `metadata_only`；
- 用户拥有且位于 portable learning core 的 Markdown / text / code 默认 `tracked`；
- `sources/materials/`、PDF、document、视频、字幕、第三方全文与公司材料默认 `local_only`；
- 扩展名不证明 ownership；只有用户明确要求同步的自有文件才覆盖为 `tracked`；
- `tracked` 必须有 `.learn` 内安全 `relative_path`；
- 无论正文 policy 为何，canonical `sources/registry.json` 本身始终可跟踪。

local-only 正文在另一设备缺失只产生 Source unavailable warning，不得使 Topic、Note、Learning Path 或 portable core 整体失效。

`created_at / updated_at / added_at / last_checked_at` 必须由 helper 的真实系统时间
生成并包含时区。示例值只用于说明结构，Skill 不得照抄。

## 必需字段

| 字段 | 规则 |
|---|---|
| `source_id` | Topic 内稳定的 `S001`、`S002`…；不得因列表排序变化而重编号 |
| `title` | 人类可识别标题；标题变化不改变 Source ID |
| `type` | 粗粒度来源类型 |
| `url` / `relative_path` | 必须且只能有一个 |
| `authority` | 离散来源权威级别，不使用伪精确分数 |
| `added_at` | 首次注册真实时间；后续复用不得刷新 |
| `last_checked_at` | 实际核验时间或 `null`；注册不等于已读取 |
| `content_hash` / `revision` | 都可为空；有值时代表当前实际获取或本地文件版本 |
| `status` | Source 当前可用/变化状态 |

可选 `roles` 只表达用途，不建立第二套 Registry：

```text
evidence  → 约束 API、版本、参数与事实正确性
teaching  → 帮助选择 AI-native / Official / Article / Video / Interactive / Mixed Teaching Surface，以及 Micro / Incremental / Complete / Diagram / Mixed 载体、问题入口、认知顺序、example size、Stop Point 与 Deferred 边界
```

一个 Source 可以同时拥有两种 role。未带 roles 的 V0.6.3 Source 继续按原 Evidence 语义使用；迁移不猜测或批量补角色。新注册未显式给 role 时默认 `evidence`。

## 枚举

`type`：

```text
official_api
official_docs
migration_guide
release_notes
official_github
official_example
maintainer_material
technical_blog
video
web
markdown
text
code
pdf
document
other
```

`authority` 由高到低表达来源类别，不表达概率：

```text
official_api
official_docs
official_release
official_github
maintainer
authoritative
high_quality_blog
community
user_provided
unknown
```

`status`：

```text
current
changed
unavailable
superseded
unknown
```

`changed` 只表示 Source revision 发生变化；它不等于 Knowledge Changed。

CLI 注册语义必须无歧义：`register --checked` 且未显式给 `--status` 时默认 `current`；未 checked 且未显式 status 时默认 `unknown`；显式 `--status changed` 等值始终优先。重复注册保留稳定 ID、`added_at` 与已有未覆盖 metadata。

## 稳定身份与去重

同一 Source 的身份由 locator 决定，而不是 title、authority 或注册顺序：

- URL：规范化后的 `http(s)` URL；scheme/host 大小写、fragment、默认端口与 query
  参数顺序不制造新 Source。
- Local Source：规范化后的安全 `.learn` 相对路径。

重复注册只最小更新 mutable metadata，保留原 `source_id` 和 `added_at`。ID 使用
当前最大编号加一，历史上 superseded/unavailable 的 ID 不回收，避免旧 Note 引用
悄悄指向另一份证据。

同一 locator 不能在同一 Topic 出现两次；不同 Topic 可以各自拥有 `S001`，因为
Topic 是 Source 与 Note 的隔离边界。

## URL Source

URL 只允许 `http` / `https`。Registry 可以保存：

- title、URL、authority、checked time；
- 服务端 revision / ETag / release version；
- 实际获取内容的 SHA-256；
- 必要的短 evidence metadata。

默认不保存完整网页。没有当前获取结果时 `content_hash` 可以为 `null`；离线时不得
因此声称正文 freshness 已验证。

## Local Source

`relative_path` 必须相对 `.learn`，使用 `/`，解析后仍位于 `.learn` 内。禁止把项目
外部绝对路径保存为运行时强依赖。推荐把需要随包搬迁的资料放入对应 Topic 的
`sources/materials/` 或其他明确的 `.learn` 内路径。

V0.6.4 只索引能以 UTF-8 读取的 Markdown、text 和 code。环境无法读取的 PDF /
document 可以注册 metadata，但 status 必须是 `unknown` / `unavailable`，不得假装
已经提取；本版不加入 OCR。

## Optional Fields

- `version`：来源明确声明的版本；不猜测。
- `language`：稳定语言标签。
- `tags`：少量稳定字符串。
- `roles`：可选用途数组，只允许 `evidence / teaching`，去重且非空。
- `creator`：文章 / 视频 / 课程资源的创建者；不猜测。
- `selected_scope`：本轮实际选择的窄章节、主题或观察范围。
- `recommended_segment`：可靠确认后才保存的视频区间 / 章节；无法确认时保持 `null`，不得伪造时间戳。
- `reason`：为什么它比当前 Scope 的 AI-native 教学更有收益。
- `evidence`：必要时保存短 anchor metadata，例如
  `{ "anchor": "...", "locator": "section-name" }`。不是网页全文缓存。

未知字段必须在结构化更新中保留，为未来 UI 和 migration 留出兼容空间。

## Note 引用边界

Note 只引用本 Topic Registry 的 Source ID。建议在自然段或完整推导句末引用：

```markdown
Sources: [S001][S002]
```

并在 learner narrative 结束后的唯一 `## Sources` 章节记录少量真正支撑该 Concept 的来源：

```markdown
- [S001] LangGraph — Persistence
  - authority: official_docs
  - location: https://...
  - verified: 2026-08-26
  - supports: Checkpointer 基本职责；thread_id 使用规则
  - evidence-anchor: `checkpoints are saved at every super-step`
```

`verified` 由 registry 的真实 `last_checked_at` 派生，不能由模型手写。没有 support
关系的来源不为数量堆入 Note。

`evidence-anchor` 是可选的短原文定位。它属于前一个 `[Sxxx]` 条目；也可以写成
`evidence-anchor [S001]: ...` 明确指定。保存后 verifier 必须能在当前 local index /
source text 中找到；URL Source 没有本地正文时会明确 `unresolved`，不会 silent pass。

## 更新与并发

Registry 更新使用 SHA-256 optimistic concurrency、结构化三方合并与原子写入。
`sources` 是以 `source_id` 为 key 的数组；另一会话添加不同 Source 时必须合并，
同一 Source 的同一 metadata 字段并发变化时停止并报告。

Source helper 提供：

```text
python shared/scripts/source_data.py register ...
python shared/scripts/source_data.py index --learn-root <.learn> --topic <topic-id>
python shared/scripts/source_data.py search --learn-root <.learn> --topic <topic-id> --query <scope>
python shared/scripts/source_data.py verify --learn-root <.learn> --topic <topic-id> [--note <note.md>]
python shared/scripts/source_data.py validate ...
```

只有实际变化才更新 registry `updated_at`。重复注册相同 metadata 是幂等操作。

## Rebuildable Index

`sources/index.json` 只缓存 local Markdown / text / code 的 UTF-8 文本 chunks：

```json
{
  "schema_version": "0.6.4.4.1-alpha",
  "index_version": 1,
  "topic_id": "python",
  "created_at": "<helper time>",
  "updated_at": "<helper time>",
  "sources": [
    {
      "source_id": "S001",
      "content_hash": "<sha256>",
      "indexed_at": "<helper time>",
      "chunks": [
        {
          "chunk_id": "S001#C0001",
          "start_line": 1,
          "end_line": 24,
          "text": "..."
        }
      ]
    }
  ]
}
```

- hash 未变：保留该 Source 原 index entry，不刷新 `indexed_at`；
- 新增或 hash 改变：只重建该 Source chunks；
- local file 消失/不可读：registry 标 `unavailable`，清理该 Source index entry；
- registry 删除或 supersede：清理 cache entry，不改变其他 Source；
- URL / PDF / document：本版保持 metadata-only，不伪装已经全文索引；
- 整个 index 删除后可由 registry + local files 重建，Source IDs 不变。

关键词搜索只在当前 Topic、当前/changed/unknown 的可读 Source chunks 中执行，可用
`--source S001` 进一步限定 Scope。V0.6.4 不引入 embedding 或向量数据库。

## Teaching Resource 边界

Registry 只保存 metadata + selected scope + reason，不保存整篇博客、完整视频、字幕、课程 PDF 或聊天记录。`video` 默认 metadata-only，不进入本地全文 index。Teaching Resource 的 `current / changed / unavailable / superseded` 生命周期沿用现有 status；资源不可用不删除 Note Core，下次深入再选择替代资源。

`role = teaching` 不自动证明事实 claim。非权威文章 / 视频用于教学时，Note 中可核验的关键事实仍需独立 Evidence Source。Note 允许在 `## 想深入时` 记录真正使用过或确认高价值的少量资源，但 Core 必须在链接消失后仍可重学。
