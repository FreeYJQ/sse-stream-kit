"""Minimal FastAPI SSE server with Last-Event-ID replay."""

import asyncio
import html
import json
from typing import AsyncIterator

from fastapi import FastAPI
from fastapi.responses import HTMLResponse, StreamingResponse
from pydantic import BaseModel, Field

from .events import EventStore

app = FastAPI(title="sse-stream-kit")
store = EventStore()


class EventIn(BaseModel):
    stream_id: str = Field(default="demo", min_length=1)
    event: str = Field(default="message", min_length=1)
    data: dict = Field(default_factory=dict)


def _format_sse(record: dict) -> bytes:
    payload = json.dumps(record["data"], ensure_ascii=False)
    return (
        f"id: {record['id']}\n"
        f"event: {record['event']}\n"
        f"data: {payload}\n\n"
    ).encode("utf-8")


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/events/publish")
def publish(payload: EventIn) -> dict:
    return store.append(
        payload.stream_id,
        payload.event,
        json.dumps(payload.data, ensure_ascii=False),
    )


@app.get("/events/replay")
def replay(stream_id: str = "demo", last_event_id: str | None = None) -> dict:
    """Non-streaming helper for tests and debugging."""
    return {"events": store.since(stream_id, last_event_id)}


@app.get("/events")
async def events(
    stream_id: str = "demo",
    last_event_id: str | None = None,
) -> StreamingResponse:
    async def generate() -> AsyncIterator[bytes]:
        for record in store.since(stream_id, last_event_id):
            yield _format_sse(record)

        while True:
            await asyncio.sleep(5)
            yield b": keepalive\n\n"

    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )


DEMO_HTML = """<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<title>sse-stream-kit · 流式事件演示</title>
<style>
  body{margin:0;background:#0f172a;color:#e2e8f0;font-family:system-ui,-apple-system,"Segoe UI",sans-serif}
  .wrap{max-width:920px;margin:0 auto;padding:32px 20px}
  h1{font-size:24px;margin:0 0 8px}
  .sub{color:#94a3b8;margin-bottom:24px}
  .card{background:#1e293b;border:1px solid #334155;border-radius:12px;padding:18px;margin-bottom:16px}
  .row{display:flex;gap:10px;align-items:center;flex-wrap:wrap}
  input{flex:1;min-width:220px;background:#0f172a;color:#e2e8f0;border:1px solid #475569;border-radius:8px;padding:10px 12px}
  button{background:#38bdf8;color:#0f172a;border:0;border-radius:8px;padding:10px 16px;font-weight:600;cursor:pointer}
  button.secondary{background:#475569;color:#f8fafc}
  #log{margin:0;padding:12px;background:#020617;border-radius:8px;min-height:260px;max-height:420px;overflow:auto;font-family:ui-monospace,monospace;font-size:13px;line-height:1.6}
  .tag{display:inline-block;padding:2px 8px;border-radius:999px;background:#0ea5e9;color:#082f49;font-size:12px;margin-right:8px}
  .muted{color:#64748b}
</style>
</head>
<body>
<div class="wrap">
  <h1>sse-stream-kit · 流式事件演示</h1>
  <div class="sub">FastAPI 事件总线 + SSE + Last-Event-ID 回放；纯原生 EventSource，无前端框架依赖。</div>
  <div class="card">
    <div class="row">
      <input id="text" value="你好，来自 sse-stream-kit 的事件" />
      <button id="publish">发布事件</button>
      <button id="stop" class="secondary">断开连接</button>
      <span id="state" class="muted">未连接</span>
    </div>
  </div>
  <div class="card">
    <div class="row" style="margin-bottom:10px">
      <span class="tag">EVENT STREAM</span>
      <span class="muted" id="lastId">last_event_id: -</span>
    </div>
    <pre id="log"></pre>
  </div>
</div>
<script>
const log = document.getElementById('log')
const state = document.getElementById('state')
const lastId = document.getElementById('lastId')
let es = null

function append(line) {
  log.textContent += line + '\\n'
  log.scrollTop = log.scrollHeight
}

function connect() {
  if (es) es.close()
  es = new EventSource('/events?stream_id=demo')
  state.textContent = '连接中...'
  es.onopen = () => { state.textContent = '已连接' }
  es.onmessage = (e) => {
    lastId.textContent = 'last_event_id: ' + e.lastEventId
    append('[' + e.lastEventId + '] ' + e.data)
  }
  es.onerror = () => { state.textContent = '重连中...' }
}

document.getElementById('publish').onclick = async () => {
  const text = document.getElementById('text').value
  await fetch('/events/publish', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({stream_id: 'demo', event: 'message', data: {text}})
  })
}

document.getElementById('stop').onclick = () => {
  if (es) es.close()
  es = null
  state.textContent = '已断开'
}

connect()
</script>
</body>
</html>
"""


@app.get("/demo", response_class=HTMLResponse)
def demo(static: bool = False) -> str:
    """Human-readable demo page; static=1 renders a snapshot without SSE."""
    if not static:
        return DEMO_HTML

    records = store.since("demo", None)
    lines = [f"[{r['id']}] {html.escape(r['data'])}" for r in records]
    log_text = "\n".join(lines) or "（暂无事件）"
    last_id = records[-1]["id"] if records else "-"
    return (
        DEMO_HTML.replace('<pre id="log"></pre>', f'<pre id="log">{log_text}</pre>')
        .replace("last_event_id: -", f"last_event_id: {last_id}")
        .replace("connect()", "// static snapshot: no SSE connection")
        .replace("未连接", "演示快照")
    )
