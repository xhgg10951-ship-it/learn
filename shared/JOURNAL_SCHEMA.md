# V0.6.4.4.1-alpha Weekly Learning Journal 协议

## 角色与位置

Weekly Journal 是跨 Topic 的时间总结辅助层：

```text
<learn-root>/journals/<ISO-year>/W<ISO-week>.md
```

例如 `journals/2026/W35.md`。路径、周数与更新时间必须来自：

```text
python shared/scripts/learning_data.py time
```

使用 ISO week-year，不能由模型根据提示词、聊天日期或文件名猜测。一个自然周全局只有一个主周报；同周 Python、Java、LangGraph、English 都聚合到同一文件。

Journal 回答：

> 这周学了什么？哪些理解真正进展？哪些仍薄弱？下阶段优先做什么？

它不回答“某个 Concept 是什么”。Concept 正文留在 `topics/<topic>/notes/`，Weekly 只做压缩总结与相对链接。Journal 不是 state 或 index，不承担权威掌握状态、调度或 active Topic。

## 默认 Weekly First

V0.6.4 继续不默认创建 Daily Note，不创建 `YYYY-MM-DD.md`，也不在 Topic 根目录创建 `STUDY-LOG.md`、`WEEKLY-*.md`。Daily mode 留作以后用户明确请求时再设计；本版不新增 `learn-journal` Skill。

Weekly 只由 `learn-hub` 聚合，触发方式：

1. 用户明确请求“总结本周”“生成/更新学习周报”；或
2. Hub 发现当前周已经有多个 Topic 或多个实质 evidence，可简洁推荐一次，等待用户决定。

不得在每次 Explain / Practice / Review 结束后自动重写周报。一次 ephemeral Teaching Example 的临时路径也不构成新的 Journal 记录类型；只有已经进入 Note / Practice / Review 的真实学习证据才按原规则聚合。Hub 在同一次展示中最多推荐一次；用户未同意时不写文件。

## 推荐结构

只写有真实证据的章节：

```markdown
# 2026 W35 Learning Review

## 更新信息

- Updated: <真实时间>

## 本周学习概览

### Python
- 学习：
  - [闭包](../../topics/python/notes/closure.md)
  - [装饰器](../../topics/python/notes/decorator.md)

### LangGraph
- 学习：
  - [Checkpointer](../../topics/langgraph/notes/checkpointer.md)

## 本周新建立的关键理解

## 本周实际 Practice

## 本周重要错误 / 误解

## 当前仍薄弱

## 本周 Review 情况

## 当前到期 / 近期需要复习

## 下阶段建议
```

没有真实内容的章节省略，不写“暂无”。同一 Concept 同周只保留一个清晰链接；不得复制 Part A、Part B、原始 Review 答案、运行日志或完整代码。

## 证据与链接

Hub 生成时只读取必要数据：

- `index.json`：Topic 列表，不把 Concept 复制进 index；
- 各 Topic `state.json`：本周真实 completed deep dive、Practice / Review 轻量记录、weak area、schedule 与路径；
- 实际存在的 Note、Practice、Review 文件及其与本周相关的最小内容；
- 现有 Weekly：用于 Living Update 与保留用户内容。

时间过滤以 evidence 中由 helper 生成的真实时间/日期为准。仅仅 active、访问或状态措辞变化不算学习进展。无法证明发生在本周的旧记录不伪装成本周内容。

从 `journals/<year>/Wxx.md` 到 Topic 的链接使用：

```text
../../topics/<topic-id>/notes/<concept-id>.md
../../topics/<topic-id>/practice/<evidence>
../../topics/<topic-id>/reviews/<evidence>
```

所有链接必须仍在同一 `.learn/` 内且目标真实存在。

## Living Update 与写入安全

同一周更新同一个文件，不创建 `W35-2.md`、日期副本或 Topic 周报。写入前完整读取现有 Weekly，并用 `inspect-markdown` / `merge-markdown` 按 Section 合并：

- 新 Topic 只加入“本周学习概览”的对应子章节；
- 新证据去重追加到对应 Section；
- 用户手写、未知章节和不相关周报内容不丢；
- 同一目标 Section 并发变化时停止并报告冲突；
- “更新信息” Section 中的 `$LEARN_ISO_NOW` 由 `merge-markdown` 在提交时替换成真实系统时间；模型不手写该值。

周报生成属于 Hub 基础设施聚合，不教学、不出题、不改变 state、schedule 或 index。若只更新 Journal，不得顺便触碰 Topic `updated_at`。

## Legacy Topic 日志兼容

迁移发现以下文件时：

```text
topics/<topic>/STUDY-LOG.md
topics/<topic>/WEEKLY-*.md
```

先把原文件纳入 migration backup，再按来源 Topic 和原文件名移动到：

```text
journals/legacy/<topic>/<original-name>.md
```

目标重名时使用内容 hash 后缀，绝不覆盖。迁移只搬运原文，不把 legacy 内容猜测性合并进当前周报；文件在迁移期间变化或无法安全移动时保留原位并明确警告。`validate` 对仍位于 Topic 根目录的 legacy 日志给出 warning，而不删除数据。
