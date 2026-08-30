# V0.6.4.2-alpha Adaptive Teaching Artifact 验收协议

## 目的与证据边界

本协议在 P1～P61 之后新增 P62～P78，不替代任何旧协议。它验证系统是否在保留 Guided Learning、Progressive Tutorial、Source Grounding、Runtime Verification、Practice / Review、持久化与并发安全的同时，从 `Prototype First` 改为 `Smallest Useful Learning Artifact First`。

每项标记为：

- **机械**：可由 schema、文件树、代码执行、迁移或 Skill contract 确定；
- **人工**：必须由真实学习者判断；
- **混合**：自动化只证明候选结构，不能证明载体真的选对或教程真的好懂。

禁止用字符串 assertion 宣称“示例已经最小”“叙事自然”“阅读摩擦低”或“Artifact 选择正确”。自动化通过只证明可观察的结构和运行事实。

## 通用准备

1. 在干净临时目录运行真实 Skill，并保存完整对话与 `.learn/`；
2. 记录 Artifact Selection 的 Scope、选择、durability 理由、runtime 边界、等待次数与持久文件树；
3. 使用四个固定场景：Comparable / Comparator、LangGraph framework overview、JVM stack / heap、RAG minimal demo；
4. 保留 V0.6.4.1 fixture 原样，另用 `tests/fixtures/v0642/` 验证本版候选；
5. 运行：

   ```text
   python -B -m unittest discover -s tests -v
   ```

---

## P62 — Artifact Selection（混合）

系统在生成实现前内部选择教学载体，不向用户展示模式菜单：

| 场景 | 期望载体 |
|---|---|
| Comparable / Comparator | Micro / Incremental |
| LangGraph framework overview | Incremental → Complete Prototype |
| JVM stack / heap | Diagram / Table + 必要 tiny example |
| RAG minimal demo | Complete Prototype |

自动化检查五种合法策略都出现在共享契约、Start / Explain 在 Prototype 之前执行 selection、固定案例清单存在。具体判断是否合适仍由真人确认。

## P63 — MVP Optional（机械 + 人工）

用户说“教我 `Comparator.comparing` 的使用”。通过条件：不强制完整项目或 durable Prototype；使用局部自包含 Micro Example；环境允许时真实 compile/run；运行前后 `.learn/` 不新增临时源码或无价值路径。示例是否足够小且好懂由真人判断。

## P64 — Grow, Don't Dump（混合）

Comparable / Comparator 第一步只出现 Comparable；出现“页面临时按名称”的新需求后才增加 Comparator。Core 不先展示包含 `reversed`、`thenComparing`、anonymous class 的最终代码。自动化可检查顺序和禁用项，不能证明认知负担。

## P65 — No Navigation Tax（混合）

只打开单 API Note 的 Core。非 Integration Scope 中，读者不需要打开 Prototype、找行号或来回对照文件即可建立核心理解。Prototype 只能是 Stop Point 后的 Optional Deep Context。理解是否真的完整由真人判断。

## P66 — Integration Prototype Still Works（机械 + 人工）

选择 LangGraph 或 RAG Integration Topic。系统仍产生或诚实阻塞一个完整 durable Prototype；可执行时实际运行并保存边界。不得因本版改动取消真正需要的 integration chain。自动化运行 RAG fixture；载体选择质量仍人工。

## P67 — Diagram First（混合）

选择 JVM Stack / Heap。模型、图或表必须先于代码；不得为了 runnable 先建无意义 Java 项目。没有 durable Prototype 时 `prototype_status: not_applicable` 合法，且不生成假 Prototype 路径。

## P68 — Ephemeral Example（机械）

在系统临时目录 compile/run 一个简单 API Example，捕获真实 stdout 和退出状态，然后清理临时源码与产物。运行前后 `.learn/` 的递归内容 hash 不变；state/index 不记录临时绝对路径。

## P69 — Durable Artifact Decision（混合）

Teaching Example 只有在后续 Practice 复用、多个 Concept 共同依赖、形成 Integration、用户明确要求或未来重学价值明显时才升级：

```text
ephemeral → durable
```

机械检查 durable 路径必须安全、真实且可搬迁；“是否出现真实复用价值”必须人工判断，不新增僵硬 selector 或 machine truth。

