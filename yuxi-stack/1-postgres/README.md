# 1-postgres · PostgreSQL 16

Yuxi 平台的业务库与 LangGraph checkpointer 共用此实例。

## 职责

| 用途 | 表 / Schema |
|---|---|
| 业务数据 | 用户、部门、agent 配置、对话/消息、模型供应商等 |
| LangGraph 持久化 | `checkpoints`, `checkpoint_blobs`, `checkpoint_writes` |
| arq 任务队列状态 | （实际跑在 Redis，但任务结果落 PG） |

## 启动 / 停止

```bash
cp .env.example .env       # 首次
docker compose up -d
docker compose logs -f postgres

docker compose down        # 停止
docker compose down -v     # 停止 + 清数据（慎用）
```

启动后用 `pg_isready` 自检；30 秒内若未就绪会被 healthcheck 标红。

## 通信对端

| 对端 | 协议 | 端口 |
|---|---|---|
| 3-api 容器 | `postgresql+asyncpg` | `host.docker.internal:5432` |
| 跨机部署的 api | 同上 | `<本机 IP>:5432` |

## 数据迁移（可选）

如果你以前在老的 `Yuxi/docker/volumes/postgresql/` 跑过，想保留数据：

```bash
docker compose down
cp -R ../../docker/volumes/postgresql/. ./data/
docker compose up -d
```

## 学习要点

- **`pg_isready` 健康检查**：业务侧 depends_on 的判定依据。
- **数据卷绑定**：`./data:/var/lib/postgresql/data` 是直接 bind mount，比 named volume 更便于备份/迁移。
- **TZ 注入**：让 PG 时区与业务一致，避免 `now()` / `created_at` 错位 8 小时。
- **`POSTGRES_INITDB_ARGS`**（未启用）：首次初始化时的额外参数（如 `--data-checksums`），改这一行得清空 `./data` 重新初始化。
