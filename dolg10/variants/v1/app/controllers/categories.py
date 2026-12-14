from fastapi import HTTPException
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.models.category import Category
from app.schemas.category import CategoryCreate


async def list_categories(session: AsyncSession):
    result = await session.exec(select(Category).order_by(Category.id))
    return result.all()


async def get_category(session: AsyncSession, category_id: int):
    category = await session.get(Category, category_id)
    if category is None:
        raise HTTPException(404, "Категория не найдена")
    return category


async def find_categories(session: AsyncSession, name: str):
    query = (
        select(Category)
        .where(func.strpos(func.lower(Category.name), func.lower(name)) > 0)
        .order_by(Category.id)
    )
    result = await session.exec(query)
    return result.all()


async def create_category(session: AsyncSession, data: CategoryCreate):
    category = Category.model_validate(data)
    session.add(category)
    try:
        await session.commit()
    except IntegrityError as exc:
        await session.rollback()
        if getattr(exc.orig, "sqlstate", None) == "23503":
            raise HTTPException(404, "Родительская категория не найдена") from None
        raise
    return category
