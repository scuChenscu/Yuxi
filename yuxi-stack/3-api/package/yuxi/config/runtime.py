"""运行时常量。

直接写死的静态值，需要改就改这里。
业务代码现仍各自 os.getenv，本模块作为单一权威清单，后续逐步迁移。
"""

# ---- 运行环境 ----
RUNNING_IN_DOCKER = True
YUXI_ENV = "development"

# ---- 基础设施连接（同机用 host.docker.internal；跨机改 deps 主机 IP/域名） ----
POSTGRES_URL = "postgresql+asyncpg://postgres:postgres@host.docker.internal:5432/yuxi"
REDIS_URL = "redis://host.docker.internal:6379/0"

# ---- 模型超时（秒） ----
EMBEDDING_TIMEOUT = 600
LLM_TIMEOUT = 600

# ---- Run Queue / arq Worker（秒） ----
RUN_CANCEL_KEY_TTL_SECONDS = 1800
RUN_EVENTS_STREAM_TTL_SECONDS = 7200
RUN_EVENTS_STREAM_MAXLEN = 0
RUN_CANCEL_CHANNEL = "run:cancel:ch"

# ---- 网络代理白名单（内网网关 host 需加入）----
NO_PROXY = "localhost,127.0.0.1,host.docker.internal,api.siliconflow.cn,YOUR_INTERNAL_LLM_HOST"

# ---- 服务端口 ----
API_PORT = 5050

# ---- 凭证（来自 secrets.py，不进 git；运行时自动注入到 env）----
import os as _os  # noqa: E402

from yuxi.config.secrets import (  # noqa: E402
    INTERNAL_LLM_API_KEY,
    SILICONFLOW_API_KEY,
)

if SILICONFLOW_API_KEY:
    _os.environ.setdefault("SILICONFLOW_API_KEY", SILICONFLOW_API_KEY)
if INTERNAL_LLM_API_KEY:
    _os.environ.setdefault("INTERNAL_LLM_API_KEY", INTERNAL_LLM_API_KEY)
