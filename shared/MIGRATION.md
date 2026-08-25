# V0.5-alpha / V0.6-alpha → V0.6.1-alpha 迁移协议

## 目标

迁移必须保留已有 Topic、Prototype、Practice、Review、Concept Notes、`important_errors` 和所有未知字段。它只升级机器可读 schema 与 Overview 路径槽位，不要求重新学习、不重建 Topic，也不在迁移时生成大量不可靠 Overview。

V0.6.1 选择升级机器 schema，而不是让发行版本与数据版本长期分叉。唯一新增业务字段是 Topic 顶层可空的 `overview_path`；显式版本使未来读写方能区分“尚待 Lazy Backfill”与未知格式。

## 标准入口

所有 Skill 在首次读写发现到的 `.learn/` 时先检查版本。发现任一 `0.5-alpha` / `0.6-alpha` Topic、旧版本 index 或缺失 `index.json` 时，优先运行结构化迁移辅助脚本。Skill 从自身位置解析 `../../../shared/scripts/learning_data.py`，不得假设 Skills 与 `.learn` 位于同一工作目录；以下简写适用于本发行包根目录：

```text
python shared/scripts/learning_data.py migrate --learn-root <path-to-.learn>
```

脚本只依赖 Python 标准库。若环境没有 Python，Skill 必须按本协议执行等价的“完整解析 → 备份 → 内存结构化修改 → 原子写入 → 再解析验证”，不得改用字符串替换。

## 安全顺序

1. 发现并解析全部 `topics/*/state.json` 与现有 `index.json`；任何 JSON 损坏或未知 schema 先停止，不做部分迁移。
2. 在内存中计算所有迁移结果，尚不覆盖源文件。
3. 仅在确有变化时，把迁移前 JSON 复制到：

   ```text
   .learn/backups/migration-to-0.6.1-<real-timestamp>/
   ```

4. 为每个需要变化的 Topic 原子写入新 state，写后重新解析。
5. 创建或升级 `index.json`，写后重新解析。
6. 执行一致性验证；报告备份路径、迁移 Topic 和任何警告。

迁移不移动或改写 `OVERVIEW.md`、`notes/`、`prototype/`、`practice/`、`reviews/` 的正文文件。

## 0.6-alpha → 0.6.1-alpha 字段映射

### Topic state

- `schema_version`：`0.6-alpha` → `0.6.1-alpha`。
- `overview_path`：若本 Topic 已存在真实 `OVERVIEW.md`，写入 `topics/<slug>/OVERVIEW.md`；否则初始化为 `null`。
- 不根据 state 自动生成 Overview。已完成 Survey 的历史 Topic 在下一次 Hub/Start 恢复、Explain 或用户明确要求时，按 [OVERVIEW_SCHEMA.md](OVERVIEW_SCHEMA.md) Lazy Backfill。
- 其他字段和未知字段原样保留。
- `updated_at`：仅在 state 实际升级时使用执行环境的真实、带时区时间。

### Concept 与 evidence

- 现有 `note_path`、`review_schedule`、`important_errors`、Practice / Review record 原样保留；只规范化已知的旧绝对 `.learn` 路径。
- 不扫描、重写或归档任何 Note；Current Knowledge / Archive Policy 从以后相关 Concept 的 Lazy Refresh 开始生效。
- 不创建 `knowledge_freshness` 或伪精确分数。

### Global index

- `schema_version`：`0.6-alpha` → `0.6.1-alpha`。
- 保留 Topic 条目与未知字段，只按真实 state 同步 Topic 级元数据。
- 不把 `overview_path`、Concept 或 archive 信息复制进 index。

## 0.5-alpha → 0.6.1-alpha 字段映射

0.5 数据一次迁移到当前 schema，同时保留 V0.6 已验证的兼容逻辑：

### Topic state

- `schema_version`：`0.5-alpha` → `0.6.1-alpha`。
- `category`：保留已有值；缺失时使用中性的 `other`。
- `target.context`：若缺失且旧 `target.project_context` 存在，复制其值作为兼容上下文；旧字段继续保留。
- `pending_review`：缺失时初始化为 `null`。
- `overview_path`：按上面的真实文件检测设置，否则为 `null`；绝不在迁移中生成正文。
- `updated_at`：仅在迁移实际写入时使用执行环境的真实、带时区时间。
- 原有 `target`、`survey`、`concepts`、`deferred_topics`、`completed_deep_dives`、`weak_areas`、`review_records`、`next_action` 原样保留。
- 已知 Prototype、Practice、Review 与 Note 路径若以 `.learn/` 或旧绝对 `.learn` 路径开头，规范化为相对 `.learn/` 的路径；目标文件内容不改。

### Concept

- 保留全部旧字段，不删除用户未知字段。
- 把旧 `project_value / interview_value / dependency_value` 分别兼容写入：

  ```json
  "value_signals": {
    "project": "high",
    "interview": "high",
    "dependency": "high"
  }
  ```

  已存在的同名 `value_signals` 优先，不覆盖；旧字段继续保留。
- `note_path` 初始化为 `null`，除非已有真实 Note 路径。
- `important_errors` 原列表完整保留；不得用新数组覆盖。
- 对确实值得长期记忆的旧 Concept 初始化 `review_schedule`：已深入、处于 `working/weak/strong`、有重要错误，或已接触的 HIGH Concept可进入；`low/defer/unseen/deferred` 不进入。
- 进入调度但从未 Review 的 Concept 以迁移次日为首次到期日；有真实 `last_review` 时以该日期加 1 天初始化。迁移不把阅读伪装成 Review 结果。

### Global index

- 从真实 Topic state 建立 Topic 级条目，不复制 Concept 或 Overview 内容。
- 若没有旧 active 信息，选择 `updated_at` 最新的 Topic 为 active；其他 Topic 为 paused。
- 所有 `relative_path` 使用 `topics/<slug>`。
- 保留已有 index 与 Topic entry 的未知字段。

## Lazy Backfill 不属于迁移

迁移完成而 `overview_path: null` 是合法状态，不是数据丢失。只有后续进入实际 Topic、且 Survey 已完成时才基于当前持久证据写一次最小 Overview。没有证据的内容不写，不从旧聊天或模型记忆补齐。

如果迁移前已经存在正确位置的 `topics/<slug>/OVERVIEW.md`，迁移只登记其相对路径，不改写文件。

## 可重复性与恢复

- 所有 Topic 与 index 已是合法 `0.6.1-alpha` 且不需同步时，再运行返回 `changed: false`，不创建新备份、不刷新时间戳。
- 未知 schema（例如未来版本）必须停止，不能降级或猜测。
- 迁移失败时，原 JSON 备份可逐文件复制回原位置；知识文档、Prototype、Practice、Review 从未被修改。
- `backups/` 保存迁移前原文，可能包含旧绝对路径；运行时发现、Hub、due 与未来 UI 都不得把备份当作 active state。
- 迁移后运行：

  ```text
  python shared/scripts/learning_data.py validate --learn-root <path-to-.learn>
  ```

  `overview_path: null` 可以产生 Lazy Backfill 提示，但不是验证错误。只有验证无 error 才继续教学或复习。
