from fastapi import HTTPException
from sqlalchemy import func, insert, select
from sqlalchemy.exc import IntegrityError
from sqlmodel.ext.asyncio.session import AsyncSession

from app.models.category import Category
from app.schemas.category import CategoryCreate

table = Category.__table__


async def list_categories(session: AsyncSession):
    result = await session.execute(select(table).order_by(table.c.id))
    return [dict(row) for row in result.mappings()]


async def get_category(session: AsyncSession, category_id: int):
    result = await session.execute(select(table).where(table.c.id == category_id))
    row = result.mappings().one_or_none()
    if row is None:
        raise HTTPException(404, "Категория не найдена")
    return dict(row)


async def find_categories(session: AsyncSession, name: str):
    match = func.strpos(func.lower(table.c.name), func.lower(name)) > 0
    result = await session.execute(select(table).where(match).order_by(table.c.id))
    return [dict(row) for row in result.mappings()]


async def create_category(session: AsyncSession, data: CategoryCreate):
    statement = insert(table).values(**data.model_dump()).returning(*table.c)
    try:
        result = await session.execute(statement)
        category = dict(result.mappings().one())
        await session.commit()
    except IntegrityError as exc:
        await session.rollback()
        if getattr(exc.orig, "sqlstate", None) == "23503":
            raise HTTPException(404, "Родительская категория не найдена") from None
        raise
    return category
