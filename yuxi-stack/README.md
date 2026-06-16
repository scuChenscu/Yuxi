# yuxi-stack · 4 项目 monorepo

把 Yuxi 平台拆成 4 个**完全独立**的子项目，便于学习、独立部署、单独维护。每个子项目内自带 `Dockerfile` / `docker-compose.yml` / `.env.example` / `README.md`，没有任何源码或配置交叉。

```
yuxi-stack/
├── 1-postgres/    PostgreSQL 16          基础设施 · 数据持久层
├── 2-redis/       Redis 7-alpine         基础设施 · 队列与流
├── 3-api/         FastAPI + LangGraph    业务后端 · 含内嵌 arq Worker
└── 4-web/         Vue 3 + Vite           业务前端 · SPA
```

## 通信拓扑

```
浏览器
   │ HTTP :5173                           HTTP / SSE :5050
   ▼                                       ▼
┌──────────┐                       ┌────────────────────────────────┐
│  4-web   │                       │  3-api（含内嵌 arq Worker）    │
│  vite    │                       │       │           ▲             │
│ dev srv  │                       │       │ asyncpg   │ RESP/Stream │
└──────────┘                       └───────┼───────────┼─────────────┘
                                           ▼           ▼
                                    ┌──────────┐  ┌──────────┐
                                    │1-postgres│  │ 2-redis  │
                                    │  :5432   │  │  :6379   │
                                    └──────────┘  └──────────┘
```

> 业务侧通过 `host.docker.internal:port`（同机）或 `<deps 主机 IP>:port`（跨机）访问基础设施；4 个项目用各自的 docker network，**互不串扰**。

## 启动顺序

```bash
# 同机最简启动
cd 1-postgres && cp .env.example .env && docker compose up -d && cd ..
cd 2-redis    && cp .env.example .env && docker compose up -d && cd ..
cd 3-api      && cp .env.example .env && docker compose up -d && cd ..
cd 4-web      && cp .env.example .env && docker compose up -d && cd ..

# 浏览器访问 http://localhost:5173
```

## 各项目对照表

| 项目 | 镜像/版本 | 暴露端口 | 数据卷 | 关键依赖 |
|---|---|---|---|---|
| 1-postgres | `postgres:16` | 5432 | `./data/` | — |
| 2-redis | `redis:7-alpine` | 6379 | `./data/` | — |
| 3-api | 自构建 `python:3.12-slim` + `uv` | 5050 | `./data/saves/`、`./data/models/` | 1-postgres、2-redis |
| 4-web | 自构建 `node:24-alpine` | 5173 | — | 3-api（运行时被浏览器访问） |

## 跨机部署

任何一对组合都支持跨机：

| 场景 | 怎么做 |
|---|---|
| deps 在机 A，业务在机 B | A 跑 1-postgres、2-redis；B 的 `3-api/.env` 中 `POSTGRES_URL` `REDIS_URL` 改为 A 的 IP |
| api 在机 X，web 在机 Y | X 跑 3-api；Y 的 `4-web/.env` 中 `VITE_API_URL` 改为 X 的 IP |

## 学习路径建议

1. **从 1-postgres / 2-redis 起步**：理解最小基础设施单元，看清 healthcheck 和数据卷设计
2. **再读 3-api**：学习 FastAPI lifespan、LangGraph checkpointer、内嵌 arq Worker、SSE 流式
3. **最后看 4-web**：理解前端如何与 SSE 协作做实时聊天
4. **进阶**：把 4 个子项目挪到不同主机，体会跨机部署如何只靠环境变量就能完成

每个子项目的 README 里都有"学习要点"小节，建议带着问题读。
