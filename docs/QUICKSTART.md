# V0.6.4.3-alpha 学习者 QUICKSTART

你不需要先理解文件结构，也不需要自己选择“新手模式”或“快速模式”。只要说清楚想学什么、已有经验和希望看到的结果。

## 1. 开始一个新 Topic

    $learn-start
    我第一次学 C#。我会一点 Java，希望先看到一个能运行的完整小例子，再带我读懂。

也可以更短：

    $learn-start
    我第一次接触 LangGraph，目标是做项目和准备面试。

系统会根据当前范围自动判断：

- novice：前置差距较大，先补只够阅读例子的基础；
- transfer：你有相邻经验，用对照帮助迁移，同时指出关键差异；
- fast：你已有基础或明确要快，直接保留最短完整核心链。

这不是永久标签。下一次学习另一个概念时，系统会重新按证据判断。

## 2. START 会发生什么

系统会根据知识类型自动选择小案例、渐进示例、图解或完整 Prototype；不是所有学习都会先生成 MVP。一次 START 通常按这个顺序完成：

    必要前置
    → 少量可靠资料
    → 自动选择教学载体
    → 确定一个 Main Question 和本课认知变化
    → 最小学习表面
    → 有 runnable claim 时实际运行核验
    → 问题 → 模型 → 载体 → 结果
    → 形成最小可用心智模型后自然停止
    → 知识地图
    → 推荐学习路线

如果最终需要完整 Prototype，你会看到 5～10 个核心阅读站点；如果是小案例、图解或渐进示例，引导会直接围绕当前载体说明“看什么、为什么增加、结果是什么”，不会伪造 Prototype 行号。

完整 Prototype 站点会告诉你：

- 看哪个文件、行号或小范围；
- 这一站要理解什么；
- 它为什么出现在完整链中；
- 现在可以忽略什么。

“你应该能回答……”只是帮助你判断是否跟上。你不用回复，系统不会停下、评分或把它算作正式 Review。

## 3. 沿默认路线继续

START 结束后，只需要回复：

    继续

系统会进入推荐的下一 Lesson，不会重新让你从 A/B/C/D 里选。关闭聊天、第二天新开一个干净会话时，也可以输入：

    $learn-hub
    继续

只要 .learn/ 还在，系统会恢复当前 Topic、路线、已学证据和下一步，不依赖旧聊天。

## 4. 你始终可以改道

默认路线只是推荐，不是强制课程。你可以直接说：

    先练习这一节
    复习到期内容
    解释 routing
    跳过这一课，先看错误处理
    切换到 Python Topic
    这次只给我 fast Prototype

真实必要分叉时，系统会解释差异并请你做一次选择。

## 5. 一节 Explain 会留下什么

完成一个概念后，`notes/<concept>.md` 不只是摘要。重新学习时，它会像普通教程一样从问题开始：

1. 先看它在解决什么真实问题；
2. 看自己的旧模型需要发生哪一个变化；
3. 用小例子、渐进代码、图解或完整 Integration 看到机制与结果；
4. 到自然停止点时，已经能解释核心机制、使用时机和一个相邻概念区分；
5. 摘要、Quick Review、大表、面试追问与边界内容位于理解之后，可以按需继续。

Quick Review 仍然保留，适合已经学会后的快速恢复，不会成为第一次入口。没有真实内容的 Personal Evidence / Advanced 章节不会显示。系统不会复制整段聊天，也不要求你按 Part A / B / C 这类系统模板导航。

## 6. 怎样理解状态

- seen：只在 Survey 或地图中见过，尚未正式学习；
- working：已经有自报、演示、Practice 或 Review 等理解证据，正在形成能力；
- strong：经过更强的 Practice / Review evidence；
- needs_refresh：依赖的资料变化或 freshness 还需要复核；
- blocked / unavailable：当前环境、凭据、网络或执行条件不足。

看过不等于学会，教程已交付也不等于已理解。系统分开记录 delivery、understanding、practice 和 review；没有真实证据时不会自动把 confidence 升到 medium / high。AI 判断结构完整，也只能把 Note 标为独立重学候选；是否真能重新学会必须由真人验证。

## 7. 你的学习包在哪里

学习记录保存在项目附近的 .learn/。它包含状态、Overview、Learning Path、Notes、Sources、Practice 和 Review evidence。复制整个 .learn/ 到另一个工作目录即可搬迁。

它可能包含私人笔记、原答、本地资料或凭据线索；默认不要提交到公共 Git 仓库。V0.6.4 不实现 Git Learning Sync 或云备份。

## 8. 遇到旧学习包

V0.5～V0.6.4.2 的 `.learn/` 可以升级到 V0.6.4.3。迁移不会自动重写旧 Note、删除旧 Prototype，或猜测当时的认知范围、understanding、confidence 与 human validation。只有真正重新 Start / Explain / 学习当前 Scope，或你明确要求 refresh 时，旧 Note 才会 Lazy Upgrade。

## 9. 什么时候算这一版有效

自动测试能检查文件、迁移、路由、Source 状态和运行夹具，但不能证明解释一定好懂。真正的标准是：在原聊天不可用时，你只凭 state、Learning Path、Note 和 Sources metadata 能从真实问题进入，形成核心模型，在自然 Stop Point 讲清它，并愿意继续阅读。这是 P97 Human Relearn Gate，机械验收不会代替它。
