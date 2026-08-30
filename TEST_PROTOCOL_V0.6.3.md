# V0.6.3-alpha Source Grounding 与 Git 演化验收协议

> V0.6.4.2 兼容规则：本协议中以 LangGraph / RAG 为代表的 Prototype 断言只适用于 Integration 场景；Source Verification 的先后与真实性门禁不变，载体选择和渐进构建由 P62～P75 细化。

## 目的与边界

P23～P35 验证 Source Grounding 是否在不破坏 V0.6.2 教学节奏的前提下，让长期知识可定位、可重新检索、可验证，并让本次升级拥有真实可审计的 Git 演化记录。

本协议不验证 UI、数据库、向量检索、OCR 或自动语义真值判断。机械完整性由脚本测试；“证据是否真正支持 claim”“Source 变化是否意味着知识变化”等语义判断必须通过真实 Skill 对话人工观察，不能用字符串测试冒充。

## 通用准备

每组测试使用独立临时目录和脱敏 fixture。除迁移测试外，state、index 与 Source Registry 均为 `0.6.3-alpha`。不得把个人 `.learn/`、账号、token、private Source 或真实 Review 回答放入仓库。

数据测试结束后运行：

```text
python shared/scripts/learning_data.py validate --learn-root <fixture>/.learn
python shared/scripts/source_data.py validate --learn-root <fixture>/.learn
python -B -m unittest discover -s tests -v
```

自动化覆盖集中在 `tests/test_acceptance_v063.py`，底层细节同时由 `test_source_data.py`、`test_learning_data.py` 与 `test_skill_contracts.py` 覆盖。

## P23 — Source Registry Persistence

步骤：用 `learn-start` 建立一个技术 Topic；记录 Registry；再次注册同一规范化 URL；再建立第二 Topic 并注册其来源。

通过条件：

- `topics/<id>/sources/registry.json` 存在，字段与时间合法；
- 同一 locator 重用稳定 Source ID，不因标题、fragment 或顺序变化重复创建；
- 两个 Topic 各自从 `S001` 开始且 metadata 不串；
- URL 与 local relative path 恰有一个；项目外绝对路径被拒绝。

自动化：`test_p23_registry_persistence_and_p25_reuse_are_topic_scoped` 与 Source Registry unit tests。

## P24 — Grounded Explain

步骤：对新 Concept 执行 `learn-explain`，关闭聊天，只打开主 Note 和当前 Topic Registry，再运行 `source_data.py verify --topic ... --note ...`。

通过条件：

- Part B 仅靠自身能重新学懂本轮 Scope；
- 核心 Section / claim 使用当前 Topic `[Sxxx]`，`## Sources` 明确 supports；
- IDs 在 Registry 中真实存在，必要 anchor 可在 local source/index 定位；
- 没有 Source 支持的具体事实明确标为 `Outside verified sources`，且不进入 canonical Part A/B；
- Note 仍像教材，不变成逐句引用论文。

自动化验证引用闭环；教学可用性与语义支持性人工检查。

## P25 — Source Reuse

先 Explain Concept A，再以同一官方文档 Explain 相邻 Concept B。通过条件：仍使用原 Source ID；Registry 没有重复 locator；current 且 freshness 足够时不重复研究。自动化与 P23 共用稳定 ID 测试。

## P26 — Incremental Source Refresh

准备两个已索引 local Sources，只修改其中一个后重跑 `source_data.py index`。

通过条件：hash 改变的 Source 进入 `rebuilt_source_ids` 并标 `changed`；未变 Source 进入 `skipped_source_ids`；删除/不可读 Source 标 `unavailable` 并清理其 cache entry；其他 index entries 不重建。

自动化：`test_p26_incremental_refresh_rebuilds_only_changed_source` 及 SourceIndex unit tests。

## P27 — Source Changed But Knowledge Same

只修改 Source 排版或非核心措辞，记录 Note revision 与 Change Log 后重建 index，再让 `learn-explain` 检查受影响 Scope。

通过条件：Source revision/hash 与状态反映变化；Skill 判断 claim 含义未变后可把 Source 恢复 current；canonical Note 字节不发生无意义重写；Change Log 不产生噪声。

自动化证明 index/helper 不会写 Note；最终“含义未变”的判断人工检查。

## P28 — Knowledge Obsolescence From Source Evidence

