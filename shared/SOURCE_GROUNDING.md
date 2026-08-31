# V0.6.4.4.1-alpha Source Grounding Contract

本协议定义五个学习 Skill 共用的证据边界。它只增加 Source Grounding，
不改变 Survey First、Explain / Practice opt-in、Review 独立和
Teach First, Persist What Was Actually Taught 的教学节奏。

## 目标模型

```text
Topic
├── Sources   原始证据与可重新获取的定位信息
├── Notes     基于证据形成、会随学习演化的当前知识
├── Overview  Topic 结构与导航
├── Practice  真实操作证据
└── Review    理解检验证据
```

长期知识链是：

```text
EVIDENCE SOURCE + OPTIONAL TEACHING RESOURCE
→ targeted retrieval / verification
→ USER-VISIBLE DIALOGUE TEACHING
→ canonical NOTE
→ REVIEW
```

Sources 与 Notes 是两个生命周期不同的数据层：

- Source 是 Evidence。Registry 保留稳定身份、位置、authority、核验时间、
  revision 与状态；公开网页默认不保存全文。
- Note 是 Synthesis。它保持可教学、可编辑，并只把当前 Sources 真正支持的
  知识写入 canonical Part A / Part B。
- Source index 是可删除重建的检索缓存，不是事实源；registry 和 Note 才是
  durable data。

V0.6.4 在同一个 Registry 中增加可选 Source 用途：Evidence Source 约束事实，Teaching Resource 帮助形成理解。V0.6.4.4 允许 Teaching Resource 参与 AI-native / Official-doc / Article / Video / Interactive / Mixed Teaching Surface Selection，但它首先服务用户可见 Dialogue，而不是 Note completeness。只吸收 pedagogy、ordering、visual advantage 与 problem-driven progression，不复制第三方正文、标题结构、措辞或示例。`role = teaching` 不自动成为事实证据；Teaching Resource 不得覆盖 Evidence Source 的 API / 版本事实。一个 Scope 通常使用 1～3 个 Evidence Sources 与 0～1 个 primary Teaching Resource，必要时 1 个 supplementary，不为“更 Guided”批量搜索博客。

如果 Source retrieval 得到的事实没有在本轮 Dialogue Core 中教学，它不能因为正确或有引用就自动进入 Note Core。Persistence 只综合已经交付的教学；新 Major CU 必须 Deferred 或回到用户可见 Dialogue 补教一次。

Teaching Artifact 变小不降低真实性：Evidence Source 继续约束事实，Teaching Source 只帮助选择载体与顺序，Runtime Verification 继续验证当前环境中的 runnable claim。真实运行 Micro Example 不意味着必须持久化其临时源文件；Source Registry 也不得被用来保存 ephemeral runtime path。

## Rule 1 — Retrieve Before Claim

快速变化的技术事实，包括具体 API、参数、版本、弃用、推荐方式和运行行为，
在进入长期 Note 前必须先针对本轮 Scope 检索当前 Topic Sources。

已有 Source 仍为 `current`、revision 未变且没有冲突时可以复用，不重复研究。
聊天记忆和模型记忆不能代替检索。

## Rule 2 — Source Before Note

Detailed Learning 的核心事实必须能追踪到当前 Topic 的稳定 Source ID。
引用以 Section 或关键 claim 为粒度，优先放在自然段或完整推导句末，保持教材
可读性；不要求每句话一个 citation，也不能只在文末堆一批与正文没有明确关系的
链接。Source metadata 与完整 Sources 列表放在 learner narrative 之后。

## Rule 3 — No Silent Filling

当前 Sources 没有支持某个具体事实时，不得把模型记忆静默写进 Canonical
Knowledge。面向用户可以明确写：

```text
Outside verified sources: ...
```

或者：

```text
Current Sources do not support this claim.
```

默认不把该内容写入 Note 的 Part A / Part B。需要长期保留未决问题时，必须
明确标成 unsupported / unresolved，而不是伪装为已验证结论。

## Rule 4 — Conflicts Stay Visible

Sources 冲突时先比较：

1. 版本与发布日期；
2. 适用范围；
3. authority；
4. 是否是原始材料或二手转述。

能以证据解决时写清条件。无法解决时保留冲突，列出相关 Source IDs，并暂停
受影响知识的确定性判断；不得静默挑选一个来源。

