# API 说明

Base URL: `http://127.0.0.1:8000`

## `GET /health`

```json
{ "status": "ok" }
```

## `POST /events/publish`

请求体：

```json
{
  "stream_id": "demo",
  "event": "message",
  "data": { "text": "hello" }
}
```

响应：

```json
{
  "id": "1",
  "event": "message",
  "data": "{\"text\": \"hello\"}"
}
```

`data` 在存储层是字符串，便于原样回放；前端解析时再 `JSON.parse`。

## `GET /events`

Query：

- `stream_id`（默认 `demo`）
- `last_event_id`（可选；也可用请求头 `Last-Event-ID`）

响应：`text/event-stream`，帧格式：

```text
id: 1
event: message
data: {"text": "hello"}

: keepalive

```

心跳是注释行（`:` 开头），客户端会忽略，但能防止代理断连。

## `GET /events/replay`

Query 同上，返回 JSON：

```json
{ "events": [ { "id": "1", "event": "message", "data": "..." } ] }
```

## `GET /demo`

返回自包含 HTML 演示页，可发布事件并实时看到 SSE 帧。用于截图和手工验证。
