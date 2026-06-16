# 3-api · Yuxi 后端

FastAPI HTTP/SSE 服务 + 内嵌 arq Worker 协程（LangGraph 长跑任务）。

## 目录布局

```
3-api/
├── server/             ← FastAPI 入口（routers/、utils/、main.py、worker_main.py）
├── package/            ← yuxi 业务包（agents/services/repositories/models/...）
│   ├── yuxi/
│   ├── pyproject.toml  ← package 自己的元信息
│   └── ...
├── scripts/            ← 一次性脚本（seed_initial_users.py 等）
├── test/               ← pytest 测试套件
├── pyproject.toml      ← 顶层项目元信息（依赖 yuxi 包：path = "package", editable = true）
├── uv.lock
├── .python-version
├── Dockerfile
├── docker-compose.yml
├── .env.example
└── data/               ← 运行时产物（saves/、models/）
```

## 启动 / 停止

```bash
cp .env.example .env       # 首次：检查并填写 .env（特别是 POSTGRES_URL / REDIS_URL）
docker compose up -d       # 构建 + 启动（首次约 5~10 分钟）
docker compose logs -f api

docker compose down
docker compose down -v     # 同时清 nltk_data 卷
```

健康检查：`curl http://localhost:5050/api/system/health`

## 通信对端

| 对端 | 协议 | 默认地址 |
|---|---|---|
| 1-postgres | `postgresql+asyncpg` | `host.docker.internal:5432` |
| 2-redis | RESP / Stream | `host.docker.internal:6379` |
| 4-web 容器 | HTTP / SSE | `:5050`（通过 web 容器内的 `VITE_API_URL=http://api:5050` 反向代理） |
| 浏览器（直连） | HTTP / SSE | `http://<本机>:5050` |

> **跨机部署**：把 `.env` 里的 `POSTGRES_URL` / `REDIS_URL` 中的 `host.docker.internal` 替换成 deps 主机的真实 IP。

## 内部架构（学习要点）

```
                   ┌─────────────── api 容器（单进程） ───────────────┐
                   │                                                   │
浏览器 ──HTTP──▶  │  FastAPI HTTP handler                              │
                   │       │                                            │
                   │       │ enqueue_job (arq client)                   │
                   │       ▼                                            │
                   │  ┌──────────────┐                                  │
                   │  │ Redis 队列   │ ◀── 同进程 lifespan 协程拉任务  │
                   │  └──────────────┘            │                     │
                   │                              ▼                     │
                   │                      LangGraph 执行                │
                   │                              │ (AsyncPostgresSaver)│
                   │                              ▼                     │
                   │                          PostgreSQL                │
                   │                              │                     │
                   │  SSE handler ◀── XREAD ── Redis Stream             │
                   │       ▲                      ▲                     │
浏览器 ◀──SSE──── │       │                      │ 写流式事件          │
                   └────────────────────────────────────────────────────┘
```

- **`server/main.py`**：FastAPI 入口，注册路由 + lifespan（lifespan 内会启动内嵌 arq Worker 协程）
- **`server/worker_main.py`**：独立 Worker 启动入口（保留作未来"再拆出独立 worker 容器"的兜底，**当前 compose 不使用**）
- **`package/yuxi/agents/`**：LangGraph 内置智能体
- **`package/yuxi/services/`**：业务编排层
- **`package/yuxi/repositories/`**：数据访问层（asyncpg）

## 测试

```bash
docker compose exec api uv run pytest backend/test/unit -q
docker compose exec api uv run pytest backend/test/integration -q
```

或本地（需先 `cd 3-api && uv sync`）：

```bash
uv run pytest test/unit -q
```
