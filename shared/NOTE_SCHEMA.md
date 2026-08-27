# V0.6.4-alpha Persistent Concept Note 协议

## 角色与位置

一个 Concept 永久维护一个主 Note：

```text
<learn-root>/topics/<topic-id>/notes/<concept-id>.md
```

文件名使用 `state.json.concepts[].id`。显示名称变化不改变稳定 ID；同一 Concept 后续 Explain、Practice、Review 都更新同一文件，不创建 `-2`、`-session` 或日期版主 Note。`state.note_path` 只在文件真实存在后记录相对 `.learn/` 的路径，并且永远指向主 Note，不得指向 `_archive/`。

主 Note 是人类可读的 **Canonical Current Knowledge**，同时承担三种互不混淆的阅读任务。它是基于证据形成的 synthesis，不是原始证据仓库；证据身份、位置与 freshness 由当前 Topic 的 `sources/registry.json` 管理：

```text
Part A — Quick Review       → 已经学会后，约 3 分钟恢复核心模型
Part B — Detailed Learning  → Tutorial Artifact；忘记较多后仅靠文档重新学懂
Part C — Personal Evidence  → 回看自己的误解、踩坑与实践证据
```

它不是第二份进度事实源，不得维护权威的 `learning_status`、`confidence`、`next_action` 或 `next_review_on`；这些机器状态只在 `state.json`。

## 推荐结构

只创建有真实内容的章节，不要求每篇 Note 填满模板：

```markdown
# <Concept Name>

# Part A — 快速复习

## 一句话理解

## 为什么存在

## 在系统中的位置

## 核心机制

## 必须记住

## 当前选择

## 常见错误

## 项目 / 实际使用

## 面试表达

# Part B — 详细学习

## 学习这个概念前需要知道什么

## 问题从哪里来

## 从零建立这个概念

## 分步骤理解

## 完整示例

## 示例运行过程 / 结果解释

## 如何阅读这个代码

## 常见错误与反例

## 与相邻知识的关系

## 实际项目中怎么使用

# Part C — 我的学习证据

## 我的重要误解

## 实际踩坑

## Practice Evidence

## 相关代码

## Related Concepts

## Sources

## Change Log
```

禁止为了模板完整生成“暂无”“暂未涉及”、空章节或模型猜测内容。没有真实内容的章节直接省略；以后有证据时再加入。`当前选择`、`Sources`、`Change Log` 也只在确有条件分支、来源核验或知识变化时出现。

## Source 引用与支持边界

涉及可核验事实的 Part A / Part B 必须遵循 [Source Grounding Contract](SOURCE_GROUNDING.md) 与 [Source Registry 协议](SOURCE_SCHEMA.md)。引用使用当前 Topic 内稳定 Source ID，优先放在真正受支持的 Section 或关键 claim 旁：

```markdown
Checkpointer 在每个 super-step 保存 checkpoint。[S001]

Sources: [S001][S002]
```

唯一 `## Sources` Section 记录 ID、标题、定位、registry 派生的 verified time、支持范围和可选短 evidence anchor。URL、authority、hash 与状态的权威值仍在 registry；Note 不维护第二份 Source 事实源。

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

Part A 面向“我学过，只想快速恢复”。它必须短、高信息密度、可扫读，强调结论、核心关系、必须记住的边界、当前选择与高频错误。它可以包含一个极短示例，但不得变成长教程。

Review 默认从 Part A、`state.json` 和真实 Practice / Review evidence 形成核心考察范围。Part A 不得复制 state 的掌握状态或复习日期。

## Part B — Detailed Learning

Part B 面向“我已经忘了，需要重新学懂”。V0.6.4 正式把它定义为 **Tutorial Artifact**，不是“比摘要长一点”。它必须保存本轮真实有效的教学路径，而不只是抽象定义。适用时应形成以下链路：

```text
为什么出现
↓
当前读者需要哪些最低前置
↓
原来的问题是什么；没有它会怎样
↓
它用什么机制解决
↓
最小而完整的例子
↓
一步一步发生了什么
↓
运行结果或真实结果如何解释
↓
代码按什么顺序阅读；每一步的数据从哪里来、到哪里去
↓
常见错误与反例
↓
与相邻知识如何连接
↓
实际场景如何使用
```

不是每篇都机械创建全部标题，但最终必须形成因果链 + 示例 + 过程 + 边界。`quick` 可以很短；`interview` 应系统覆盖 Scope 内的机制、例子、项目与表达；`deep` 应保留 Scope 内必要的底层、边界、Debug 或权衡。**Depth 表示解释层次，不表示凑字数**；不得为了 deep 生成百科全书，也不得越过 Explain Scope。

代码 Concept 必须明确“如何阅读”：先看哪个定义，再看输入输出，再看连接/调用，最后怎样对照真实结果。Prototype 已实际运行时，Part B 保存必要 Input / Output，并解释每一步为什么得到该输出；只写“运行成功”不满足 Tutorial Grade。

