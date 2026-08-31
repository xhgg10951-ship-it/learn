# B+ Tree Learning Path

目标：第一次理解 B+ Tree，达到 Java 后端项目阅读和基本面试使用。

## Core Route

### 1. 为什么数据库索引常使用 B+ Tree

Main Question：为什么数据库索引常使用 B+ Tree？

Target Capability：能从页 I/O、树高、有序叶子和范围扫描解释 B+ Tree 为什么比普通二叉搜索树或 Hash 更适合通用数据库索引。

Required Cognitive Units：

1. 页 I/O 很贵，节点按页组织。
2. 一个页容纳很多分隔键，高扇出因此降低树高和页访问次数。
3. 叶子层有序且相邻，因此可从范围起点连续扫描。
4. 结合点查与范围能力，对比 Hash 和普通二叉搜索树。

关联 Concepts：`page-fanout`、`leaf-range-scan`。

### 2. InnoDB 查询路径

Main Question：InnoDB 如何沿不同索引找到完整的一行？

Target Capability：能解释聚簇索引、二级索引、回表和覆盖索引的查询路径。

Required Cognitive Units：主键索引叶子、二级索引叶子、回表、覆盖索引。

### 3. 从结构到索引设计

Main Question：怎样从 B+ Tree 的排序结构判断联合索引是否可用？

Target Capability：能用最左前缀、范围条件和典型 SQL 判断设计或选择联合索引。

Required Cognitive Units：联合键排序、最左前缀、范围边界、典型 SQL 判断。

完成本课后：当前核心路线已完成。

## Optional Deepening

- 页分裂、UUID vs 自增主键、主键长度与写路径 trade-off：对本目标首次能力闭环非必需；MySQL 写性能深度面试时可提升为 Core。
