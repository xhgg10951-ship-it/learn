# LangGraph Incremental Learning Surface

教学载体：Incremental Example → Complete Prototype

## Step 1 — State

先定义图中流动的最小状态；暂时不出现最终 Graph。

## Step 2 — + Node

新需求：状态需要被处理，因此增加一个只做一件事的 Node。

## Step 3 — + Edge

新需求：运行时需要知道下一步，因此增加连接关系。

## Step 4 — + invoke

新需求：已经有结构，现在需要真实输入触发一次执行。

## Step 5 — Complete Graph

最后把已经理解的 State、Node、Edge 与 invoke 组合为 durable runnable Prototype，并执行 Runtime Verification。

Progressive Build 连续交付，不在每个 Step 等待用户回复。
