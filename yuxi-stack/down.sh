#!/usr/bin/env bash
# Yuxi Stack 停止脚本：API → Redis → PG（反序）
set -euo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"

echo "── 1/4 停止 Web ──"
( cd "$ROOT/4-web" && docker compose down )

echo "── 2/4 停止 API ──"
if docker ps -a --format '{{.Names}}' | grep -q '^yuxi-api$'; then
  docker rm -f yuxi-api >/dev/null
  echo "  ✅ yuxi-api 已停止"
else
  echo "  (yuxi-api 未运行)"
fi

echo "── 3/4 停止 Redis ──"
( cd "$ROOT/2-redis" && docker compose down )

echo "── 4/4 停止 PostgreSQL ──"
( cd "$ROOT/1-postgres" && docker compose down )

echo
echo "── ✅ 全部停止 ──"
echo "数据卷未删除：1-postgres/data, 2-redis/data"
echo "如需彻底清空：rm -rf 1-postgres/data 2-redis/data"
