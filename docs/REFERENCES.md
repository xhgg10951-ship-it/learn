# V0.6.3 Design References

本项目采用 **Human-directed, AI-assisted iterative engineering**。以下项目只用于
研究设计思想；V0.6.3 没有复制或改编其代码，也没有引入其运行时架构。

## Harduex/agentic-notebook

- Repository: <https://github.com/Harduex/agentic-notebook>
- Reviewed revision: `7901665ea4940c94fff55bc6debf4d77f5741edd`
- License: MIT, Copyright (c) 2026 Harduex
- Relationship: Inspired by; no code adapted.

研究的文件包括 `skills/agentic-notebook/SKILL.md`、`references/grounding.md`、
`references/ingestion.md`、`scripts/build_index.py`、`scripts/search_index.py`、
`scripts/verify_citations.py`，以及 mini variant 的 disk task ledger 设计。

吸收的思想：

- 每个 Source 有稳定 ID，chunk 只属于一个 Source；
- 以 content hash 跳过未修改来源，只重建受影响索引；
- Retrieve, don't recall；来源没有覆盖时明确拒绝 silent filling；
- citation verifier 应检查 Source 身份、anchor 和正文引用完整性；
- 检索缓存与长期证据分离。

明确没有采用：

- 原项目脚本或 `.notebook` 数据格式；
- OCR / transcription；
- 每个回答的逐 claim 论文式 citation footer；
- studio artifacts、podcast / video scripts；
- mini variant 的通用 task ledger。

## lfnovo/open-notebook

- Repository: <https://github.com/lfnovo/open-notebook>
- Reviewed revision: `a7de90d38aaf18ee85fd661854d35c11e44613e2`
- License: MIT, Copyright (c) 2024 Luis Novo
- Relationship: Inspired by; no code adapted.

主要研究 `docs/2-CORE-CONCEPTS/notebooks-sources-notes.md` 与
`docs/7-DEVELOPMENT/architecture.md`。

吸收的思想：

- Topic/Notebook 是隔离边界；
- Sources 是原始 Evidence，Notes 是 processed / evolving Synthesis；
- Note 的引用不得跨 Topic；
- Source metadata 与 Note lifecycle 应分别建模，为未来 UI 保留清晰边界。

明确没有采用：

- SurrealDB、embedding / vector search；
- API、Next.js、Docker、worker 或 provider abstraction；
- 全文网页 ingestion、Podcast 与 NotebookLM clone 范围。

## Attribution Boundary

V0.6.3 的 schema、Python 实现、测试和 Skills 文本均为本项目针对 portable `.learn`
约束重新设计。若未来实际复制或改编第三方代码，必须新增
`THIRD_PARTY_NOTICES.md`，保留许可证要求，并逐文件标明 derived / adapted 来源。
