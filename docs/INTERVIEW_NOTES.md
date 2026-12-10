# 面试讲解要点

## 90 秒版本

"我做了一个最小 SSE 工具包，把 AI 应用里流式输出最通用的部分抽出来。服务端用 FastAPI 暴露事件发布和订阅，事件有自增 id；客户端用 Vue Composable 按 `\n\n` 分帧解析，并记录 `Last-Event-ID` 用于断线续传。它还带一个可直接打开的 Demo 页、单元测试和截图脚本。生产环境我会把内存事件存储换成 Redis Stream，并补鉴权、日志和背压。"

## 高频追问

**Q: 为什么不用 WebSocket？**  
A: 服务端单向推送、文本为主、需要 HTTP 基础设施兼容时 SSE 更简单；WebSocket 适合双向低延迟。

**Q: Last-Event-ID 怎么工作？**  
A: 客户端重连时把它放进请求头，服务端只回放 `id > cursor` 的事件。

**Q: 原生 EventSource 不能自定义 header，你怎么处理？**  
A: Demo 用原生 EventSource 证明协议；`useSSE` 用 `fetch` 流实现，可以自定义 `Last-Event-ID` 和 abort。

**Q: 多 worker 会怎样？**  
A: 内存存储不共享，可能丢事件；生产换 Redis Stream。

**Q: 你怎么证明这些代码是你写的？**  
A: 仓库是独立原创实现，提交历史、测试、文档、Demo 页面都可现场打开；与业务项目无代码复制。

## 这个项目在简历里的位置

放在"个人项目"而非"工作项目"。一句话：

> 原创 SSE 流式工具包：实现 Last-Event-ID 回放、分帧解析、中断传播，配套 Demo、单测与部署文档。

它证明的是**工程化与表达能力**，不是业务规模。
