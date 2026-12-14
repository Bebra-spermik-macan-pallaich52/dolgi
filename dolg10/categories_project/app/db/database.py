from contextlib import asynccontextmanager

from sqlalchemy.engine import make_url
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlmodel import SQLModel
from sqlmodel.ext.asyncio.session import AsyncSession

from app.core.config import DATABASE_URL
from app.core.security import require_secret
from app.models.administrator import Administrator
from app.models.category import Category


async def init_db(engine):
    async with engine.begin() as connection:
        await connection.run_sync(SQLModel.metadata.create_all)


@asynccontextmanager
async def lifespan(app):
    if not DATABASE_URL:
        raise RuntimeError("Укажите DATABASE_URL в файле .env")
    require_secret()
    url = make_url(DATABASE_URL)
    if url.get_backend_name() not in {"postgres", "postgresql"}:
        raise RuntimeError("Укажите адрес PostgreSQL в DATABASE_URL")
    engine = create_async_engine(url.set(drivername="postgresql+asyncpg"), pool_pre_ping=True)
    app.state.session_factory = async_sessionmaker(
        engine, class_=AsyncSession, expire_on_commit=False
    )
    try:
        await init_db(engine)
        yield
    finally:
        await engine.dispose()
