from contextlib import asynccontextmanager

import asyncpg
from fastapi import Request

from app.core.config import DATABASE_URL, PROJECT_DIR
from app.core.security import require_secret


@asynccontextmanager
async def lifespan(app):
    if not DATABASE_URL:
        raise RuntimeError("Укажите DATABASE_URL в файле .env")
    require_secret()
    async with asyncpg.create_pool(DATABASE_URL, min_size=1, max_size=5) as pool:
        async with pool.acquire() as connection, connection.transaction():
            await connection.execute((PROJECT_DIR / "init.sql").read_text(encoding="utf-8"))
        app.state.pool = pool
        yield


async def get_pool(request: Request) -> asyncpg.Pool:
    return request.app.state.pool
