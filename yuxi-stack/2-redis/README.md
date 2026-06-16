# 2-redis · Redis 7-alpine

承担 Yuxi 平台 **api 进程内部** FastAPI handler 与内嵌 arq Worker 协程之间的全部通信。

## 职责（按数据结构维度）

| Key 模式 | 数据结构 | 用途 |
|---|---|---|
| `arq:queue` | List | arq 任务队列（HTTP handler `enqueue_job` → Worker 协程消费） |
| `arq:result:*` | string | arq 任务结果 |
| `run_events:{run_id}` | Stream | LangGraph 流式事件（Worker 写 → SSE 端点 `XREAD` 转发给浏览器） |
| `run_cancel:{run_id}` | string | 取消信号（HTTP handler 设置 → Worker 周期轮询） |
| `model:cache:*` | string | 模型 metadata 缓存 |

## 启动 / 停止

```bash
cp .env.example .env       # 首次
docker compose up -d
docker compose logs -f redis

docker compose down        # 停止
docker compose down -v     # 停止 + 清数据
```

## 通信对端

| 对端 | 协议 | 端口 |
|---|---|---|
| 3-api 容器（api 协程 + 内嵌 Worker 协程） | RESP / Stream | `host.docker.internal:6379` |
| 跨机部署的 api | 同上 | `<本机 IP>:6379` |

## 数据迁移（可选）

```bash
docker compose down
cp -R ../../docker/volumes/redis/. ./data/
docker compose up -d
```

## 学习要点

- **AOF 持久化**：`--appendonly yes` 让 Redis 把每条写命令追加到 `appendonly.aof`，比 RDB 快照更安全（断电最多丢 1 秒数据）。
- **Stream vs Pub/Sub**：Yuxi 选 Stream 是因为可以被消费组重放，浏览器中途断线重连仍能拿到历史事件。
- **`redis-cli ping` 健康检查**：最轻量的探活方式。
- **alpine 镜像**：体积小（~30MB），生产环境建议改为 `redis:7` 完整镜像配合 `redis.conf`。
