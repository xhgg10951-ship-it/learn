# V0.6.4.4.1-alpha Persistent Concept Note 协议

## 角色与位置

一个 Concept 永久维护一个主 Note：

```text
<learn-root>/topics/<topic-id>/notes/<concept-id>.md
```

文件名使用 `state.json.concepts[].id`。显示名称变化不改变稳定 ID；同一 Concept 后续 Explain、Practice、Review 都更新同一文件，不创建 `-2`、`-session` 或日期版主 Note。`state.note_path` 只在文件真实存在后记录相对 `.learn/` 的路径，并且永远指向主 Note，不得指向 `_archive/`。

主 Note 是人类可读的 **Personal Learning Memory + Relearning Layer**，同时承担三种互不混淆的内容职责。它不是 complete replacement textbook，也不复制所有外部深度资料；它是从用户已接受的教学和当前证据形成的 synthesis。证据身份、位置与 freshness 由当前 Topic 的 `sources/registry.json` 管理：

```text
Part A — Quick Review       → 已经学会后，约 3 分钟恢复核心模型
Part B — Detailed Learning  → Adaptive Progressive Tutorial Artifact；忘记较多后从 Core 渐进重学
Part C — Personal Evidence  → 回看自己的误解、踩坑与实践证据
```

它不是第二份进度事实源，不得维护权威的 `learning_status`、`confidence`、`next_action` 或 `next_review_on`；这些机器状态只在 `state.json`。

Part A / B / C 是系统内部的稳定内容身份，不是要求显示给学习者的标题。新建或按 V0.6.4.4 明确刷新后的 Note 默认直接呈现为教程，阅读顺序是：

```text
Entry Hook / Main Question
→ Learning Bridge（有真实 evidence 时）
→ Problem → Existing Model → Why It Breaks
→ One Cognitive Change → Smallest Useful Artifact → Result
→ 必要时重复下一个认知变化
→ Minimum Usable Mental Model
→ Stop Point
→ Summary / Common / Interview / Advanced（按需）
→ Quick Review（已经学会后使用）
→ Personal Evidence（只有真实内容时）
→ Sources
→ Change Log（只有知识变化时）
```

已有 Note 可以继续保留 Part A → Part B → Part C 的物理顺序；迁移不为此改写旧文件。只有真实 Explain / refresh 才把受影响部分 Lazy Upgrade 为 learner-first 顺序。Learner-facing 导航不得由 `Part B`、`Level 1`、`Tutorial Artifact`、`Core Stop Point`、`Evidence Level` 等系统语言主导。

旧格式仍可保留一行“如何阅读”的兼容导航，并明确“重新学习者从 Core 开始”；新格式则直接从第一个自然问题开始，不再让读者先解析系统层级。

## 推荐结构

只创建有真实内容的章节，不要求每篇 Note 填满模板。下面是 learner-facing 示例，不是必须逐项照抄的 heading 清单：

```markdown
# <Concept Name>

## 先看一个问题

用场景或冲突建立 Main Question；有真实迁移基础时，在正文中自然加入 1～3 段 Learning Bridge。

## <为什么旧模型在这里不够>

一次只建立一个主要认知变化，并用最小例子、图、场景或实际结果证明。

## <下一个必要问题；没有就省略>

只在 Minimum Usable Mental Model 仍缺一环时继续，不为覆盖目录而扩张。

## 到这里先停

用自然语言说明现在已经能理解、判断或使用什么；此时六项 Minimum Usable Mental Model 已成立。

## 现在再压缩成一张表 / 一段总结

只有内容类型确实适合时才出现。

## 接下来按需学

- <高频需求 → Common>
- <面试追问 → Interview>
- <边界 / 性能 / 底层 → Advanced>

## 复习时看这里

一句话、核心选择、最常用入口和 1～3 个真实高频坑。

## 我的学习记录

只在存在真实 Personal Evidence 时出现；没有内容时整个章节省略。

## Sources

## Change Log
```