### 有效解释路径提炼

如果本轮经历：解释 A 没帮助 → 解释 B 仍有缺口 → 例子 C 后用户理解，收尾时不复制 A/B/C 的聊天序列。应判断真正起作用的模型与例子，去掉重复和聊天语气，保存“有效解释 B 的必要部分 + 例子 C + 推导连接”。

原则是：

> 保留教学信息密度，不保留聊天形态。

禁止把 `用户：… / AI：…` 全文、礼貌往返、反复提问或未采用的冗余解释直接复制进 Note。可以保留推导、类比、对照、代码、运行结果和错误解释，但必须整理成可独立阅读的教材化正文。

## Tutorial Quality Gate

写完 Part B 后执行人工判据：

> 如果用户两周后忘了聊天，只靠这篇 Note，能否从本轮实际前置水平重新学懂 Scope？

人工检查适用内容是否包含：原问题、因果、最小例子、分步骤、真实结果、代码阅读顺序、至少一个实际错误/反例、前后关系。若答案是否定的，优先复用本轮已核验内容补足前置、因果、例子、过程或反例；不得重新做第二轮完整 Source Research / Explain，也不得扩张 Scope。明显不满足时，state 可写 `tutorial_quality.status: incomplete` 与缺失项，但不能追加完整 deep dive 或声称 Tutorial complete。

## Part C — Personal Evidence

Part C 只保存用户真实发生的个人证据：重要误解及纠正、实际踩坑、可复现 Practice 结论、相对 evidence 路径和相关代码位置。不得推测用户“可能会错什么”。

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

## V0.6.2 及更早 Note 的渐进升级

迁移只升级机器 schema，创建空 Source Registry 并把旧 Concept 标为 `unverified`；绝不联网、猜测 Source ID、改写旧 Note 或把旧摘要自动扩写成虚假的 Detailed Learning。旧 Note 没有 Part B 或 citation 是合法的待 Lazy Grounding 状态。

下次用户真正 Explain 该 Concept 时：

1. 完整读取旧 Note；旧的一句话、机制、项目和面试章节可作为 Part A 的已有内容证据。
2. 只把本轮实际形成的有效教学路径写入 Part B。
3. 只有在已读取原章节、目标章节写入成功且原章节正文哈希仍一致时，才移动已知旧章节；未知章节和用户自定义章节原样保留。
4. 若无法确定某段应归入哪里，保留原段并报告冲突，不静默删除或重写整篇文件。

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
        {"level": 1, "title": "Part B — 详细学习"},
        {"level": 2, "title": "完整示例"}
      ],
      "mode": "replace",
      "expected_sha256": "<inspect 返回的正文 hash；新章节为 null>",
      "content": "<本轮真实形成的教材化内容>"
    }
  ]
}
```

更新规格用完整 heading path（例如 `# Part B — 详细学习 > ## 完整示例`）和读取时得到的 `body_sha256`。脚本只替换指定 Section：

- 未知章节、用户手写章节、未命中的代码块和不相关 Part 原样保留；
- 文件并发变化但目标 Section 未变时，重新读取并安全 rebase；
- 同一目标 Section 已变化时明确报冲突，停止写入；
- `append_unique` 用于 Sources、Change Log 或个人证据的去重追加；
- `remove` 只用于已校验哈希、没有子章节且内容已安全迁移的旧章节。

若运行环境无法使用脚本，必须执行等价的“完整读取 → 按精确 heading 边界更新 → 写前复查目标 Section → 原子写入 → 再读取验证”。无法安全合并时宁可保留旧内容并报告冲突。

## 各 Skill 的写入边界

- `learn-start`：不为地图批量建 Note。
- `learn-explain`：写入前定向检索 current Sources；教学与 Scope 完成后一次性提炼 Part A + Part B，真实误解才进入 Part C。复用本轮解释，不重新研究或重新讲一遍；写入后验证 `[Sxxx]` 与 anchors，只有成功验证的 Source IDs 才能把 Concept 标为 `verified`。
- `learn-practice`：只更新 Part A 的实际使用/错误要点和 Part C 的踩坑、证据、代码；只有真实练习形成可复用教学补充时才最小更新 Part B。Source 只核验 API/参数/行为定义，不能代替真实运行证据。
- `learn-review`：默认从已通过 grounding 门禁的 Part A + state + evidence 出题；Part B 用于答不上后的重新学习建议，不把所有细节都考一遍。评估后只把新暴露的真实误解写入 Part C。
- `learn-hub`：只定位主 Note，并告诉用户先看 Part A、不懂再看 Part B；不改正文。

所有教学先完成，再在阶段收尾至多一次更新 Note。Learning First, Persistence After。
