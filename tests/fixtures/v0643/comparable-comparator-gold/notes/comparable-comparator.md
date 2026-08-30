# Java 对象排序为什么需要两套规则

## 先看商品列表的问题

一个商品对象有名称和价格。大多数页面都按价格从低到高展示，但搜索页临时想按名称排序。

如果只有一条排序规则，改成名称以后，所有依赖“默认价格顺序”的地方都会一起改变。真正的问题不是“Java 为什么有两个接口”，而是：

> 哪条规则属于这个类型的长期默认，哪条规则只属于当前调用？

## 先给商品一个默认顺序

当价格顺序是商品类型长期稳定的默认，`Product` 自己实现 `Comparable<Product>`。[S001]

```java
record Product(String name, int price) implements Comparable<Product> {
    public int compareTo(Product other) {
        return Integer.compare(price, other.price);
    }
}
```

现在调用默认排序：

```java
Collections.sort(products);
```

实际运行结果紧跟在这里：

```text
Default price: [Pen(10), Cable(20), Book(20), Coffee(30)]
```

这一步只增加一个模型：`Comparable` 把 natural ordering 放在类型内部。

## 新需求：搜索页临时按名称

修改 `compareTo` 会破坏已经存在的默认价格顺序，但这个页面只需要一次不同规则。于是把规则留在调用处，用 `Comparator`。[S002][S003]

```java
products.sort(
    Comparator.comparing(Product::name)
);
```

实际运行结果：

```text
Page by name: [Book(20), Cable(20), Coffee(30), Pen(10)]
```

这一步的新模型是：`Comparator` 从类型外部描述当前场景的排序规则。

## 怎么判断该用哪一个

问规则的所有权：

```text
它是不是这个类型长期稳定的默认顺序？
├─ 是 → Comparable
└─ 否，只属于页面 / 报表 / 某次调用 → Comparator
```

最容易混淆的是“一个类型只能选一个接口”。实际上两者可以共存：商品默认按价格，搜索页仍可临时按名称。

## 到这里先停

你已经可以：

1. 说明对象排序为什么必须有比较规则；
2. 写出默认价格排序和临时名称排序的最小用法；
3. 用“类型默认 vs 调用场景”选择接口。

`reversed`、`thenComparing`、null handling、TreeSet / TreeMap 与完整 comparator contract 都可以后学。

## 理解以后再压缩

| 问题 | Comparable | Comparator |
|---|---|---|
| 规则属于谁 | 类型自身 | 当前调用方 |
| 主要入口 | `compareTo` | `compare` / `comparing` |
| 典型需求 | 长期默认顺序 | 临时、多种或外部顺序 |

## 接下来按需学

- 想倒序 → `reversed`
- 想在同价时再按名称 → `thenComparing`
- 数据可能有 null → `nullsFirst` / `nullsLast`
- 使用有序集合 → 再学排序与 equals 一致性边界

## 复习时看这里

`Comparable` 是类型的默认顺序，`Comparator` 是调用处的场景规则。先问“这条规则是否应该长期属于类型”。

## Sources

- [S001] Oracle Java SE 21 — Comparable
  - location: https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/lang/Comparable.html
  - supports: natural ordering and compareTo contract
- [S002] Oracle Java SE 21 — Comparator
  - location: https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/Comparator.html
  - supports: external ordering and comparing factory
- [S003] Oracle Java SE 21 — List.sort
  - location: https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/List.html#sort(java.util.Comparator)
  - supports: sorting a list with a supplied Comparator
