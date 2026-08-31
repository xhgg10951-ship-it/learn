# V0.6.5-alpha 学习者 QUICKSTART

你不需要先理解文件结构，也不需要自己选择“新手模式”或“快速模式”。只要说清楚想学什么、已有经验和希望看到的结果。

## 0. 第一次配置 Personal Learning Repository

第一次使用时告诉 `learn-hub`：

    为我初始化个人学习库，放在 <你选择的目录>

Hub 会建立独立的 `personal-learning/.learn/`、安全 Git repository、受控 `.gitignore` 与本机 Learning Home 路径，并建议未来 remote 保持 private。它不会创建 GitHub repository、remote、token 或自动 push。

这一步只需一次。以后从任意项目学习时，系统优先使用显式/project-local `.learn`，否则使用同一 configured Learning Home；不会要求你每次 export 环境变量，也不会在每个项目静默创建新的长期 home。

已有 project-local `.learn` 时，它仍可继续使用。只有你明确要求“迁移到个人学习库”时，Hub 才会先验证和备份旧数据，再复制、迁移、验证、配置并创建一个 initial snapshot；旧目录不会被静默移动或删除。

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

系统会先判断 AI 直接教、官方章节、优质文章、视频 / 动画、可运行资源还是混合方式认知成本最低，再选择小案例、渐进示例、图解或完整 Prototype。简单知识默认 AI 直接教，不会为了有资源功能就强行搜索。一次 START 通常按这个顺序完成：

    必要前置
    → 少量可靠资料
    → 自动选择 Teaching Surface 和教学载体
    → 确定 Main Question、Target Capability 和多个小认知 Step
    → 最小学习表面
    → 有 runnable claim 时实际运行核验
    → 问题 → 模型 → 载体 → 结果
    → Target Capability 闭环后自然停止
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

系统会进入推荐的下一 Core Lesson，不会重新让你从 A/B/C/D 里选，也不会把 Optional Deepening 自动当必修。一个 Lesson 可以连续包含多个小认知 Step；系统不会在每个 Step 后强迫你回复“继续”。关闭聊天、第二天新开一个干净会话时，也可以输入：

    $learn-hub
    继续

只要 Personal Learning Repository 还在，系统会通过 Learning Home 恢复当前 Topic、路线、已学证据和下一步，不依赖旧聊天或当前项目路径。

一轮学习完整保存并验证后，系统会自动创建一个本地 meaningful snapshot。你不需要回答 add / commit / branch 问题；Git 失败也不会让已经成功的学习失败。只有你明确说“推送 / 拉取 / 同步到远端”时才会发生 remote 操作。

## 4. 你始终可以改道

默认路线只是推荐，不是强制课程。你可以直接说：

    先练习这一节
    复习到期内容
    解释 routing
    跳过这一课，先看错误处理
    切换到 Python Topic
    这次只给我 fast Prototype

真实必要分叉时，系统会解释差异并请你做一次选择。

## 5. 一节 Explain 怎样完成教学

Explain 的第一产物是你在当前聊天中的理解机会，不是 Markdown 文件。系统会先在对话里完成：Main Question、Target Capability、必要桥梁、人话模型、多个小认知变化、例子 / 图 / guided resource、结果、最低可用模型和能力闭环。即使 Note 此时写入失败，这一轮也应该已经是一节完整的课。

Core Route 全部完成后，系统会明确告诉你“当前核心路线已完成”，再提供推荐下一 Topic 或 Optional Deepening。Optional 不是低价值，只表示当前目标第一次形成可用能力时并非必需；如果你的目标变成深度面试或写性能分析，它可以重新成为 Core。

只有对话完整后，系统才会把实际教过的核心内容整理进 `notes/<concept>.md`。Note 不应第一次出现聊天从未解释过的新核心知识；它可以比聊天更精炼，但不能比聊天偷偷多教。

完成一个概念后，`notes/<concept>.md` 不只是摘要。重新学习时，它会像普通教程一样从问题开始：

1. 先看它在解决什么真实问题；
2. 看自己的旧模型需要发生哪一个变化；
3. 用小例子、渐进代码、图解或完整 Integration 看到机制与结果；
4. 到自然停止点时，已经能解释核心机制、使用时机和一个相邻概念区分；
5. 摘要、Quick Review、大表、面试追问与边界内容位于理解之后，可以按需继续。

Quick Review 仍然保留，适合已经学会后的快速恢复，不会成为第一次入口。没有真实内容的 Personal Evidence / Advanced 章节不会显示。系统不会复制整段聊天，也不要求你按 Part A / B / C 这类系统模板导航。

## 6. 外部资源怎样参与

复杂动态图或快速变化 API 可能使用一个窄的官方章节、文章、视频或互动资源。系统不会只扔一组链接，而会说明：为什么值得看、只看哪里、重点观察什么、什么暂时忽略、带着什么问题，以及看完后怎样继续由 AI 串起模型。默认 1 个主资源，必要时 1 个补充。

如果你不想打开外部资源，直接说“不要看文章 / 视频，直接教我”，系统会切回 AI-native。`.learn` 仍保存最终核心模型，不会只留下一个可能失效的链接；也不会自动保存整篇文章、完整视频或字幕。

## 7. 怎样理解状态

- seen：只在 Survey 或地图中见过，尚未正式学习；
- working：已经有自报、演示、Practice 或 Review 等理解证据，正在形成能力；
- strong：经过更强的 Practice / Review evidence；
- needs_refresh：依赖的资料变化或 freshness 还需要复核；
- blocked / unavailable：当前环境、凭据、网络或执行条件不足。

看过不等于学会，教程已交付也不等于已理解。系统分开记录 delivery、understanding、practice 和 review；没有真实证据时不会自动把 confidence 升到 medium / high。AI 判断结构完整，也只能把 Note 标为独立重学候选；是否真能重新学会必须由真人验证。

## 8. 你的学习库在哪里

学习记录默认保存在独立 Personal Learning Repository 的 `.learn/`。它包含状态、Overview、Learning Path、Notes、Sources metadata、Practice 和 Review evidence；不是替代所有课程的完整百科。当前项目只是工作环境，不拥有默认长期记忆。

它可能包含私人笔记、原答、弱点和工作相关理解，因此 remote 默认应为 private。Synthesis 与 metadata 进入 Git；下载 PDF、第三方全文、视频、字幕和其他 raw materials 默认 local-only。系统自动做本地 meaningful commits，但 remote sync 必须由你明确请求。

## 9. 遇到旧学习包

V0.5～V0.6.4.4.1 的 `.learn/` 可以升级到 V0.6.5。迁移不会合并旧 Note、改写旧路线、改变 mastery、回溯聊天、移动目录或自动上传材料。只有你明确要求导入独立 Personal Home 时才复制并配置新位置，旧 `.learn` 保留。

## 10. 什么时候算这一版有效

自动测试能检查文件、迁移、显式认知单元 fixture、Source metadata 和运行夹具，但不能证明解释一定好懂。真人必须分别检查：只看聊天是否已经学会 Core；Note 是否首次出现新 Core；删除聊天后只靠 `.learn` 是否能重学；Guided Resource 是否真的降低认知成本。四项都不能由机械验收代替。
