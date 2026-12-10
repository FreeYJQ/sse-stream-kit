# 架构设计

## 目标

用最小代码把 SSE 流式链路讲清楚：**事件生产 → 存储 → 回放 → 前端解析 → 中断/续传**。

## 数据流

```text
业务代码
  │ append(stream_id, event, data)
  ▼
EventStore（线程安全，递增 id，最大 200 条）
  │ since(stream_id, last_event_id)
  ▼
GET /events  ── text/event-stream ──▶ 浏览器 EventSource / useSSE
  ▲                                      │
  └──────── Last-Event-ID header ────────┘
```

## 关键设计决策

### 1. 为什么用递增 id 而不是时间戳

时间戳在同一毫秒内可能重复，且客户端难以表达"我只缺 id 大于 N 的事件"。递增整数 id 让回放条件变成简单的 `id > cursor`，也便于测试。

### 2. 为什么保留 `/events/replay` 非流式接口

SSE 是长连接，测试里直接断言事件内容比较麻烦。提供 JSON 回放接口后：

- 单测可以直接断言 `events[-1]['id']`
- 可以用 `curl` 调试而不必挂长连接
- 前端在极端情况下可退化为轮询

### 3. 为什么按 `\n\n` 分帧

SSE 协议以空行作为事件边界。一次 TCP 读取可能包含多个事件，也可能只有半个事件。前端 `useSSE` 维护 `buffer`，只在找到 `\n\n` 时解析一帧，避免粘包/半包导致的 JSON 解析失败。

### 4. 为什么 Demo 里用原生 EventSource

为了证明协议本身不依赖框架。`useSSE.js` 是基于 `fetch` 的实现，用于控制 `Last-Event-ID` header（原生 `EventSource` 不能自定义 header）；Demo 用 `EventSource` 说明"标准协议能直接跑"。

### 5. 生产化必须替换的部分

| 组件 | 演示实现 | 生产建议 |
|---|---|---|
| 事件存储 | 进程内字典 | Redis Stream + consumer group |
| 鉴权 | 无 | 网关或中间件校验 token |
| 多 worker | 不保证 | Redis 共享状态 + sticky 非必需 |
| 背压 | 无 | per-connection 缓冲上限 + 丢弃/降级 |

## 与真实 AI 应用的关系

AI 助手的流式回答、推理日志、工具执行进度都可以抽象为同一套事件协议。区别只在 `event` 类型与 `data` 结构：

- `event: token` → `{"text": "..."}`
- `event: reasoning` → `{"step": "retrieve", "cost_ms": 120}`
- `event: done` → `{"answer_id": "..."}`

本仓库故意不绑定业务 schema，保持通用。