`Part A / B / C` 的内部职责可以用相邻 HTML comment（如 `<!-- learn:part-a -->`）辅助未来工具识别，但默认可见 heading 使用自然教程语言；当前 Section merge 仍以完整自然 heading path 与 hash 为准。不同 Topic 可以使用语义等价标题，验收的是 Problem-first narrative 和 Minimum Usable Mental Model，不是标签存在。禁止为了模板完整生成“暂无”“暂未涉及”、空 Common、空 Advanced、空 Personal Evidence、模型猜测或重复导航。没有真实内容的章节直接省略；以后有证据时再加入。`Sources` 与 `Change Log` 保留在 Note 尾部，只在确有来源核验或知识变化时出现。

## First Screen Rule

Note 打开后的第一屏应让用户约 30 秒内进入一个值得解决的问题，并能回答：

1. 这个知识解决什么问题？
2. 我已有的模型为什么在这里不够？
3. 这一步只准备改变哪个主要认知？
4. 学完以后能够判断或使用什么？

第一屏禁止完整对比表、完整特征列表、大代码块、大 API 列表、面试模板、口诀、8～10 个“必须记住”、Source metadata 或 Advanced edge cases。不要先给压缩总结再要求用户倒推理解；Quick Review 不得位于新 Tutorial 主路径之前。

## Source 引用与支持边界

涉及可核验事实的 Part A / Part B 必须遵循 [Source Grounding Contract](SOURCE_GROUNDING.md) 与 [Source Registry 协议](SOURCE_SCHEMA.md)。引用使用当前 Topic 内稳定 Source ID，优先放在真正受支持的自然段末或完整推导句末，不把 learner sentence 拆成 metadata 碎片：

```markdown
Checkpointer 在每个 super-step 保存 checkpoint。[S001]

Sources: [S001][S002]
```

唯一 `## Sources` Section 记录 ID、标题、定位、registry 派生的 verified time、支持范围和可选短 evidence anchor，并放在教程、按需层和 Personal Evidence 之后。URL、authority、hash 与状态的权威值仍在 registry；Note 不维护第二份 Source 事实源。

写入或刷新后运行：

```text
python shared/scripts/source_data.py verify \
  --learn-root <path-to-.learn> \
  --topic <topic-id> \
  --note topics/<topic-id>/notes/<concept-id>.md
```

- `S999`、跨 Topic Source ID、正文引用但 Sources Section 未声明、missing local file、changed/unavailable/superseded Source 或找不到 evidence anchor 都必须显式失败或 unresolved。
- 机械验证不证明语义支持性；Skill 仍需判断 evidence 是否真正支持 claim，并保留版本、范围和限定语。
- Sources 不支持的内容不得进入 canonical Part A / B；面向用户可标 `Outside verified sources`。确需长期记录的未决问题必须显式标 unsupported / unresolved。
- Sources 冲突时保留相关 IDs 与冲突条件，将 Concept 标 `conflicted`，不静默选择，也不生成确定性 answer key。

## Part A — Quick Review

Part A 面向“我学过，只想快速恢复”。它可以使用 `复习时看这里` 等自然标题，但不得出现在第一次 Tutorial 主路径之前。它必须比 V0.6.4 更短，只保留一句话、核心区别、怎么选、最常用入口和 1～3 个高频坑。它可以包含一个极短示例，但不得变成长教程，也不得把全部 Advanced edge cases 压缩进去。

Review 默认从 Part A、`state.json` 和真实 Practice / Review evidence 形成核心考察范围。Part A 不得复制 state 的掌握状态或复习日期。

## Part B — Detailed Learning

Part B 面向“我第一次学 / 已经忘了，需要重新学懂”。V0.6.4.4 把它定义为 **Dialogue-derived Learner-First Narrative Tutorial**：不是“比摘要长一点”，不是 Complete Knowledge Record，不是 Complete Prototype 的阅读说明，也不是把系统 schema 渲染成 Markdown。它必须保存本轮已经在用户可见 Dialogue 中真实教学过、并且有效的认知路径，而不只是抽象定义。

正式包含关系是：

```text
Dialogue Cognitive Content ⊇ Note Core Cognitive Content
```

