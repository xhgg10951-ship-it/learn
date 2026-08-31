# V0.6.5-alpha 全局 Topic 索引与 Learning Home 协议

## 角色与边界

整个可搬迁学习包只有一个 Topic 级索引：

```text
<learn-root>/index.json
```

其中 `<learn-root>` 是实际发现到的 `.learn/`。`index.json` 只回答“有哪些 Topic、当前激活哪个、最近访问哪个、Topic 在哪里”。Concept、Overview 路径、进度、复习调度和下一动作仍属于各 Topic；不得把它们复制到全局索引。

所有路径都相对 `.learn/`，统一使用 `/` 分隔。不得写入聊天 ID、conversation ID、transcript、原工作目录绝对路径或依赖模型记忆的隐式定位信息。V0.6.4.4 也不在 index 增加 teaching surface、artifact strategy、lesson schema、ephemeral path 或 resource dashboard 字段；教学载体、Surface 与 Main Question 的轻量 hint 只属于人类可读 Learning Path。

## `.learn` Discovery

按以下顺序寻找，找到第一个即停止：

1. 用户本轮明确给出的 `.learn` 路径，或包含 `.learn/` 的目录；
2. 当前工作目录下的 `.learn/`；
3. 从当前目录向父目录逐层寻找，默认最多 8 层，并在文件系统根停止。
4. `LEARN_HOME` 指向的 `.learn/` 或包含它的 Personal Repository root；
5. 平台机器配置中唯一的 `learn_home` 路径。

显式路径、project-local `.learn` 与 bounded parent 始终覆盖 global Learning Home。若仍未找到，说明限制并要求显式初始化 Personal Learning Home；不要扫描整块磁盘，也不得在当前每个项目静默创建另一份长期 `.learn`。机器配置只保存路径，不保存任何学习状态。完整规则见 [PERSONAL_REPOSITORY.md](PERSONAL_REPOSITORY.md)。

共享辅助脚本提供同一规则。Skill 执行时必须从自身 `SKILL.md` 位置解析 `../../../shared/scripts/learning_data.py` 的真实位置，不假设它位于当前工作目录；以下简写只适用于本发行包根目录：

```text
python shared/scripts/learning_data.py discover
python shared/scripts/learning_data.py discover --learn-root <path-to-.learn>
```

## 参考结构

```json
{
  "schema_version": "0.6.5-alpha",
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

`created_at`、`updated_at` 和 `last_accessed_at` 必须来自 `learning_data.py time` / `commit-json` 的真实系统时间并包含时区偏移。不得接受提示词、示例、文件名或对话内容提供的时间。

## 字段与枚举

- `active_topic`：最近由用户激活、供 Hub 默认恢复的 Topic 稳定 ID；没有 Topic 时为 `null`。它是全局导航状态，不是任何正在执行会话的私有目标。
- `topics[].id`：与 Topic `state.json.slug` 相同的稳定 kebab-case ID。
- `category`：优先使用 `programming / ai / database / language / math / other`。确有需要时可以使用稳定的自定义粗粒度值，但不要建立多层分类树。
- `status`：`active / paused / completed / archived`。
- `updated_at`：镜像该 Topic `state.json.updated_at`，表示学习数据最后变化时间。
- `last_accessed_at`：Hub 激活或恢复该 Topic 的真实时间，用于“最近访问”。
- `relative_path`：固定指向 `topics/<topic-id>`，不得逃逸 `.learn/`。

同一时刻最多一个条目为 `active`，并且必须与 `active_topic` 一致。切换 Topic 时，原 `active` 条目变为 `paused`（若它不是 `completed/archived`），目标条目变为 `active`。

## Session Target 与 active_topic

每个 Skill 在入口解析一次目标 Topic：用户明确指定 Topic 时优先；否则使用入口时读取到的 `active_topic`。将结果记为本轮稳定的 `session target topic ID`，之后所有 state、Note、Overview、Practice、Review 写入都使用它。

另一会话随后切换 `active_topic`，只改变“最近激活”导航，不得使正在执行的 Skill 中途转写另一个 Topic。若用户在同一请求中明确改目标，结束当前阶段并以新的入口重新锁定；不引入聊天 ID 持久化。

## 创建、同步与修复

- `learn-start` 成功初始化 Topic 后，把它注册并激活；创建目录、Topic state 和 index 是同一阶段收尾的一部分。
- `learn-hub` 发现 `topics/*/state.json` 存在但索引缺项时，可结构化补入；不得删除未知条目或未知字段。
- Topic state 更新后，只同步该条目的 `name/category/updated_at`，并更新 index 顶层 `updated_at`。
- 只切换 Topic 时，不改 Topic state 的 `updated_at`；只更新 index 的激活状态与 `last_accessed_at`。
- 更新前解析完整 JSON，并记录 SHA-256 content revision；写入使用 `learning_data.py sync-index` 或 `commit-json`。写前版本变化时重新读取和合并，目标字段冲突时明确停止；不得字符串替换或静默覆盖。

可用辅助命令：

```text
python shared/scripts/learning_data.py sync-index --learn-root <path-to-.learn>
python shared/scripts/learning_data.py sync-index --learn-root <path-to-.learn> --activate langgraph
```

`sync-index` 会在短暂竞争时重新读取 state 与 index，保留未知 Topic/字段；同一时刻最终仍只有一个最近激活 Topic。Skill 不直接手写 index 时间戳。

## Hub 最小读取模型

Hub 先读 index，再只读需要展示或恢复的 Topic state 与对应 Source Registry metadata：

```text
index.json
├── active_topic → state.current_mode + state.next_action
├── topics[] → Topic 列表、分类、状态、最近时间
├── topics[].relative_path/state.json → 到期数量与必要摘要
└── topics[].relative_path/sources/registry.json → Source 状态的轻量计数
```

只有本轮实际恢复或激活的 Topic 已完成 Survey 且缺少 Overview 时，Hub 才按 [OVERVIEW_SCHEMA.md](OVERVIEW_SCHEMA.md) 额外读取该 Topic 的最小持久证据做一次 Lazy Backfill；普通 Topic 列表仍不读取 Notes 或 Source 正文，也不为全部历史 Topic 批量补写。

未来 UI 可以用同一模型渲染 Topic 导航，而无需把 Topic state 或 Note 复制进 index。
