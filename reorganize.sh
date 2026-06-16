#!/usr/bin/env bash
# reorganize.sh
# 把现有 backend/ web/ docker/ 物理搬迁到 yuxi-stack/3-api、yuxi-stack/4-web。
# 使用 git mv 保留提交历史；不存在的路径自动跳过。
#
# 运行：
#   bash reorganize.sh        # 演练：仅打印将要执行的命令
#   bash reorganize.sh --do   # 真正执行
#
# 完成后建议：
#   git status        # 检查搬迁结果
#   git commit -m "refactor: 拆分为 yuxi-stack 4 个独立项目"

set -e

DRY=1
[ "$1" = "--do" ] && DRY=0

run() {
  if [ "$DRY" = "1" ]; then
    echo "[dry] $*"
  else
    echo "[run] $*"
    eval "$@"
  fi
}

mv_if_exists() {
  local src="$1"
  local dst="$2"
  local parent
  parent="$(dirname "$dst")"
  if [ -e "$src" ]; then
    run "mkdir -p \"$parent\" && mv \"$src\" \"$dst\""
  else
    echo "[skip] $src （不存在）"
  fi
}

rm_if_exists() {
  local target="$1"
  if [ -e "$target" ]; then
    run "rm -rf \"$target\""
  else
    echo "[skip] $target （不存在）"
  fi
}

echo "=== 1. backend/ → yuxi-stack/3-api/ ==="
mv_if_exists "backend/server"          "yuxi-stack/3-api/server"
mv_if_exists "backend/package"         "yuxi-stack/3-api/package"
mv_if_exists "backend/scripts"         "yuxi-stack/3-api/scripts"
mv_if_exists "backend/test"            "yuxi-stack/3-api/test"
mv_if_exists "backend/pyproject.toml"  "yuxi-stack/3-api/pyproject.toml"
mv_if_exists "backend/uv.lock"         "yuxi-stack/3-api/uv.lock"
mv_if_exists "backend/.python-version" "yuxi-stack/3-api/.python-version"
[ -d backend ] && [ -z "$(ls -A backend 2>/dev/null)" ] && run "rmdir backend"

echo
echo "=== 2. web/ → yuxi-stack/4-web/ ==="
mv_if_exists "web/src"               "yuxi-stack/4-web/src"
mv_if_exists "web/public"            "yuxi-stack/4-web/public"
mv_if_exists "web/index.html"        "yuxi-stack/4-web/index.html"
mv_if_exists "web/vite.config.js"    "yuxi-stack/4-web/vite.config.js"
mv_if_exists "web/package.json"      "yuxi-stack/4-web/package.json"
mv_if_exists "web/pnpm-lock.yaml"    "yuxi-stack/4-web/pnpm-lock.yaml"
mv_if_exists "web/eslint.config.js"  "yuxi-stack/4-web/eslint.config.js"
mv_if_exists "web/.prettierrc.json"  "yuxi-stack/4-web/.prettierrc.json"
mv_if_exists "web/.gitignore"        "yuxi-stack/4-web/.gitignore"
[ -d web ] && [ -z "$(ls -A web 2>/dev/null)" ] && run "rmdir web"

echo
echo "=== 3. docker/nginx → yuxi-stack/4-web/nginx ==="
mv_if_exists "docker/nginx" "yuxi-stack/4-web/nginx"

echo
echo "=== 4. 删除已被新 Dockerfile / compose 取代的旧文件 ==="
# Dockerfile（新 Dockerfile 已生成在 3-api/4-web 内）
rm_if_exists "docker/api.Dockerfile"
rm_if_exists "docker/web.Dockerfile"
# 已废弃的镜像（mineru / paddlex / sandbox_provisioner）
rm_if_exists "docker/mineru.Dockerfile"
rm_if_exists "docker/paddlex.Dockerfile"
rm_if_exists "docker/PP-StructureV3.yaml"
rm_if_exists "docker/sandbox_provisioner"
# 镜像导入导出脚本（轻量化部署不再需要）
rm_if_exists "docker/save_docker_images.sh"
rm_if_exists "docker/save_docker_images.ps1"

# 根 compose 已被 yuxi-stack 内 4 份 compose 替代
rm_if_exists "docker-compose.yml"
rm_if_exists "docker-compose.deps.yml"
# 模板已无意义（每个子项目自带 .env.example）
rm_if_exists ".env.template"

echo
echo "=== 5. 提示 ==="
echo "docker/volumes/ （PG/Redis 老数据）保留未动；如需迁移："
echo "  cp -R docker/volumes/postgresql/. yuxi-stack/1-postgres/data/"
echo "  cp -R docker/volumes/redis/.      yuxi-stack/2-redis/data/"
echo
echo "=== 6. 把搬迁结果纳入 git 索引 ==="
echo "脚本使用普通 mv（避免 git 索引一致性问题），跑完后请执行："
echo "  git add -A"
echo "  git status     # 期望看到一堆 renamed:"
echo "  git commit -m 'refactor: 拆分为 yuxi-stack 4 个独立项目'"
echo
[ "$DRY" = "1" ] && echo "（演练模式，未实际执行；加 --do 真跑）"