对话可以有临时类比、第二解释、失败例子和个性化连接；Note 不必逐字复制，但 Note Core 的每个 Major Cognitive Unit 必须已在本轮交付。Persistence 不能首次发现或扩展 Core；只能 synthesize、organize、compress、clarify wording 与 cite。需要新 Major CU 时 Deferred，或回到用户可见 Dialogue 做最多一次短补教。

适用时形成以下逻辑：

```text
Entry Hook / Main Question
→ Learning Bridge（有 evidence 时）
→ Problem
→ Existing Mental Model
→ Why It Breaks
→ One Cognitive Change
→ Smallest Useful Artifact
→ Result
→ Remember
→ Next Necessary Change（只有 MUM 仍缺一环时）
→ Minimum Usable Mental Model
→ Stop
→ Summary
→ Optional Common / Interview / Advanced
```

不是每篇都机械创建全部标题，也不是每个 Concept 都必须有代码或 Prototype；自然正文已经完成作用时不重复暴露 `Problem / Model / Result` 标签。但最终必须形成适合本 Scope 的因果链 + 载体 + 过程 + 边界。`quick` 可以很短；`interview` / `deep` 可以在 Common、Interview Extension 或 Advanced 中系统覆盖 Scope 内的机制、例子、项目、表达、Debug 或权衡。**Depth Controls Coverage, Not First-Screen Density**：Depth 表示可继续深入的层次，不得自动扩大第一次认知主线，不得为了 deep 生成百科全书，也不得越过 Explain Scope。

### Reading Levels

- **Core（时间随真实 Scope）**：只建立 **Minimum Usable Mental Model**——真实问题、准确人话模型、核心机制、证明机制的最小载体、使用时机和一个相邻概念区分。读完已经可以理解 / 使用 / 判断并继续下一 Concept。
- **Common Usage（按需）**：日常真正高频的变化和组合。
- **Advanced / Edge Cases（以后再看）**：精确 contract、legacy / alternative syntax、极端边界、容器差异、内部实现、性能和面试深挖，除非它们是理解 Core 的真实前置。

层级是阅读顺序，不是 priority 标签。Core 不回答“这个 Concept 有哪些重要知识都应讲完”，只回答“怎样重建本阶段已经形成的核心理解”。Core Knowledge + High-value Common + Personal Evidence + Deepening Navigation 已足够；不追求百科全书。Core 末尾使用自然语言 Stop Point，明确“已经能解释 / 区分 / 选择 / 写出哪一个最小用法就可以停止”。

### Cognitive Load Budget

写 Core 前先在系统内部列出 New Cognitive Units，每项用一句“学前模型 → 学后模型”描述。若 beginner / transfer Core 同时引入多个可以独立理解、独立后置的模型，必须减少 Core、把它们移到后续 sub-lesson / Common / Interview / Advanced，或在同一 Note 中分段教学。不得用“最多 4 个知识点”“最多 500 字”之类机械限制代替判断。

同一个 Concept 可以逐渐形成 Lesson 1 / Lesson 2 / Lesson 3，但只更新同一个 `notes/<concept-id>.md`。是否在同一轮连续交付取决于 Cognitive Load；拆 Lesson 不能制造 `concept-1.md`、`concept-2.md`。

### Different Narrative Shapes

- 流程 / 生命周期：Why → model → process → why-not-less，术语细节后置；
- 对比：scenario A → trade-off → scenario B → trade-off → 最后 summary table；完整对比表不得成为首次入口；
- API / 编程：Problem → Tiny Example → Result → new requirement → new API，继续保留 runnable verification 与短代码；
- Integration：允许从 Preview 逐步长成 Complete Prototype，不因 Cognitive Units 而把真实集成链拆得支离破碎。

### Progressive Code

代码 Concept 的教学块通常约 3～12 行，并且一个 Step 默认只引入一个主要新认知。每个新 API / 机制前必须先出现新需求、问题或旧方案不足，即 **One Requirement → One New Idea**；不得因为某 API 还有常见方法就顺便展开。超过约 15～20 行先判断能否：

1. 拆成多个递进片段；
2. 只展示当前变化的 diff；
3. 若 Integration Matters，把完整 runnable implementation 留在 durable `prototype/`；
4. 若不需要 Integration，继续使用局部自足的 Micro / Incremental Example，而不是为可运行性扩成项目。

