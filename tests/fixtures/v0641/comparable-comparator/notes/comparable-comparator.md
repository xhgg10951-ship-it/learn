# Comparable 与 Comparator

## Tutorial Entry / 从这里开始

### 这节要解决什么？

有一组 `Product`，Java 需要知道两个商品谁应该排在前面。

这节只学三件事：

1. `Comparable` = 一个类型自己定义的默认排序；
2. `Comparator` = 某一次从外部传入的临时排序；
3. 如何给 `List<Product>` 选择默认顺序或按名称排序。

学完后，你能判断实际场景该用哪个，并写出一个简单的 `Comparator.comparing(...)`。

先不用学：

- `TreeSet / TreeMap` 的边界规则；
- `null` policy、equals consistency 与 comparator contract；
- 复杂 `reversed` 链、overflow 和匿名 `Comparator`。

阅读指引：先读 Level 1。读到 Core Stop Point 就可以继续下一课；Common 按需，Advanced 以后再看。

# Part B — 详细学习

## Level 1 — Core（约 5～10 分钟）

### Step 1 — 先建立默认顺序：Comparable

人话模型：`Product` 自己规定“商品默认按什么排”。这套顺序跟着类型走，叫 natural ordering。[S001]

只看这几行：

```java
class Product implements Comparable<Product> {
    double price;

    public int compareTo(Product other) {
        return Double.compare(this.price, other.price);
    }
}
```

运行完整 Prototype 后，默认按价格升序的结果是：

```text
Natural: [Pen(10.0), Book(20.0), Cable(20.0), Coffee(30.0)]
```

这几行的意思：排序需要比较两个 `Product` 时，会调用 `compareTo`；这里把 `price` 交给 `Double.compare`。负数表示当前商品靠前，零表示排序上相同，正数表示靠后。[S001]

一句话记住：**Comparable = 类自己给出默认顺序。**

现在只需要理解默认顺序；先不用管同价商品、`TreeSet` 或 `null`。

### Step 2 — 再增加临时顺序：Comparator

现在出现一个新问题：默认按价格排，但这个页面只想临时按名称排。不要改 `Product.compareTo`，给这一次排序传一条外部规则。[S002][S003]

```java
products.sort(
    Comparator.comparing(product -> product.name)
);
```

对应结果紧跟在这里：

```text
By name: [Book(20.0), Cable(20.0), Coffee(30.0), Pen(10.0)]
```

`comparing` 取出每个商品的 `name` 作为排序 key，生成一个 `Comparator<Product>`。[S002]

一句话记住：**Comparator = 外面临时给这一轮一套顺序。**

### Step 3 — 实际怎么选

```text
类型稳定的默认顺序
→ Comparable

页面、报表或某次调用的场景排序
→ Comparator
```

两者可以同时存在，不是二选一：`Product` 可以默认按价格，同时在不同页面使用不同 Comparator。

## Core Stop Point — 读到这里就够了

如果你现在已经能：

- 说出 Comparable 是默认顺序、Comparator 是临时顺序；
- 判断一个排序需求该放在类内还是调用处；
- 写出一个 `Comparator.comparing(...)`；

本节 Core 已完成，可以继续下一 Concept。下面是常用变化和边界知识，不要求第一次全部读完。

## 完整可运行代码

文件：[`../prototype/SortingDemo.java`](../prototype/SortingDemo.java)

建议先完成上面的 Core，再按这个顺序打开：

1. 先看 `Product implements Comparable` 与 `compareTo`；
2. 再看 `main` 中的默认排序；
3. 再看按名称传入的 Comparator；
4. 最后看价格倒序和同价名称排序。

Tutorial 只保留当前认知点的小片段；完整 runnable implementation 不在这里复制。

## Level 2 — Common Usage（按需）

### Common 1 — 只增加倒序：reversed

```java
Comparator.comparingDouble((Product product) -> product.price)
          .reversed()
```

新变化只有一个：把这条价格规则整体反转为从高到低。[S002]

```text
Price desc: [Coffee(30.0), Book(20.0), Cable(20.0), Pen(10.0)]
```

### Common 2 — 再增加同价规则：thenComparing

```java
Comparator.comparingDouble((Product product) -> product.price)
          .reversed()
          .thenComparing(product -> product.name)
```

新变化只有一个：价格相同时，再按名称排序。[S002]

```text
Price desc, then name: [Coffee(30.0), Book(20.0), Cable(20.0), Pen(10.0)]
```

## Level 3 — Advanced / Edge Cases（以后再看）

这些知识仍然有价值，但不是理解“默认 vs 临时”的前置：

- `TreeSet / TreeMap` 会使用 natural ordering 或显式 Comparator；排序与 `equals` 不一致时需要特别小心。[S001][S002]
- `nullsFirst / nullsLast` 用来显式决定 `null` 的位置；普通 Comparator 不自动允许 `null`。[S002]
- `reversed()` 反转它所调用的整条 Comparator；复杂链要先确认反转范围。[S002]
- 数值比较不要用可能溢出的整数相减来代替比较；优先使用对应的 `compare` 方法。[S004]
- Java 8 前常见的匿名 `Comparator` 是 Alternative Syntax；主 Tutorial 默认只展示当前更聚焦的写法。
- comparator contract、transitivity 与 equals consistency 主要用于踩坑、容器边界和深入理解。[S001][S002]

# Part A — 快速复习

## 一句话 / 核心区别 / 怎么选

```text
Comparable = 默认排序，类自己实现 compareTo
Comparator = 临时排序，外部传规则

默认 → Comparable
场景排序 → Comparator
```

最常用：`Comparator.comparing(...)`、`.reversed()`、`.thenComparing(...)`。

高频坑：把两者误当成二选一；在 Core 一次组合太多规则；数值比较直接做减法。

## Sources

- [S001] Oracle Java SE 21 — Comparable
  - location: https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/lang/Comparable.html
  - supports: natural ordering；compareTo 返回值；equals / sorted collections 边界
- [S002] Oracle Java SE 21 — Comparator
  - location: https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/Comparator.html
  - supports: external ordering；comparing / reversed / thenComparing；null 与 contract 边界
- [S003] Oracle Java SE 21 — List.sort
  - location: https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/List.html#sort(java.util.Comparator)
  - supports: List 使用 Comparator 或 natural ordering 排序
- [S004] Oracle Java SE 21 — Integer.compare
  - location: https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/lang/Integer.html#compare(int,int)
  - supports: 数值比较使用 compare 方法的推荐入口
