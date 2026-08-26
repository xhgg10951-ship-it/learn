# ADR 0001: Separate Sources from Living Notes

- Status: Accepted for V0.6.3-alpha
- Scope: portable `.learn` knowledge package

## Context

V0.6.2 能把一次 Explain 保留成可重新学习的 Living Note，但一个 URL 只是正文中的
松散字符串：没有稳定 Source 身份、Topic 隔离、freshness、revision 或可验证 anchor。
未来重新打开 Note 时，无法确定知识来自哪里、来源是否变化，以及 canonical 内容能否
被当前证据继续支持。

## Decision

在每个 Topic 内建立独立 Source Registry，并采用：

```text
Topic → Sources → Notes
```

- Sources 保存证据身份、位置、authority、revision 与核验状态；
- Notes 保存基于 Sources 形成的当前可教学知识；
- Source IDs 在 Topic 内稳定，Note 只引用同 Topic IDs；
- 本地全文 / chunk index 是可重建缓存，registry 不是缓存；
- Source 变化只触发 evidence refresh，不自动重写 Note；
- Obsolescence 必须由 Source 证明 knowledge changed。

## Why Filesystem, Not a Database

`.learn` 已经是经迁移、并发和可搬迁测试验证的事实包。JSON registry、JSON index 和
Markdown Note 足以验证本版假设；数据库会引入部署、导出和迁移依赖，却没有当前测试
证明其必要性。

## Why Keyword Retrieval, Not Embeddings

当前目标是对单个 Explain Scope 定位少量官方文档或用户本地资料。标准库全文 / 关键词
search 可测试、可重建、可离线、没有模型或向量库依赖。只有未来真实检索测试证明召回
不足，才重新评估 embedding。

## Consequences

正面：Note 可追踪、Topic 仍隔离、`.learn` 复制后能恢复、索引损坏不会丢失核心知识。

成本：网络 URL 默认只保存 metadata，离线时无法重新读取未缓存网页正文；机械 anchor
验证也不能代替语义支持判断。Skills 必须显式报告 freshness / unresolved 状态。

## Rejected Alternatives

- 把 URLs 继续散落在 Note：没有 durable identity 或统一 freshness。
- 把 Source 正文直接写进 Note：Evidence 与 Synthesis 混合，生命周期冲突。
- 引入数据库或向量数据库：超出 V0.6.3 验证范围并破坏 portable-by-default。
- 批量给旧 Notes 猜 Sources：会制造无法审计的伪证据；迁移只做 Lazy Grounding 标记。
