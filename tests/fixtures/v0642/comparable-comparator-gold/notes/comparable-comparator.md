# Comparable 与 Comparator

## Tutorial Entry / 从这里开始

商品列表需要排序，但“默认怎么排”和“这个页面临时怎么排”是两个不同需求。

这节只建立最低可用模型：

1. 对象排序为什么需要一条规则；
2. `Comparable` 表示类型自己的默认规则；
3. `Comparator` 表示调用处给出的临时规则；
4. 看到需求时会选择其中一个。

学完 Core，你能让商品默认按价格排序，并在页面需要时临时按名称排序。排序组合与容器边界以后按需继续。

本轮深度：`interview`。深度内容可以保留，但不能扩大第一次认知的 Core。

# Part B — 详细学习

## Level 1 — Core：最低可用模型

### Step 1 — 商品需要一个默认顺序

场景：大多数地方都希望商品默认按价格从低到高。排序算法只能比较两个对象，所以 `Product` 自己提供这条稳定规则。[S001]

```java
record Product(String name, int price) implements Comparable<Product> {
    @Override
    public int compareTo(Product other) {
        return Integer.compare(price, other.price);
    }
}
```

调用默认排序：

```java
Collections.sort(products);
```

实际运行结果：

```text
Default price: [Pen(10), Cable(20), Book(20), Coffee(30)]
```

这里的唯一新模型是：**Comparable = 类型自己定义的默认顺序。** `compareTo` 的负数、零、正数分别表示当前对象排在前面、排序上相同、排在后面。[S001]

### Step 2 — 新需求：这个页面临时按名称

旧方案不足：修改 `compareTo` 会改变整个类型的默认规则，但页面只需要一次临时排序。于是把名称规则留在调用处。[S002][S003]

```java
products.sort(
    Comparator.comparing(Product::name)
);
```

实际运行结果：

```text
Page by name: [Book(20), Cable(20), Coffee(30), Pen(10)]
```

这里新增的唯一模型是：**Comparator = 外部为当前场景提供的排序规则。** `comparing` 根据名称生成这次调用使用的比较器。[S002]

### Step 3 — 怎么选

```text
类型长期稳定的默认顺序 → Comparable
页面、报表或某次调用的临时顺序 → Comparator
```

两者可以同时存在：商品默认按价格，某个页面仍可临时按名称。

## Core Stop Point — 到这里已经会用了

如果你能解释“默认 vs 临时”，写出上面两个最小用法，并根据需求选择接口，本节 Core 已完成。下面的组合、容器和精确 contract 都不是第一次使用的前置。

## 按需继续 / Follow-up Cards

- 想倒序 → `reversed`
- 想在同价时再按名称 → `thenComparing`
- 数据可能有空值 → `nullsLast`
- 要放入有序集合 → 查看排序一致性

## Level 2 — Common Usage（按需）

### 新需求：价格从高到低

```java
Comparator.comparingInt(Product::price).reversed()
```

### 新需求：同价商品再按名称

```java
Comparator.comparingInt(Product::price)
          .reversed()
          .thenComparing(Product::name)
```

测试 harness 特意让两个结果可观察地不同：

```text
Price desc: [Coffee(30), Cable(20), Book(20), Pen(10)]
Price desc then name: [Coffee(30), Book(20), Cable(20), Pen(10)]
```

## Level 3 — Advanced / Reference（以后再看）

- `TreeSet` / `TreeMap` 使用 natural ordering 或显式 Comparator；排序与 `equals` 不一致时需要理解集合语义。[S001][S002]
- `nullsFirst` / `nullsLast` 显式定义空值位置。[S002]
- 数值比较应使用对应 `compare` 方法，避免整数相减造成 overflow。[S004]
- anonymous Comparator 是仍可能遇到的 alternative syntax，不进入首次主线。
- transitivity、comparator contract 与 equals consistency 在调试有序容器或设计公共模型时再深入。[S001][S002]

# Part A — 快速复习

```text
Comparable = 类型的默认排序
Comparator = 调用处的临时排序
```

先问需求是否应该成为类型的长期默认；不是，就在场景中传 Comparator。

## Sources

- [S001] Oracle Java SE 21 — Comparable
  - location: https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/lang/Comparable.html
  - supports: natural ordering；compareTo 返回值；有序集合边界
- [S002] Oracle Java SE 21 — Comparator
  - location: https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/Comparator.html
  - supports: external ordering；comparing / reversed / thenComparing；null 与 contract 边界
- [S003] Oracle Java SE 21 — List.sort
  - location: https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/List.html#sort(java.util.Comparator)
  - supports: List 使用给定 Comparator 排序
- [S004] Oracle Java SE 21 — Integer.compare
  - location: https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/lang/Integer.html#compare(int,int)
  - supports: 整数比较入口
