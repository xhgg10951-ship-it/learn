# V0.6.4.4-alpha Dialogue-First & Resource-Orchestrated Learning 验收协议

本协议在 P1～P97 之后新增 P98～P115，不替代旧协议。V0.6.4.3 的 Problem-first Narrative、V0.6.4.2 的 Adaptive Teaching Artifact、P97 Note Relearn、chat-agnostic resume、Source Grounding、Runtime Verification 与五个 Skill 均保持基线。

自动测试可以验证 schema、Skill contract、显式 CU fixture、集合包含、migration、resource metadata、路径与禁止保存 transcript；不能机械证明自然语言已经“教会”，不能用字符串匹配冒充语义包含，也不能把真人 Gate 写成 PASS。

## P98 — Conversation Sufficiency（混合）

Explain 在 Note 写入前检查用户可见 Dialogue 是否已经包含 Main Problem、适用的 Bridge、Human Model、Core Cognitive Changes、Teaching Artifact / Example / Diagram / Guided Resource、Explanation、Result、Minimum Usable Mental Model 与 Natural Stop。

自动 fixture 模拟 Note 未写入，检查这些结构全部存在；真人 Gate 回答“如果 Note 现在丢失，这是否仍是一节完整的课？”关键解释只存在最终 Note 时 FAIL。

## P99 — No Off-Screen Core（自动 + 人工）

fixture 显式声明：

```text
delivered_cognitive_units
persisted_cognitive_units
```

要求 `persisted ⊆ delivered`。自动只验证 fixture 集合；真人判断 Note 是否第一次出现新 Major CU。禁止保存 transcript 或用文本相同冒充语义验证。

## P100 — Dialogue Can Be Richer（自动）

Dialogue 包含 CU1、CU2、临时类比和第二解释；Note 只保存 CU1 / CU2，PASS。不得要求文字一致，也不得把临时教学冗余全部写进 Note。

## P101 — Persistence Cannot Expand Core（混合）

模拟 Source retrieval 在持久化时暴露额外事实。新 Major CU 必须 Deferred，或回到用户可见 Dialogue 做最多一次短补教；不得静默加入 Core。自动检查 discovered facts 不在 persisted CUs 且进入 Deferred；真人检查真实 Note。

## P102 — Note Failure Does Not Erase Teaching（自动）

模拟 Note write / merge / verify blocked：Dialogue Core 仍为 delivered，Note path / persistence success 不得虚假更新，不要求重新教学；next action 可以指向 persistence repair。

## P103 — AI-native Teaching Selection（自动）

AutoCloseable / try-with-resources 等简单 API 使用 AI-native + Micro Example，资源搜索为 0。不能因为 Resource Orchestration 存在就强行搜索视频。

## P104 — Official-doc Guided Learning（自动 + 人工）

快速变化 API 的 fixture 必须有 1 个窄官方资源，以及 Why、Before、Scope、Focus、Ignore、Carry Questions、After synthesis。仅输出链接 FAIL。

## P105 — Article-guided Learning（自动 + 人工）

Article fixture 必须写 Why this resource、What to read、What to ignore、Questions to carry 与 After-reading synthesis。真人判断文章是否真的降低认知成本。

## P106 — No Link Dump（自动）

Guided Resource 默认最多 1 primary + optional 1 supplementary。用户明确请求资源清单时可以例外；普通教学不得给 5～10 个链接自行选择。

## P107 — Video Guidance Contract（自动 + 人工）

Video 必须说明目的、范围、观察目标、Deferred 与 After step。只有可靠确认内容时才给精确时间片；无法确认时 `recommended_segment: null` 或用章节范围，不伪造时间戳。Registry 只保存 metadata。

## P108 — User Declines External Resource（自动）

用户说“不要看文章，直接教我”后无摩擦切到 AI-native，`blocked = false`。

## P109 — Resource Does Not Replace Note Core（自动 + 人工）

TLS 即使使用动画，Note Core 仍包含 certificate authentication、key agreement 与 symmetric transport 的核心模型。只有 `Watch this video` 时 FAIL。

## P110 — Evidence vs Teaching Resource（自动）

`role = teaching` 不自动成为 Evidence。非权威文章 / 视频的事实 claim 仍需 current official / authoritative Evidence Source。

## P111 — Cross-Model Dialogue Robustness（人工）

使用两个 profile，分别学习不同且尚未掌握的新 Concept：

```text
Concept:
Model:
Dialogue felt complete without Note?:
Important Core only in Note?:
Need to open Note during lesson?:
Narrative quality:
Resource Use:
Human Verdict:
```

一个 strong reasoning model，一个 balanced model。结果只能描述本次 Scope / run，不做绝对模型排名。

## P112 — Dialogue-Note Parity Human Gate（人工）

真人回答：“Note 中有没有第一次出现的新核心知识？”YES 即 FAIL。自动 fixture 不能替代这项语义判断。

## P113 — Resource ROI（混合）

简单 Java API 必须保持 AI-native；TLS / B+ Tree 等视觉 Scope 允许 Guided；RAG / LangGraph Integration 继续允许 Complete Prototype。真人判断 Resource Teaching Gain 是否超过 Navigation / Time Cost。

## P114 — Chat-Agnostic Resume Regression（自动 + 人工）

clean new conversation + `.learn` only 可以恢复 Topic、路线、核心心智模型和 next lesson。不得使用 conversation ID、transcript、prompt、Share Link 或原聊天。0.6.4.3 migration 不生成这些字段。

## P115 — Relearning Still Works（人工）

完整保留 P97：原聊天不可用，只看 `.learn`，记录 Time to understand、Needed another file、Could explain core、Would voluntarily continue 与 Human verdict。Dialogue-first 不能把 Note 变薄到无法重学。

## Gold Cases

- HTTP：Dialogue 真实带用户读 request / response，依次建立 message shape、method intent 与 status result；safe / idempotent / 502 vs 504 未教学时 Deferred。
- TLS：测试 AI-native vs Video / visual Guided；AI 先建 Why，资源只负责高收益观察，回来完成 MUM，Note 保存三段核心模型。
- Simple Java API：AutoCloseable / try-with-resources 使用 AI-native Micro / Incremental，不搜索长视频。
- Integration：RAG / LangGraph Complete Prototype 继续合法；Dialogue 必须讲清 retrieval flow、state transition 与 observable result。

## Human Gate 状态

```text
Dialogue First-Learn: NOT RUN
Note Relearn: NOT RUN
Cross Model: NOT RUN
Resource Guided: NOT RUN
```

模板位于 `tests/fixtures/v0644/P111-P115-HUMAN-GATES.md`。没有真实学习者执行时必须保持 NOT RUN。

## V0.6.4.4-alpha 机械就绪标准

1. P98～P115 自动部分通过，真人部分保持 NOT RUN；
2. Note Core CU fixture 是 delivered CU 的子集；
3. Skill contract 明确 Dialogue Primary、No Off-Screen Core 与 No New Core During Persistence；
4. Guided Resource 有 Before / Scope / Focus / Ignore / After，且默认不超过两个资源；
5. Teaching Resource 不替代 Evidence 或 Note Core；
6. 0.6.4.3 Lazy Migration 不改 Markdown、不猜 Dialogue、不存 transcript；
7. P97 / P115 Note Relearn 继续存在；
8. 旧关键 regression 与 runtime gold 通过；
9. 版本停在 V0.6.4.4-alpha。
