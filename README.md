# sse-stream-kit

**一个可运行、可截图、可讲解的 SSE 流式工具包**：FastAPI 事件总线 + Vue 3 Composable，支持 `Last-Event-ID` 断点续传、中断传播、分帧解析和健康检查。

> 定位：这不是业务项目，而是从真实 AI 应用中**抽离出的通用能力**。用于展示流式交互、事件协议、工程化与文档能力。源码完全原创，不含任何公司/甲方代码、内网地址或密钥。

![架构示意](assets/architecture.svg)

![运行截图](assets/runtime-screenshot.png)

## 为什么做这个

LLM 应用的流式输出（token、推理日志、任务进度）普遍用 SSE，但真实项目会遇到四个坑：

| 问题 | 本仓库的解法 |
|---|---|
| 刷新/断线后历史事件丢失 | 递增 `id` + `Last-Event-ID` 回放 |
| 前端 abort 后服务端任务仍在跑 | `AbortController` 传播；Demo 演示断连 |
| 事件块粘包导致 JSON 解析失败 | 按 `\n\n` 分帧，逐行解析 `id/event/data` |
| 多 worker 部署状态丢在进程内 | 文档明确标注生产必须换 Redis Stream |

## 功能清单

- `POST /events/publish` 发布事件，返回自增 id
- `GET /events` SSE 订阅，支持 `Last-Event-ID`
- `GET /events/replay` 非流式回放（便于测试与调试）
- `GET /health` 健康检查
- `GET /demo` 可直接打开的可视化演示页（用于截图与手工验证）
- `useSSE` Vue 3 Composable：解析分帧、记录 lastEventId、卸载时 abort
- 3 个 pytest 用例 + 1 份 Playwright 截图脚本

## 快速开始

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
source .venv/bin/activate
pip install -r requirements.txt
uvicorn src.app:app --reload --port 8000
```

打开：

- Demo 页：http://127.0.0.1:8000/demo
- 接口文档：http://127.0.0.1:8000/docs

```bash
curl -X POST http://127.0.0.1:8000/events/publish \
  -H 'Content-Type: application/json' \
  -d '{"stream_id":"demo","event":"message","data":{"text":"hello"}}'

curl -N -H 'Last-Event-ID: 0' http://127.0.0.1:8000/events?stream_id=demo
```

## 目录结构

```text
sse-stream-kit/
├── src/
│   ├── app.py            # FastAPI 路由 + Demo 页
│   └── events.py         # 内存事件存储（生产应换 Redis Stream）
├── frontend/useSSE.js    # Vue 3 Composable
├── examples/vue3/        # 组件用法示例
├── tests/test_sse.py     # 单元测试
├── scripts/capture_screenshots.py  # Playwright 截图脚本
├── docs/                 # 架构 / API / 部署 / 面试说明
└── assets/               # 架构图与示意图
```

## 文档索引

- [架构设计](docs/ARCHITECTURE.md)
- [API 说明](docs/API.md)
- [部署与生产化](docs/DEPLOYMENT.md)
- [面试讲解要点](docs/INTERVIEW_NOTES.md)
- [变更记录](CHANGELOG.md)

## 测试

```bash
pytest -q
```

无 pytest 时可做冒烟验证：

```bash
python -c "from fastapi.testclient import TestClient; from src.app import app; c=TestClient(app); print(c.get('/health').json())"
```

## 已知限制（面试时主动说）

1. `EventStore` 是进程内存储，只适合演示；生产必须换 Redis Stream 并按 `stream_id` 分片。
2. Demo 未加鉴权；生产要在 `/events` 前校验 token，且 token 不应放 localStorage。
3. 没有真正的背压队列；大流量需要 per-connection 缓冲与丢弃策略。

## License

MIT © yjq