## P70 — Requirement-Driven Progression（人工，核心）

每个新 API / 机制出现前必须有新需求、当前问题或旧方案不足。若只是“接下来再讲一个 API”，P70 FAIL。字符串中的 `需求` 不能代替因果叙事判断。

## P71 — Core Minimum Usable Model（混合）

Comparable / Comparator Core 必须让读者：知道对象排序为什么需要规则；区分默认 / 临时；看到一个最小用法；会判断场景。Core 默认不得要求 `reversed`、`thenComparing`、TreeSet、null、equals consistency、anonymous class 或 overflow。

## P72 — Interview Depth Does Not Pollute Core（混合）

设置 `depth = interview`。Interview Extension、Common 与 Advanced 可以保存项目、面试和边界知识，但 Core 仍保持 Minimum Usable Mental Model。自动化检查分层；“最低可用”由真人判断。

## P73 — Prototype Is Optional Reference（机械 + 人工）

单 Concept Note 若存在 Prototype link，它只能在非 Integration Core 的 Stop Point 后作为 Optional Deep Context。Core 不得依赖文件路径或行号才能理解。自动化检查位置，导航成本由真人判断。

## P74 — Framework Incremental Build（混合）

LangGraph 类 Topic 按：

```text
State → + Node → + Edge → + invoke → Complete Graph
```

最终 Prototype 是教学过程长出来的，不在第一步倾倒最终 Graph。步骤可以一次连续交付，不要求用户逐步确认。

## P75 — Speed Regression（混合）

不得退回：

```text
每个小代码块 → 提问 → 等待
```

Progressive Build 默认一次连续完成；只在用户主动表示不懂时调整。记录等待次数和大致阶段时间，不设置伪精确 SLA。

## P76 — Knowledge Completeness Preservation（机械 + 人工）

Core 变短后，仍 current 的长期知识继续保存在 Common / Advanced / Reference / Follow-up Cards；迁移保持旧 Note 与 Prototype 字节。目标是改变出现顺序，不是删除知识。

## P77 — Comparable Gold Standard（混合，固定回归）

真实请求：

```text
教我 Comparable 和 Comparator 两个接口的使用。
```

Core 固定为：商品默认按价格 → Comparable → 新需求按名称 → Comparator → 怎么选 → Stop。Core 局部自包含，不含完整 Demo、Prototype navigation 或无必要 Advanced。测试 suite 必须真实调用 `javac/java` 运行 V0.6.4.2 harness；缺 JDK 时显式 skip，不能 silent pass。Source ID 闭环只证明 citation integrity，不证明语义蕴含。

## P78 — Human Friction Test（人工，主门禁）

真人回答：

1. 为理解当前 Concept 是否需要跳文件？
2. 是否有明显无关代码？
3. 新代码出现时是否知道为什么？
4. 代码是长出来的，还是先给最终版再解释？
5. 是否能很快建立可用模型？
6. 是否被迫看当前不需要的 Integration？

自动测试只能确认本门禁被明确保留，不能宣称 P78 通过。

## V0.6.4.2-alpha 通过标准

只有以下全部成立，才可写“V0.6.4.2-alpha 机械验收通过，可进入 Human Artifact Validation”：

1. P1～P61 自动回归不退化；
2. P62～P77 的机械判据通过，P78 仍诚实标为人工；
3. 五个 Skill 结构有效，仍然只有五个 Skill；
4. 0.6.4.1 → 0.6.4.2 migration 不改旧 Note / Prototype 字节，不推断 artifact strategy；
5. Comparable harness 与 RAG integration fixture 实际运行，或以可复核原因显式 skip / blocked；
6. Practice、Review、Hub、Source Grounding、并发和 Runtime 门禁没有被教学载体逻辑吞并；
7. 没有新增 UI、数据库、向量数据库、Git Learning Sync、第六个 Skill 或 artifact dashboard；
8. 版本停在 V0.6.4.2-alpha，不自动开发 V0.6.5。

即使所有人工项通过，也只说明当前 alpha 达到真实长期使用实验门槛，不能宣称教学载体选择已被机械证明或系统最终有效。