主 Tutorial 只展示当前推荐写法；多个等价写法、anonymous / legacy syntax 进入 Advanced / Alternative Syntax。代码前或紧邻位置先给人话模型，结果必须紧跟对应片段。Incremental Example 必须真实“长出来”：`Base → 新需求 / 旧方案不足 → 一个变化 → Result`，不得先贴最终代码再拆。只有 Integration 本身是学习目标、意义依赖系统上下文、用户明确要求结合项目，或 Practice / Debug 需要真实代码时，才要求打开 Prototype；此时先告诉用户看哪个定义、组件或小范围位置以及为什么。其他情况下 Prototype 只能是 Optional Deep Context。

Micro / Incremental Example 可以在系统临时目录真实 compile / run / execute 后不保存源文件。Note 保存足以重学的代码片段、运行命令语义、关键真实输出和解释，但不保存无效临时路径。Runtime Grounding 不把 Teaching Example 自动升级为 Durable Prototype。

### Follow-up Cards

Core Stop Point 后可以增加很短的 `按需继续 / Follow-up Cards`，用“后续需求 → 对应 Common / Advanced 知识”导航，例如：

```text
你已经会用了。接下来按需：
- 想倒序 → reversed
- 想多字段 → thenComparing
- 数据可能有 null → null handling
```

Cards 不是展开后的教程，也不把全部 Reference 重新塞回主线；对应知识已有内容时链接到该 Section，尚未教学时只说明它解决什么问题。

### 有效解释路径提炼

如果本轮经历：解释 A 没帮助 → 解释 B 仍有缺口 → 例子 C 后用户理解，收尾时不复制 A/B/C 的聊天序列。应判断真正起作用的模型与例子，去掉重复和聊天语气，保存“有效解释 B 的必要部分 + 例子 C + 推导连接”。

原则是：

> 保留教学信息密度，不保留聊天形态。

禁止把 `用户：… / AI：…` 全文、礼貌往返、反复提问或未采用的冗余解释直接复制进 Note。可以保留推导、类比、对照、代码、运行结果和错误解释，但必须整理成可独立阅读的教材化正文。

### Persistence Fidelity 与 Deepening Resources

写入前按当前 Explain 生命周期的 CU 列表检查 `persisted_core_cognitive_units ⊆ delivered_cognitive_units`。这不是字符串匹配，也不持久化 trace 数据；它只阻止 Note 在屏幕后首次完成主要教学。Note 应保留本轮有效的 Main Problem → Bridge → Human Model → Change → Artifact / Resource → Result 因果链，不能为 taxonomy 整齐改写成定义清单而破坏学习路径。

Note 可以在尾部加入自然标题：

```markdown
## 想深入时

- 官方文档：适合查精确 API；本轮选读 <scope>
- 动画 / 视频：适合理解 <visual process>；观察 <focus>
```

只记录本轮真正使用过或确认高价值的 1 个 primary 与必要的 1 个 supplementary。Core 不依赖链接；资源 `changed / unavailable / superseded` 时不删除核心知识。不得复制整篇博客、课程 PDF、完整字幕或大段第三方教程正文；合理短引用需清楚 attribution，解释和例子由系统重新综合。

## Tutorial Quality Gate

写完 Part B 后执行结构判据：

> 如果用户两周后忘了聊天，只靠这篇 Note，是否知道从哪里开始，能否先读 Core 从本轮实际前置水平重新学懂 Scope，并知道什么时候可以停止？

先通过 Conversation Sufficiency、Cognitive Parity 与 Persistence Fidelity，再检查 First Screen 和 Note 自足性。适用内容应包含：Main Question、真实问题、人话模型、因果、Smallest Useful Learning Artifact、One Cognitive Change、紧邻真实结果、使用时机、相邻概念区分、Stop Point、Deferred 边界、至少一个实际错误/反例和前后关系。还必须执行三个 Note 门禁：

