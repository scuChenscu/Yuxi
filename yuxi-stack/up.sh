#!/usr/bin/env bash
# Yuxi Stack 启动脚本：PG → Redis → API
set -euo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"
API_IMAGE="yuxi-api:0.7.0"

echo "── 1/5 启动 PostgreSQL ──"
( cd "$ROOT/1-postgres" && docker compose up -d )

echo "── 2/5 启动 Redis ──"
( cd "$ROOT/2-redis" && docker compose up -d )

echo "── 3/5 等待基础设施就绪 ──"
for i in $(seq 1 30); do
  if docker exec yuxi-postgres pg_isready -U postgres -d yuxi >/dev/null 2>&1 \
     && docker exec yuxi-redis redis-cli ping >/dev/null 2>&1; then
    echo "  ✅ PG + Redis 就绪"
    break
  fi
  if [ "$i" -eq 30 ]; then
    echo "  ❌ 基础设施 60s 内未就绪，请检查 docker logs yuxi-postgres / yuxi-redis" >&2
    exit 1
  fi
  sleep 2
done

echo "── 4/5 构建并启动 API ──"
cd "$ROOT/3-api"
docker build -t "$API_IMAGE" .
docker rm -f yuxi-api >/dev/null 2>&1 || true
docker run -d \
  --name yuxi-api \
  -p 5050:5050 \
  --add-host=host.docker.internal:host-gateway \
  --restart unless-stopped \
  "$API_IMAGE" >/dev/null

echo "── 5/5 启动 Web（dev 模式）──"
( cd "$ROOT/4-web" && docker compose up -d )

echo
echo "── ✅ 全部启动完成 ──"
docker ps --filter "name=yuxi-" --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"
echo
echo "前端:           http://localhost:5173"
echo "查看 API 日志:  docker logs -f yuxi-api"
echo "查看 Web 日志:  docker logs -f yuxi-web"
echo "API 健康检查:    curl http://localhost:5050/api/system/health"
