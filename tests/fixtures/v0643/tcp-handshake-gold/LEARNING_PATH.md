# 计算机网络 Learning Path

## 从应用请求走到底层连接

先利用已经验证的 HTTP API 模型找到分层位置，再回答连接为什么需要双方确认。路线只保存问题与顺序，不复制 Tutorial 答案。

## Stage 1 — 从 HTTP 走到 TCP

### 1. TCP 三次握手

教程：
[TCP 为什么需要三次握手](notes/tcp-handshake.md)

教学载体：
Diagram / Analogy

Main Question：
为什么客户端和服务端不能只互相说一次“我能通信”就开始传数据？

本课 Core 目标：

1. 解释双方分别缺少哪一份确认；
2. 解释第三次 ACK 的必要作用；
3. 区分网络可达与 TCP 连接已建立。

暂时不用深入：

- ISN 与精确 SEQ / ACK 数值；
- SYN 占序号；
- TIME_WAIT、2MSL 与连接关闭参数。

读到“到这里先停”即可继续：
→ TCP 的 SEQ / ACK 数值语义
