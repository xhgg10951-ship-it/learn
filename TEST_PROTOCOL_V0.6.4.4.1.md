# V0.6.4.4.1-alpha Lesson Cohesion & Pace Guard 验收协议

本协议只验证 Lesson 粒度、Capability Closure、Core / Optional 路由与旧能力不回归。自动测试证明结构化 fixture 与合同存在，不能替代真人节奏判断。

## P116 — Cognitive Step ≠ Lesson

同一 Main Question 下多个紧密依赖的 Cognitive Steps 可以在一个 Lesson 连续教学，不为每步强制等待“继续”。

## P117 — Capability Closure

每个 Core Lesson 有 Main Question、Target Capability 与 Required Cognitive Units。Required CU 缺失时不得 Stop。

## P118 — Necessary Consequence Merge

B+ Tree Gold Case 中 `page-fanout` 与 `leaf-range-scan` 同属“为什么数据库索引常用 B+ Tree”这一 Core Lesson。

## P119 — Independent Capability Separation

InnoDB 查询路径与联合索引 / 最左前缀保持独立 Lesson；Same Topic 不触发机械合并。

## P120 — Optional Does Not Block

Java 后端首次学习目标下，页分裂与 UUID / 自增主键为 Optional Deepening，不进入未完成 Core Route 的 next action；Core 完成后先报告完成。

## P121 — Goal-relative Core

目标改为 MySQL write-performance deep interview 时，写路径 trade-off 可以提升为 Core。

## P122 — No Knowledge Dump

Capability Closure 不取消 One Cognitive Change、Cognitive Load Budget、Progressive Explanation 或 Dialogue-first。

## P123 — Lazy Migration

`0.6.4.4-alpha → 0.6.4.4.1-alpha` 只升级 JSON schema；旧 Notes、Learning Path、状态与 next action 不按模型猜测重写。

## P124 — Human Pace Gate

使用此前未学过的新 Topic，记录 Core Lesson、必需“继续”次数、每课独立能力、Optional 是否阻塞与总用时。以 Time / Interaction to Capability 判断，结果保持人工填写；当前 `NOT RUN`。

## Mechanical Ready

运行：

```text
python -m unittest discover -s tests -p "test_*.py"
```

机械通过、B+ Tree Gold 通过且无 Blocking defect 后，冻结 V0.6.4 教学架构。普通体验问题进入 `docs/PEDAGOGY_BACKLOG.md`，不继续开发 V0.6.4.4.2 / V0.6.4.5。
