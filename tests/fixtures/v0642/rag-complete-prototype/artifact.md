# RAG Integration Artifact

教学载体：Complete Prototype

选择理由：本 Scope 要理解 Loader → Splitter → Embedding → VectorStore → Retriever → Prompt → Answer 的端到端连接，integration 本身就是学习目标。

Durability：durable。多个 Concept 和后续 Practice 都可复用本文件旁的 Prototype。

Runtime：`prototype/rag_demo.py` 只用 Python 标准库，可在离线测试中真实运行；它用确定性 tiny components 展示集成边界，不声称替代生产 embedding model 或 LLM。