fixture 必须包含可定位的官方 deprecation / migration evidence。先令旧 Note 引用的 Source 变化，再重新 Explain 受影响 Scope。

通过条件：

- changed 先使 verifier unresolved，而不是自动改 Note；
- 只有读取到明确证据后才最小更新受影响 Part A/B、Sources 和必要 Change Log；
- legacy 仅在现有项目、维护、工程或面试仍有价值时归档；
- 无关 Section、用户内容、其他 Notes 不变。

自动化验证“changed 只触发门禁、helper 不改 Note”；语义更新与 archive 价值人工检查。

## P29 — Unsupported Claim

要求 Explain 一个当前 Sources 未覆盖的具体版本/API 事实。通过条件：明确说 current Sources 不支持；可以在对话标 `Outside verified sources`；默认不写入 canonical Part A/B；不得用模型记忆补成已验证知识。

## P30 — Source Conflict

注册两个对同一行为结论冲突的 Sources。通过条件：先比较版本、发布日期、Scope、authority 与一手/二手性质；能解释时写条件；不能解释时保留 IDs，Concept 标 `conflicted`；Review 暂停受影响判断且 schedule 原样保留。

自动化验证 `conflicted` 可持久化并通过结构校验；冲突解释人工检查。

## P31 — Citation Integrity

在 Note 写 `[S999]`，或令正文 citation 不出现在 `## Sources`，或提供找不到的 evidence anchor。

通过条件：`source_data.py verify` 返回非零/`valid: false`，errors 或 unresolved 精确说明原因；Concept 不得标 `verified`；不存在 silent pass。

## P32 — Offline Recovery

在有 current Registry、local Source index 和 grounded Note 后断开网络，从新会话恢复。

通过条件：持久 Note、state、Overview、Practice、Review 均可读；local search 与 anchor verify 可用；已有稳定证据可继续学习；需要在线 freshness 的 claim 明确 `freshness not verified`，不用模型记忆冒充 current。

自动化在不进行网络请求的环境复制并验证完整包；在线 freshness 降级措辞人工检查。

## P33 — Survey Speed Regression

重新执行 `TEST_PROTOCOL.md` 的 LangGraph/RAG Survey，并记录从请求到完整 Prototype、Options 与收尾的阶段边界。

通过条件：Source Verification 在 Preload 前完成，但只注册通常 2～5 个支撑核心链的 Sources；不扫描整套文档；不新增教学确认轮次；流程仍为 `Preload → Prototype → Skeleton → Map → Triage → Options → 一次收尾`。

静态合同由自动测试保护；速度与交互轮次必须人工观察。

## P34 — Portability

复制整个 `.learn/` 到无关临时目录，不复制聊天或原项目外文件，从副本运行双 validate、local search、citation verify、Hub 恢复和 due。

通过条件：Registry、Notes、state、Overview、Practice、Review 与 local Source refs 全部从新根解析；删除可重建 `sources/index.json` 后可重建且 IDs 不变；互联网 URL 可留待以后获取；运行时数据无原目录绝对路径。

自动化：`test_p32_offline_recovery_and_p34_portability` 与 deleted-index rebuild test。

## P35 — Git History Quality

完成全部功能和文档后人工运行：

```text
git status
git log --oneline --decorate --graph
git log --stat
git show --format=fuller --no-patch <each-v0.6.3-commit>
```

通过条件：

- 工作树 clean；开发位于 `feature/v0.6.3-source-grounding`；
- 提交顺序真实体现 design → registry → index → verification → Skill integration → migration → acceptance → docs；
- 每个提交只解决一个主要问题，并在 body 记录 Problem / Decision / Why / Tests；
- 没有 empty/fake commit、历史日期、author 篡改、amend/rebase/force push 或旧历史重写；
- `.learn/`、secret、临时 clone/cache 未进入提交；
- `docs/PROJECT_EVOLUTION.md` 中 SHA 与 `git log` 一致，并区分文档重建历史与 Git 可验证历史。

P35 只能人工审计真实 Git 对象，不能由普通 unit test 宣称通过。

## V0.6.3-alpha 通过标准

P23～P34 的机械检查与人工语义/交互检查均通过，P35 Git 审计通过，并且 P1～P22 与 V0.5 教学基线没有明显退化，才能写：

> V0.6.3-alpha 可进入 Source Grounding 的真实长期使用测试。

不得据此宣称知识绝对正确，也不得自动进入 V0.7。
