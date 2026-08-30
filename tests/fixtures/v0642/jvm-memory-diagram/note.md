# JVM Stack 与 Heap

## Tutorial Entry / 从模型开始

目标不是先写一个 Java 项目，而是理解一次方法调用中的“当前执行现场”和“共享对象”分别在哪里。

## Core Model

```text
Thread A                         Shared JVM memory
┌─────────────────────┐         ┌────────────────────────┐
│ Stack               │         │ Heap                   │
│ ┌─────────────────┐ │  ref ─▶ │ new Product(...)       │
│ │ method frame    │ │         │ object fields          │
│ │ local variables │ │         │ arrays / objects       │
│ └─────────────────┘ │         └────────────────────────┘
└─────────────────────┘
```

| 问题 | Stack | Heap |
|---|---|---|
| 主要放什么 | 调用帧、局部变量与引用 | 对象和数组 |
| 与谁关联 | 每个线程自己的调用过程 | JVM 中的对象存储区 |
| 何时变化 | 方法进入 / 返回 | 对象分配与回收 |

只有在模型已经建立后，才用一行 tiny code 定位引用与对象：

```java
Product product = new Product("Pen");
```

`product` 是当前方法里的局部引用；`new Product(...)` 创建的对象位于 Heap。这个片段只帮助连接模型，不需要 durable Prototype。

## Core Stop Point

能说清“线程调用现场”和“对象存储”不是一回事，并能指出上面引用与对象的位置，就可以停止。
