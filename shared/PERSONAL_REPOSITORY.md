# V0.6.5-alpha Personal Learning Repository 协议

## 生命周期与仓库边界

三个目录承担不同职责：

```text
System Repository
→ Skills、schemas、scripts、tests、docs

Personal Learning Repository
→ 一位用户长期存在的 .learn/ 事实源，默认 private

Current Work Project
→ 当前写代码、运行实验的短期工作环境
```

Personal Repository 的推荐根结构是：

```text
personal-learning/
├── .git/
├── .gitignore
├── README.md
└── .learn/
```

Git 是 `.learn` 的 versioning、transport、audit 与 recovery layer；`.learn` 仍是学习业务事实源。Git commit、branch、dirty status 或 commit count 不得写入 Topic state，也不得改变 confidence、understanding、review schedule 或 mastery。

## 实际数据路径审计

本表依据 V0.6.4.4.1 的 schema、migration 与 source helper，而不是假想目录：

| Path | 实际角色 | Git 默认 |
|---|---|---|
| `.learn/index.json` | Canonical Topic navigation | tracked |
| `.learn/topics/*/state.json` | Canonical progress / scheduling | tracked |
| `OVERVIEW.md`, `LEARNING_PATH.md`, `notes/` | Canonical relearning synthesis | tracked |
| `practice/`, `reviews/`, `journals/` | Durable user evidence / period synthesis | tracked |
| `sources/registry.json` | Canonical Source metadata | tracked |
| `sources/index.json` | Rebuildable local search cache | ignored |
| `sources/materials/` | Raw third-party/local evidence by default | local_only；只有 registry 明确 `tracked` 才可候选 |
| durable prototype / user-owned artifact | Long-lived learning result | tracked after candidate safety scan |
| `.learn/backups/` | Migration / transaction / recovery rollback data | ignored；保留在本机，不删除 |
| runtime temp, chunks, logs, compiled output, `__pycache__` | Derived / temporary | ignored |

`backups/` 不能由 Git 替代：migration 会在多文件写入前保留原 state、index、Source artifacts 与 legacy journal；recovery 也必须在覆盖前备份当前文件。它默认不进入长期 history，是为了避免重复、体积增长和可能的敏感副本。

## Learning Home discovery

固定顺序，找到第一个即停止：

1. 本轮显式 `--learn-root`；
2. 当前目录 `.learn/`；
3. 允许范围内的父目录 `.learn/`，默认最多 8 层；
4. `LEARN_HOME`；
5. 平台机器配置中的 `learn_home`。

机器配置只保存绝对 `learn_home` 路径，不保存 Topic、progress、Note、active lesson、conversation ID 或 transcript。Windows 使用 `%APPDATA%/learn/config.json`，macOS 使用 `~/Library/Application Support/learn/config.json`，Linux/Unix 使用 `$XDG_CONFIG_HOME/learn/config.json` 或 `~/.config/learn/config.json`。

没有 local `.learn` 且没有 configured Learning Home 时，发现必须失败并引导显式初始化；不得在每个当前项目静默创建第二个长期 home。Project-local `.learn` 仍是合法显式覆盖与兼容模式。

## Meaningful local snapshot

自动快照默认启用，但只在 top-level learning operation 完整持久化并通过 learning/source validation 后调用。一次 Start、Explain、Practice、Review 或真实 Knowledge Refresh 最多形成一个 commit。候选集合只能来自本次 operation 实际修改文件加必要共同 metadata；禁止 `git add .`。

```text
successful learning operation
→ validation
→ explicit candidate set
→ sync policy filter
→ candidate-only secret / size guard
→ explicit staging
→ one meaningful local commit
```

Git 不可用、author 未配置或 commit 失败时，学习内容保持成功写入；结果分成 `learning: success` 与 `snapshot: unavailable / blocked / failed / pending`。Validation 或 persistence 失败时不创建半成品 commit。Timestamp、checked_at、hash cache、format-only 或 revision-only 变化不单独形成学习 commit。

## Source sync policy

唯一允许值：

- `tracked`：本地正文允许进入 Personal Repository；只适用于有 `relative_path` 的用户拥有文件或 durable generated artifact。
- `metadata_only`：Registry metadata 进入 Git，原始正文不进入；HTTP(S) URL 默认使用此值。
- `local_only`：正文不参与 snapshot；下载 PDF、网页全文、视频、字幕、第三方课程、公司材料和 `sources/materials/` 默认使用此值。

扩展名不证明 ownership。用户自有的 Markdown / text / code 且不位于 raw materials 目录时可默认 `tracked`；明确用户选择可以覆盖默认值。Registry 永远是 canonical metadata，因此即使正文 local-only，`sources/registry.json` 仍可跟踪。

## Safety 与 remote

Secret Guard 只扫描当前 commit candidates，不扫描磁盘或整仓库。高风险文件名、private-key header、常见 token、Bearer、credential assignment 和 database credential URI 会阻止自动 commit；报告只含路径、规则和脱敏 preview。它是 best-effort guard，不是 DLP。

日常 operation 绝不 push。Push、pull、history 与 recovery 只由 `learn-hub` 在用户明确请求时编排。Pull 前检查 dirty/staged/unresolved/divergence，默认只允许 fast-forward；不自动 hard reset、ours/theirs、rebase 或 force push。Remote visibility 无法仅靠普通 Git 保证，所有 Personal Learning remote 都应由用户确认是 private。

## Recovery

优先 file-level restore，其次明确确认的 Topic restore。任何覆盖都遵循：

```text
explicit confirmation
→ backup current data
→ restore selected commit/path
→ learning + source validation
→ keep restored result or roll back from backup
```

V0.6.5-alpha 不自动整库 hard reset。Git history 回答“文件何时怎样变化”；Journal 回答“这段时间学了什么、哪里困难、下一步是什么”，两者不互相替代。

## Known limits

- 自动 commit message 不能保证永远完美；
- Secret Guard 是 best-effort，不是完整 DLP；
- 普通 Git 不能证明 remote visibility，remote credentials 也不由系统管理；
- local-only materials 换电脑后可能缺失，但 portable core 必须仍能恢复；
- distributed divergence 或同字段/同 Section conflict 仍可能需要人工选择；
- 不实现多人协作、自动 push、scheduler、cloud service、encryption、DB、Vector DB、UI 或教学架构修改。
