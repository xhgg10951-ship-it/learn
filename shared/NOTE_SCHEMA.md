# V0.6.1-alpha Persistent Concept Note 协议

## 角色与位置

一个 Concept 永久维护一个主要 Note：

```text
<learn-root>/topics/<topic-id>/notes/<concept-id>.md
```

文件名使用 `state.json.concepts[].id`，显示名称变化时不改稳定 ID。Topic state 的 `note_path` 只在文件实际存在后记录相对 `.learn/` 的路径，并且永远指向主 Note，不得指向 `_archive/`。

主 Note 是人类可读的 **Canonical Current Knowledge**：默认代表现在推荐、现在适用、现在应该学习和复习的知识。它不是第二份进度事实源，不得维护权威的 `learning_status`、`confidence`、`next_action` 或 `next_review_on`；这些机器状态只在 `state.json`。

## Living Note 结构

```markdown
# Concept Name

## 一句话理解

## 为什么存在

## 在当前系统中的位置

## 核心机制

## 当前选择

## 项目中的使用

## 面试表达

## 我的重要误解

## 实际踩坑 / Practice Evidence

## 相关代码

## Related Concepts

## Change Log

## Sources
```

不要求创建空章节，也不为了填满模板生成内容。`当前选择`、`Change Log` 只在确有条件差异或当前知识变化时出现。只写本轮真实产生、可复用的知识；以后新增信息时更新同一个文件，不按聊天或学习 Session 新建完整解释文件。

快速变化内容的 Sources 应保存可直接重新核验的权威标题、URL 和本次真实核验日期；不得用 Note 的 `updated_at` 或文件修改时间冒充知识核验时间。

## Current Knowledge First

长期知识库默认回答“我现在应该怎么理解和使用”，而不是在主正文中保存所有历史版本。更新分三类：

### Case A — 仍然正确，只需补充

直接更新原 Note 的相关章节，保留全部仍正确内容，不归档。例如新增一个经过验证的项目用法，不代表旧核心机制过时。

### Case B — 已过时，当前知识已替代

把主 Note 的对应章节修改为当前推荐知识，旧 API、旧架构或错误事实不得继续占据主正文核心位置。底部只保留非常简短的 `Change Log`，说明真实日期、发生了什么、当前替代方案和核验来源；不要把 Change Log 写成完整历史课程。

过时且没有长期价值的内容可以从主正文删除，不为“什么都不丢”自动创建 archive。若是用户手写内容，不静默覆盖：保留原文到有明确相对链接的 archive，或在用户未授权移动时先标明已核验的适用边界；主推荐结论仍必须清楚。

### Case C — 旧知识仍有真实价值

只有符合至少一项时才归档：

1. 旧知识不再是默认推荐，但仍有真实维护价值；
2. 用户现有旧项目仍使用它；
3. 版本差异具有重要工程或面试价值；
4. 用户明确要求保留。

归档位置固定为：

```text
topics/<topic-id>/notes/_archive/<concept-id>/<descriptive-legacy-name>.md
```

例如：

```text
notes/
├── spring-security.md
└── _archive/
    └── spring-security/
        └── spring-security-5-legacy.md
```

主 Note 只保留当前推荐知识和一条简短 Change Log，并可用相对链接指向 `_archive/spring-security/spring-security-5-legacy.md`。Archive 标题必须明确版本或适用范围，并从 archive 使用相对链接返回主 Note；不得把 archive 设为 `state.json.note_path`，也不得让默认 Review 扫描 archive。

Archive 不是垃圾桶。过时且没有上述价值的内容直接从主知识正文删除，只留一句迁移说明。

## Source Verification 门禁

不得因为模型记忆、“好像改了”、社区帖子或用户模糊印象就把长期知识判为过时。涉及快速变化的 API、版本行为、官方推荐或实现细节时，按以下优先级核验与当前 Scope 直接相关的事实：

```text
官方 API / Reference
> 官方 Docs
> 官方 Release Notes / Migration Guide
> 官方 GitHub / Examples
```

