from fastapi import HTTPException
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.models.category import Category
from app.schemas.category import CategoryCreate


async def list_categories(session: AsyncSession):
    result = await session.stream_scalars(select(Category).order_by(Category.id))
    return await result.all()


async def get_category(session: AsyncSession, category_id: int):
    query = select(Category).where(Category.id == category_id)
    category = await session.scalar(query)
    if category is None:
        raise HTTPException(404, "Категория не найдена")
    return category


async def find_categories(session: AsyncSession, name: str):
    escaped = name.replace("!", "!!").replace("%", "!%").replace("_", "!_")
    match = func.lower(Category.name).like(func.lower(f"%{escaped}%"), escape="!")
    result = await session.stream_scalars(select(Category).where(match).order_by(Category.id))
    return await result.all()


async def create_category(session: AsyncSession, data: CategoryCreate):
    category = Category(**data.model_dump())
    session.add(category)
    try:
        await session.flush()
        await session.refresh(category)
        await session.commit()
    except IntegrityError as exc:
        await session.rollback()
        if getattr(exc.orig, "sqlstate", None) == "23503":
            raise HTTPException(404, "Родительская категория не найдена") from None
        raise
    return category
