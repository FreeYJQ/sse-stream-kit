# 部署与生产化

## 本地

```bash
uvicorn src.app:app --host 127.0.0.1 --port 8000
```

## 容器（示例）

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY src ./src
CMD ["uvicorn", "src.app:app", "--host", "0.0.0.0", "--port", "8000"]
```

> 注意：示例 Dockerfile 故意不包含 Demo 之外的静态资源，保持最小。

## Nginx 关键配置

SSE 必须关闭缓冲：

```nginx
location /events {
    proxy_pass http://127.0.0.1:8000;
    proxy_buffering off;
    proxy_cache off;
    proxy_read_timeout 3600s;
    chunked_transfer_encoding on;
}
```

## 生产替换清单

1. `EventStore` → Redis Stream，按 `stream_id` 分 key，设置 TTL。
2. 增加鉴权中间件；`/demo` 与 `/docs` 在生产环境关闭。
3. 增加日志：每次发布/回放记录 `stream_id`、`last_event_id`、耗时。
4. 增加指标：活跃连接数、事件发布速率、重连次数。
5. 压测：单连接事件速率、多连接下的内存与文件描述符。

## 截图

`scripts/capture_screenshots.py` 使用 Playwright 打开 `/demo`，发布一条事件并截图到 `assets/runtime-screenshot.png`。若本机未装 Playwright，可手动打开页面截图并替换该文件。
