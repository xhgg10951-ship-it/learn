# V0.6.1-alpha 全局 Topic 索引协议

## 角色与边界

整个可搬迁学习包只有一个 Topic 级索引：

```text
<learn-root>/index.json
```

其中 `<learn-root>` 是实际发现到的 `.learn/`。`index.json` 只回答“有哪些 Topic、当前激活哪个、最近访问哪个、Topic 在哪里”。Concept、Overview 路径、进度、复习调度和下一动作仍属于各 Topic；不得把它们复制到全局索引。

所有路径都相对 `.learn/`，统一使用 `/` 分隔。不得写入聊天 ID、原工作目录的绝对路径或依赖模型记忆的隐式定位信息。

## `.learn` Discovery

按以下顺序寻找，找到第一个即停止：

1. 用户本轮明确给出的 `.learn` 路径，或包含 `.learn/` 的目录；
2. 当前工作目录下的 `.learn/`；
3. 从当前目录向父目录逐层寻找，默认最多 8 层，并在文件系统根停止。

若仍未找到，说明限制并请用户给出路径；不要扫描整块磁盘，也不要假设存在系统级 registry。V0.6.1 不创建 home-level registry。复制 `.learn/` 到新工作目录后可自动发现；若 `.learn/` 位于完全无关的目录，必须显式提供路径。

共享辅助脚本提供同一规则。Skill 执行时必须从自身 `SKILL.md` 位置解析 `../../../shared/scripts/learning_data.py` 的真实位置，不假设它位于当前工作目录；以下简写只适用于本发行包根目录：

```text
python shared/scripts/learning_data.py discover
python shared/scripts/learning_data.py discover --learn-root <path-to-.learn>
```

## 参考结构

```json
{
  "schema_version": "0.6.1-alpha",
  "active_topic": "langgraph",
  "created_at": "2026-08-25T10:00:00+08:00",
  "updated_at": "2026-08-25T14:30:00+08:00",
  "topics": [
    {
      "id": "langgraph",
      "name": "LangGraph",
      "category": "ai",
      "status": "active",
      "created_at": "2026-08-25T10:00:00+08:00",
      "updated_at": "2026-08-25T14:30:00+08:00",
      "last_accessed_at": "2026-08-25T14:30:00+08:00",
      "relative_path": "topics/langgraph"
    }
  ]
}
```

`created_at`、`updated_at` 和 `last_accessed_at` 必须来自执行环境的真实时间并包含时区偏移。不得根据示例、文件名或对话内容伪造时间。

## 字段与枚举

- `active_topic`：当前激活 Topic 的稳定 ID；没有 Topic 时为 `null`。
- `topics[].id`：与 Topic `state.json.slug` 相同的稳定 kebab-case ID。
- `category`：优先使用 `programming / ai / database / language / math / other`。确有需要时可以使用稳定的自定义粗粒度值，但不要建立多层分类树。
- `status`：`active / paused / completed / archived`。
- `updated_at`：镜像该 Topic `state.json.updated_at`，表示学习数据最后变化时间。
- `last_accessed_at`：Hub 激活或恢复该 Topic 的真实时间，用于“最近访问”。
- `relative_path`：固定指向 `topics/<topic-id>`，不得逃逸 `.learn/`。

同一时刻最多一个条目为 `active`，并且必须与 `active_topic` 一致。切换 Topic 时，原 `active` 条目变为 `paused`（若它不是 `completed/archived`），目标条目变为 `active`。

## 创建、同步与修复

- `learn-start` 成功初始化 Topic 后，把它注册并激活；创建目录、Topic state 和 index 是同一阶段收尾的一部分。
- `learn-hub` 发现 `topics/*/state.json` 存在但索引缺项时，可结构化补入；不得删除未知条目或未知字段。
- Topic state 更新后，只同步该条目的 `name/category/updated_at`，并更新 index 顶层 `updated_at`。
- 只切换 Topic 时，不改 Topic state 的 `updated_at`；只更新 index 的激活状态与 `last_accessed_at`。
- 更新前解析完整 JSON，更新后再次解析。使用原子替换或等价的结构化写入，不做字符串替换。

可用辅助命令：

```text
python shared/scripts/learning_data.py sync-index --learn-root <path-to-.learn>
python shared/scripts/learning_data.py sync-index --learn-root <path-to-.learn> --activate langgraph
```

## Hub 最小读取模型

Hub 先读 index，再只读需要展示或恢复的 Topic state：

```text
index.json
├── active_topic → state.current_mode + state.next_action
├── topics[] → Topic 列表、分类、状态、最近时间
└── topics[].relative_path/state.json → 到期数量与必要摘要
```

只有本轮实际恢复或激活的 Topic 已完成 Survey 且缺少 Overview 时，Hub 才按 [OVERVIEW_SCHEMA.md](OVERVIEW_SCHEMA.md) 额外读取该 Topic 的最小持久证据做一次 Lazy Backfill；普通 Topic 列表仍不读取 Notes，也不为全部历史 Topic 批量补写。

未来 UI 可以用同一模型渲染 Topic 导航，而无需把 Topic state 或 Note 复制进 index。
