# V0.6.5-alpha Personal Learning Repository 验收协议

## 证据边界

本协议只把临时 Git repositories 中可重复运行的行为标为机械证据。Commit message 的长期可读性、日常 Git 是否真正隐形、普通用户是否敢执行恢复、跨项目/跨设备体验与 raw material 心理安全都必须由真人执行，自动化不得将 Human Gates 改为 PASS。

运行：

```text
python -B -m unittest tests.test_learning_repository tests.test_acceptance_v065 -v
python -B -m unittest discover -s tests -v
```

测试只使用临时目录与 repository-local test identity；不改开发者 global Git config、credentials、remotes 或真实 Personal Learning Repository。

## Mechanical A–AI

| ID | Contract | Mechanical evidence |
|---|---|---|
| A | 任意项目通过 configured Learning Home 发现独立 `.learn` | environment/config fallback test |
| B | explicit 与 project-local `.learn` 覆盖 global home | discovery precedence test |
| C | 无 local/configured home 时不静默创建第二份 | missing-home test |
| D | 初始化 `.learn`、Git、managed ignore、machine config；不创建 remote | initialization test |
| E | 已有正确 repo 复用，不重写历史/remote | existing-repo test |
| F | 一个 Explain 多文件只形成一个 meaningful commit | operation snapshot test |
| G | 完成 Practice 使用一个 `practice(topic)` commit | commit metadata test |
| H | 完成 Review 使用一个 `review(topic)` commit | commit metadata test |
| I | timestamp / checked / hash-only 不独立 commit | semantic JSON diff test |
| J | learning/source validation failure 不 commit | validation gate test |
| K | Git failure 与 learning success 分离 | nonfatal Git failure test |
| L | unrelated dirty file 不进入 candidate commit | explicit-candidate isolation test |
| M | 核心逻辑不存在 `git add .` | source contract test |
| N | managed `.gitignore` 保留 user rules | managed-section test |
| O | raw material 默认不跟踪 | PDF fixture test |
| P | raw local-only 时 Registry 仍 tracked | Registry fixture test |
| Q | `tracked / metadata_only / local_only` 默认与 override 正确 | Source policy tests |
| R | `.env` / key filename 阻止 auto commit | filename guard test |
| S | token / private key pattern 阻止且输出脱敏 | content guard test |
| T | Safety Guard 只接收 commit candidates | candidate-scope contract test |
| U | 任意 automatic snapshot 都不调用 push | no-remote/no-push tests |
| V | 只有显式 push helper 可 push；无 remote 安全报告 | explicit push test |
| W | dirty local state 阻止 pull | dirty guard test |
| X | divergence 不 hard reset / ours / theirs | ff-only and dangerous-command tests |
| Y | file recovery backup → restore → validate | v1/v2 recovery test |
| Z | restore 无 confirmation 不执行 | confirmation test |
| AA | clone/copy + 新 machine config + clean context 可 discover/resume | clone simulation test |
| AB | clone 后 local-only material 缺失不破坏 core | portable-core test |
| AC | Git commit 不修改 confidence / mastery | state identity test |
| AD | repo/history 不生成 transcript / conversation ID / prompt archive | tracked-file audit |
| AE | Git executable unavailable 时 learning 仍 success | unavailable-mode test |
| AF | `auto_commit=false` 时 learning 正常且无 commit | toggle test |
| AG | 旧 `.learn` 导入只有一个 initial import，不伪造历史学习时间 | explicit import test |
| AH | project repo 内不静默创建 `.learn/.git` | nested repo guard test |
| AI | Learning Home path 只在 machine config，clone 后可重配 | machine-local path test |

## Conflict / Recovery extension

- JSON 不同字段沿用 `learning_data.merge_three_way`；Markdown 不同 Section 沿用 section hash / merge rules。
- 同字段、同 Section、delete/modify 或非 JSON/Markdown conflict 保持 blocked；不自动选择 ours/theirs。
- Topic restore 需要显式 confirmation，先备份完整当前 Topic，再替换、双 validation；失败从 backup 回滚。
- Entire `.learn` hard reset 不属于 V0.6.5-alpha。

## Old regression gate

V0.6.3～V0.6.4.4.1 的 Source Grounding、Adaptive Teaching、Narrative、Dialogue-first、Lesson Cohesion、optimistic concurrency、Markdown merge、migration 与 runtime regressions 必须全量通过。V0.6.5 不以修改旧测试含义掩盖 Pedagogy regression；只把 current schema expectation 升级为 `0.6.5-alpha`，并为 historical Source fixture 增加保守 sync policy。

## Human Gates

```text
Personal Repo Daily Use: NOT RUN
Git History Readability: NOT RUN
Recovery Usability: NOT RUN
Cross-project Resume: NOT RUN
Cross-device Simulation: NOT RUN
Raw Material Safety: NOT RUN
```

人工记录至少回答：

1. 任意项目回复“继续”是否自然使用同一 Personal Learning Home？
2. 一次学习完成后是否没有 add / commit / branch 提问？
3. `git log --oneline` 是否像学习成长记录，而不是文件系统日志？
4. 普通用户能否在不熟悉 Git 的情况下恢复被改坏的 Note，且不误伤其他 Topic？
5. clone 到第二目录并配置新 machine path 后，clean conversation 是否可以继续？
6. 测试 PDF 是否不进入 history，而 Note / Registry 正常进入？
7. fake secret 是否阻断 snapshot 且不泄露原值？