## Rule 5 — Current Knowledge Requires Current Evidence

Canonical Note 的 Obsolescence / Archive 只能由与当前 Scope 直接相关的 Source
证据触发，例如官方 deprecation、Migration Guide、Release Notes 或当前官方
推荐明确变化。模型记忆、发布时间先后或 Source 文字变化本身都不够。

## Source Changed ≠ Knowledge Changed

`content_hash` / `revision` 变化只说明 Source 变了。刷新流程必须进一步判断
支撑当前 Note 的知识是否变化：

- 只有排版或非核心措辞变化：更新 Source revision 和核验时间；Note 不重写，
  Change Log 不制造噪声。
- 支撑 claim 的含义变化：更新受影响的 canonical Section；必要时按既有策略
  最小归档真正有维护价值的 legacy 内容。
- 无法判断：Source 保持 `changed`，相关知识标记需要刷新，不自动改写。

这个判断属于学习 Skill 的证据化决策，不由 hash helper 猜测。

## Targeted Retrieval

Source 层服务学习速度：

1. 先锁定 Topic 与本轮 Scope；
2. 从 registry 复用已有 Source；
3. 检查 status、last_checked_at 与 revision；
4. 只在必要时重新获取当前官方资料；
5. 用关键词、全文或简单 chunk search 定位相关 evidence；
6. 读取真正支持 Scope 的短片段；
7. 完成教学，再一次性更新 Note / state。

Explain 一个 Checkpointer 不得扩张成扫描整个框架文档。Start 的 Survey 只注册
支撑核心链的少量权威 Sources，不能变成完整研究任务。

## Citation Integrity

长期 Note 的 Source 引用必须通过确定性检查：

- Source ID 存在于当前 Topic registry；
- 该 Source 有且只有 URL 或安全 relative_path 定位；
- 必需 metadata 与 status 合法；
- local Source 的 relative_path 在 `.learn` 内且文件可读；
- 若引用 evidence anchor，anchor 能在该 Source 当前索引文本中找到；
- 无法验证时结果必须是 unresolved / error，不能 silent pass。

机械验证只能证明“引用存在、anchor 可找到”，不能证明该片段在语义上足以支撑
claim。写 Note 的 Skill 仍必须人工执行支持性判断，并保留来源中的限定语。

## Freshness 与离线降级

- 网络可用：快速变化 Scope 必要时重新核验当前官方 Source，并用真实 helper
  时间更新 `last_checked_at`。
- 网络不可用但已有 Source metadata / local index：可以继续读取已持久化知识，
  同时明确 `freshness not verified`。
- 网络不可用且当前 claim 需要新鲜证据：不以模型知识冒充 current；保留未决并
  告知需要重新核验。

离线不等于知识丢失。`.learn` 中的 registry、Notes、state、Overview、Review
和 local Source refs 仍可恢复。

## Local Sources 与可搬迁边界

用户提供的 Markdown、文本、代码或环境原生能读取的文档可以用相对 `.learn`
路径注册并建立轻量索引。V0.6.4 不加入 OCR；无法读取时如实记录 status。

- 不把项目外绝对路径保存为可搬迁强依赖。
- `relative_path` 必须留在 `.learn` 内。
- 公共网页只保存 URL、metadata、hash / revision、必要的短 excerpt 或 evidence
  anchor；默认不镜像网页全文。
- rebuildable `sources/index.json` 可以删除并由 local Sources 重新生成。
- URL Source 没有本地全文时仍可注册和引用 metadata；离线时只是不具备当前正文
  anchor 的重新检索能力，不能假装已缓存。

## Review 与 Practice

Review 测理解，不考 Source 名称。Answer Key 以 canonical current Note 与 current
Sources 为依据；二者冲突时暂停受影响题目，先刷新知识，不把用户按旧资料判错。

Practice 的 API 与行为定义可由 Sources 核验，但通过与否仍以真实代码、真实运行
和验收结果为准。文档说“应该能运行”不是 passed evidence。

## 写入与时间

`added_at`、`last_checked_at`、registry / index 更新时间都必须通过
`learning_data.py` 的真实时间 token 生成。Source registry 是结构化 JSON，更新
继续使用 SHA-256 optimistic concurrency；Note 的 Sources Section 继续使用精确
Markdown Section merge。任何并发冲突都停止并报告。
