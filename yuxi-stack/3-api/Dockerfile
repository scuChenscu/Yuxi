# 使用轻量级Python基础镜像
FROM python:3.12-slim
COPY --from=ghcr.io/astral-sh/uv:0.7.2 /uv /uvx /bin/

WORKDIR /app

ENV TZ=Asia/Shanghai \
    UV_PROJECT_ENVIRONMENT="/usr/local" \
    UV_COMPILE_BYTECODE=1 \
    DEBIAN_FRONTEND=noninteractive

# 时区 + apt 镜像源 + 重试
RUN set -ex \
    && ln -snf /usr/share/zoneinfo/$TZ /etc/localtime && echo $TZ > /etc/timezone \
    && sed -i 's|deb.debian.org|mirrors.aliyun.com|g' /etc/apt/sources.list.d/debian.sources \
    && sed -i 's|security.debian.org/debian-security|mirrors.aliyun.com/debian-security|g' /etc/apt/sources.list.d/debian.sources \
    && echo 'Acquire::Retries "10";' > /etc/apt/apt.conf.d/80-retries \
    && echo 'Acquire::http::Timeout "120";' >> /etc/apt/apt.conf.d/80-retries \
    && echo 'Acquire::https::Timeout "120";' >> /etc/apt/apt.conf.d/80-retries

# 系统依赖（asyncpg 需 libpq5；curl 给 healthcheck）
RUN apt-get update \
    && apt-get install -y --no-install-recommends --fix-missing \
        curl \
        libpq5 \
    && rm -rf /var/lib/apt/lists/*

# 项目依赖（先复制配置 + package，再 uv sync 充分利用层缓存）
COPY ./pyproject.toml /app/pyproject.toml
COPY ./.python-version /app/.python-version
COPY ./uv.lock /app/uv.lock
COPY ./package /app/package

RUN --mount=type=cache,target=/root/.cache/uv \
    UV_HTTP_TIMEOUT=600 \
    UV_CONCURRENT_DOWNLOADS=4 \
    uv sync --group test --no-dev --frozen

ENV PATH="/app/.venv/bin:$PATH"

# 复制 server 代码
COPY ./server /app/server

# 容器内监听端口；docker run -p 时映射到宿主机
EXPOSE 5050

# 健康检查（与原 docker-compose healthcheck 一致）
HEALTHCHECK --interval=30s --timeout=15s --start-period=180s --retries=8 \
    CMD curl -f http://localhost:5050/api/system/health || exit 1

# 默认启动命令（生产用，无 --reload；开发热重载请用 docker run 覆盖 CMD）
CMD ["uv", "run", "--no-sync", "--no-dev", \
     "uvicorn", "server.main:app", \
     "--host", "0.0.0.0", "--port", "5050"]