1. **Tutorial Gate**：是否有代码、setup、组件或上下文只是为了让 Demo 完整，却不帮助理解当前 Scope？有则从 Tutorial 主线删除。
2. **Navigation Tax Gate**：只读 Note Core，是否必须打开另一个文件、找行号、上下跳转或在大段代码中过滤无关部分，才能建立 Minimum Usable Mental Model？若是，且不是 Integration / system-context / explicit-project / Practice-Debug 例外，则 FAIL；把必要模型、片段和结果放回 Core，Prototype 降为 Optional Deep Context。
3. **Learner Surface Gate**：默认可见正文是否先建立问题和模型；是否被 Part A/B/C、Level、Schema、Evidence、Source metadata、空章节或先行 summary 主导；自然标题改变后语义是否仍成立？若系统语言主导导航或必须靠模板标签才能通过，则 FAIL。

若答案是否定的，优先复用本轮已核验内容补足；不得重新做第二轮完整 Source Research / Explain，也不得扩张 Scope。明显不满足时，state 写 structural incomplete / self-sufficiency not-ready 与少量缺失项，不能追加完整 deep dive。结构通过最多得到 self-sufficiency candidate；标题、短代码块数量、存在 Prototype 或 AI 自检都不能证明 human relearn passed。

## Part C — Personal Evidence

Part C 只保存用户真实发生的高信号个人证据：重要误解及纠正、实际踩坑、真实 Practice / Review 错误、对该用户有效的纠正模型、相对 evidence 路径和相关代码位置。不得推测用户“可能会错什么”，也不得保存“用户要求学习 X”“本次介绍了 Y”“今天学习了 Z”一类普通 Session Summary；这些已由 state、Note 与 journal 表达。

完整题目、原始回答、运行日志和整份源码仍留在 `reviews/`、`practice/`；Part C 只保存长期有用的压缩结论与相对链接。`important_errors` 的机器索引仍在 state，并且只允许读取旧数组后去重追加。

## Living Note 与 Current Knowledge First

主 Note 默认回答“现在应该怎么理解和使用”，而不是保存所有历史版本：

- 仍然正确、只是新增证据：最小补充相关 Section。
- 官方证据确认已被替代：把 Part A 与 Part B 的教程、示例和默认方式更新到当前知识；Change Log 留简短迁移说明。
- 新旧方案都正确：在“当前选择”写清适用条件与有依据的默认推荐，不因发布时间归档旧方案。
- 用户理解错误：写入 Part C，不伪装成 legacy 技术版本。

`content_hash` 或 Source revision 改变只代表 **Source Changed**，不代表 **Knowledge Changed**。刷新后若支撑当前 claim 的含义未变，只更新 registry 的 revision / checked time 与 Concept grounding，不重写 Note，也不追加噪声 Change Log；只有证据确认知识含义变化时，才最小更新受影响 Section。无法判断时保持 canonical Note 原样，把 Concept 标成 `needs_refresh`。

旧知识只有存在真实维护价值、用户现有旧项目仍依赖、版本差异有重要工程/面试价值，或用户明确要求时，才进入：

```text
topics/<topic-id>/notes/_archive/<concept-id>/<descriptive-legacy-name>.md
```

主 Note 只保留当前教程和简短链接；archive 必须链接回主 Note，不参与默认 Review，也不得成为 `state.note_path`。没有长期价值的过时内容不为“什么都不丢”自动归档。

过时判定必须由当前 Scope 的官方 API / Reference、Docs、Release Notes / Migration Guide 或官方 Example 支撑。模型记忆、社区帖子、文件 mtime 或“新版通常更好”不能单独触发替换。Sources 保存真正支撑当前结论的链接与 `learning_data.py time` 返回的真实核验日期。

## V0.6.4.2 及更早 Note 的 Lazy Narrative Upgrade

迁移只升级机器 schema，创建缺失的 Source Registry，并按旧版本既有规则保留 grounding 状态；绝不联网、猜测 Source ID、改写旧 Note、删除旧 Prototype，或把旧摘要/长 Tutorial 自动重排。已有 Note 与 durable artifact 在 migration 后必须保持原字节；旧 Note 没有 Adaptive Artifact / Progressive layers 是合法的待 Lazy Upgrade 状态。