只有证据足以确认事实错误、明确弃用、版本淘汰或默认推荐方式变化时，才能替换 canonical content 或归档。Sources 必须与新结论同步更新，并记录本次真实核验日期。证据不足时保留原文，明确“待核验”并把刷新作为下一动作；不得猜测性改库。

社区资料可以帮助定位官方证据，但不能单独触发过时判定。

## 新旧都正确时

冲突不一定代表旧知识过时。两种 API、策略或模型同时有效但适用条件不同，应保留在主 Note 的 `当前选择`：

```markdown
## 当前选择

- 方案 A：适用于……
- 方案 B：适用于……
- 默认推荐：……，因为……
```

不得仅因为一个方案更新或发布时间更晚就删除、降级或归档另一个。

## 用户误解不是旧版本知识

用户以前理解错了，更新 `我的重要误解`，记录误解、纠正与真实 evidence。官方事实或推荐方式变化，才更新 canonical knowledge / Change Log / archive。不得把用户错误理解保存成 legacy 知识。

## Lazy Refresh

不自动扫描或改写一个 Topic 的全部 Notes。只在以下情况刷新相关 Note：

1. 用户再次学习或打开该 Concept；
2. 当前 Explain 对 Scope 做了 Source Check；
3. Practice 暴露与当前 Scope 直接相关的旧 API；
4. 用户明确要求刷新 Topic 或 Concept；
5. 已有权威证据明确指出当前内容过时。

刷新只处理直接相关的 Concept 与章节；不得因框架发布新版本就批量重写全库。

V0.6.1 不增加 `freshness_score`，也不把普通文件更新时间当成知识新鲜度。只有真实来源核验才在 Sources / Change Log 记录日期；未知就保持未知，不制造 `0.7821` 一类伪精确状态。

## 各 Skill 的写入边界

- `learn-start`：默认不为地图中的每个 Concept 批量建 Note，以免拖慢 Survey；只负责 Topic Overview。
- `learn-explain`：Scope 完成后创建或更新本轮实际出现的理解、机制、当前选择、项目使用、面试表达、关系与已核验来源；若发现过时，按本协议最小替换或归档。
- `learn-practice`：有真实文件与运行证据后，只更新项目使用、Practice Evidence、相关代码、重要误解；只有权威核验确认练习所用知识过时时才触发 canonical 更新。
- `learn-review`：默认只读取主 Note，不读取 `_archive/`。评估完成后只把新暴露且重要的误解压缩进主 Note；完整题目与原答留在 `reviews/`。若题目依据已被证实过时，先刷新知识，不把用户按旧知识的回答判为新的学习错误。
- `learn-hub`：只定位和展示主 Note / Overview，不改 Concept 知识正文，也不把 archive 纳入默认恢复或 due 摘要。

## 更新规则

1. 先完成本轮面向用户的教学内容，再把持久化作为阶段收尾；不要在解释中途停下来整理文档。
2. 写入前读取现有 Note，按章节最小合并，保留用户手写内容、未知章节和仍然正确的既有知识。
3. 只更新本轮有新证据的章节；相同结论合并。条件差异写入 `当前选择`，确认过时才使用替换 / Change Log / archive。
4. Practice 只记录可复现的短证据摘要和相对路径，不复制完整日志或整个代码文件。
5. Review 只记录压缩后的误解与纠正；原始回答、题目和逐题结果保留在 Review evidence 文件。
6. Sources 不得编造；过时判定后必须同步为支持当前主结论的来源。
7. Note / archive 写入成功后，再在同一次阶段收尾中更新 `state.json.note_path`、Topic `updated_at` 和 index；JSON 更新后必须重新解析。
8. 同一 Concept 始终只有一个主 Note；archive 可以有多个有意义的版本文件，但不得创建聊天级主 Note 副本。

## Evidence、Current Knowledge 与 State 分离

```text
practice/、reviews/
→ 原始或可复现证据

notes/<concept-id>.md
→ 当前应该学习和复习的 canonical knowledge

notes/_archive/<concept-id>/
→ 仅在有长期价值时保留的旧版本参考

state.json
→ 路径、状态、调度与轻量 evidence index
```

这个边界使未来 UI 可以分别渲染当前知识、历史参考、证据与掌握状态，而不会让默认复习混入旧知识。
