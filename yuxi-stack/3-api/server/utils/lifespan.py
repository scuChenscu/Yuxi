import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver

from yuxi import get_version
from yuxi.models.providers.service import ensure_builtin_model_providers_in_db
from yuxi.services.run_queue_service import close_queue_clients, get_redis_client
from yuxi.services.run_worker import WorkerSettings
from yuxi.services.task_service import tasker
from yuxi.storage.postgres.manager import pg_manager
from yuxi.utils import logger


@asynccontextmanager
async def lifespan(app: FastAPI):
    """FastAPI lifespan 事件管理器（轻量化版本）。

    职责（仅保留内部专用查询型 Agent 必需的能力）：
    - PostgreSQL 连接 + 业务/Schema 表初始化
    - LangGraph PG checkpointer 表 setup
    - 内置默认 Agent 与模型供应商种子数据
    - Run 队列 Redis 预热
    - 内置任务队列 (asyncio + PG 持久化) 启动 / 关停
    - arq Worker 协程内嵌运行（与 api 进程合并，避免独立 worker 容器）
    """
    # 初始化数据库连接
    try:
        pg_manager.initialize()
        await pg_manager.create_tables()
        await pg_manager.ensure_business_schema()
    except Exception as e:
        logger.error(f"Failed to initialize database during startup: {e}")

    # 确保内置默认 Agent 存在
    try:
        from yuxi.repositories.agent_repository import AgentRepository

        async with pg_manager.get_async_session_context() as session:
            repository = AgentRepository(session)
            await repository.ensure_default_agent()
    except Exception as e:
        logger.error(f"Failed to ensure default agent during startup: {e}")

    # 初始化内置模型供应商配置
    try:
        async with pg_manager.get_async_session_context() as session:
            await ensure_builtin_model_providers_in_db(session)
    except Exception as e:
        logger.error(f"Failed to ensure builtin model providers during startup: {e}")

    # 初始化模型缓存（v2 模型选择使用）
    try:
        from yuxi.models.providers.cache import model_cache
        from yuxi.models.providers.service import get_all_model_providers

        async with pg_manager.get_async_session_context() as session:
            providers = await get_all_model_providers(session)
            model_cache.rebuild(providers)
    except Exception as e:
        logger.error(f"Failed to initialize model cache during startup: {e}")

    # 预热 Redis（run 队列）
    try:
        redis = await get_redis_client()
        await redis.ping()
    except Exception as e:
        logger.warning(f"Run queue redis unavailable on startup: {e}")

    # LangGraph checkpointer 建表
    try:
        checkpointer = AsyncPostgresSaver(pg_manager.langgraph_pool)
        await checkpointer.setup()
        logger.info("LangGraph Checkpoint tables verified/created")
    except Exception as e:
        logger.error(f"Failed to setup LangGraph checkpointer tables: {e}")

    # 启动内置任务队列（asyncio 协程，单进程内嵌）
    await tasker.start()

    # 启动 arq Worker 协程（嵌入 api 进程，无需独立 worker 容器）
    arq_worker = None
    arq_worker_task: asyncio.Task | None = None
    if WorkerSettings.redis_settings is not None:
        try:
            from arq.worker import create_worker

            arq_worker = create_worker(WorkerSettings)
            arq_worker_task = asyncio.create_task(
                arq_worker.async_run(), name="arq-worker"
            )
            logger.info("arq Worker embedded in api lifespan started")
        except Exception as e:
            logger.error(f"Failed to start embedded arq worker: {e}")
    else:
        logger.warning("arq Worker disabled: redis_settings unavailable")

    logger.info(f"""

░██     ░██                       ░██
 ░██   ░██
  ░██ ░██   ░██    ░██ ░██    ░██ ░██
   ░████    ░██    ░██  ░██  ░██  ░██
    ░██     ░██    ░██   ░█████   ░██
    ░██     ░██   ░███  ░██  ░██  ░██
    ░██      ░█████░██ ░██    ░██ ░██  v{get_version()}

    """)
    logger.info("Yuxi backend startup complete")

    yield

    # 关停内嵌 arq Worker
    if arq_worker is not None:
        try:
            await arq_worker.close()
        except Exception as e:
            logger.warning(f"Error closing arq worker: {e}")
    if arq_worker_task is not None:
        arq_worker_task.cancel()
        try:
            await arq_worker_task
        except (asyncio.CancelledError, Exception):
            pass

    await tasker.shutdown()
    await close_queue_clients()
    await pg_manager.close()