只有下次用户真正 Explain / 重新学习该 Concept，或明确说“把这个旧笔记升级成新教程格式 / refresh tutorial”时：

1. 完整读取旧 Note，保留所有仍 current 且已有证据的知识、Sources、Change Log、用户章节和真实 Personal Evidence。
2. 不增加旧 Note 没有证据支持的新知识；普通 Explain 只加入本轮实际形成并已核验的内容。
3. 只重写本轮受影响部分：以自然问题入口、Learning Bridge（有 evidence 时）、一个认知变化、最小载体、结果和自然 Stop Point组织；Summary、Quick Review、Interview 与 Advanced 后置，Part C Session Summary 和空系统章节去除。
4. 只有在目标章节写入成功且原章节正文哈希仍一致时，才移动或删除已知旧章节；未知章节和用户自定义章节原样保留。
5. 若无法确定某段的层级或证据状态，保留原段并报告冲突，不静默删除或重写整篇文件。

## Section-aware Merge 与并发

每次修改 Note 前必须读取完整目标文件，并使用章节级更新；不得用大段模糊字符串 Edit 或根据模板重建整文件。

共享脚本提供确定性流程：

```text
python shared/scripts/learning_data.py inspect-markdown \
  --learn-root <path-to-.learn> \
  --path topics/<topic>/notes/<concept>.md

python shared/scripts/learning_data.py merge-markdown \
  --learn-root <path-to-.learn> \
  --path topics/<topic>/notes/<concept>.md \
  --updates-file <section-updates.json>
```

最小更新规格示例：

```json
{
  "document_title": "Decorator",
  "sections": [
    {
      "path": [
        {"level": 1, "title": "Decorator 为什么能给对象增加行为"},
        {"level": 2, "title": "为什么直接修改原类不够"}
      ],
      "mode": "replace",
      "expected_sha256": "<inspect 返回的正文 hash；新章节为 null>",
      "content": "<本轮真实形成的教材化内容>"
    }
  ]
}
```

更新规格用完整自然 heading path（例如 `# Decorator 为什么能给对象增加行为 > ## 为什么直接修改原类不够`）和读取时得到的 `body_sha256`。脚本只替换指定 Section：

- 未知章节、用户手写章节、未命中的代码块和不相关 Part 原样保留；
- 文件并发变化但目标 Section 未变时，重新读取并安全 rebase；
- 同一目标 Section 已变化时明确报冲突，停止写入；
- `append_unique` 用于 Sources、Change Log 或个人证据的去重追加；
- `remove` 只用于已校验哈希、没有子章节且内容已安全迁移的旧章节。

若运行环境无法使用脚本，必须执行等价的“完整读取 → 按精确 heading 边界更新 → 写前复查目标 Section → 原子写入 → 再读取验证”。无法安全合并时宁可保留旧内容并报告冲突。

## 各 Skill 的写入边界

- `learn-start`：不为地图批量建 Note。
- `learn-explain`：Sources 首先服务用户可见教学；Dialogue Core 与 Conversation Sufficiency / Cognitive Parity 通过后才一次性提炼 learner-facing Tutorial。复用本轮有效叙事，不重新研究，不新增 Core；写入后验证 `[Sxxx]` 与 anchors，只有成功验证的 Source IDs 才能把 Concept 标为 `verified`。
- `learn-practice`：只更新 Part A 的实际使用/错误要点和 Part C 的踩坑、证据、代码；只有真实练习形成可复用教学补充时才最小更新 Part B。Source 只核验 API/参数/行为定义，不能代替真实运行证据。
- `learn-review`：默认从已通过 grounding 门禁的 Part A + state + evidence 出题；Part B 用于答不上后的重新学习建议，不把所有细节都考一遍。评估后只把新暴露的真实误解写入 Part C。
- `learn-hub`：只定位主 Note；重新学习默认从第一个 learner-facing 问题开始，已经学会后的复习再看 Quick Review；不改正文。

所有 Core 教学先在 Dialogue 中完成，再在阶段收尾至多一次更新 Note。Teach First. Persist What Was Actually Taught.
