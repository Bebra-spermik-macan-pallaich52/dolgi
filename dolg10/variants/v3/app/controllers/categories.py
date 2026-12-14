from fastapi import HTTPException
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from sqlmodel.ext.asyncio.session import AsyncSession

from app.schemas.category import CategoryCreate

SELECT_CATEGORY = "SELECT id, name, description, parent_id FROM categories"


async def list_categories(session: AsyncSession):
    result = await session.execute(text(f"{SELECT_CATEGORY} ORDER BY id"))
    return [dict(row) for row in result.mappings()]


async def get_category(session: AsyncSession, category_id: int):
    query = text(f"{SELECT_CATEGORY} WHERE id = :category_id")
    result = await session.execute(query, {"category_id": category_id})
    category = result.mappings().one_or_none()
    if category is None:
        raise HTTPException(404, "Категория не найдена")
    return dict(category)


async def find_categories(session: AsyncSession, name: str):
    query = text(
        f"{SELECT_CATEGORY} WHERE strpos(lower(name), lower(:name)) > 0 ORDER BY id"
    )
    result = await session.execute(query, {"name": name})
    return [dict(row) for row in result.mappings()]


async def create_category(session: AsyncSession, data: CategoryCreate):
    query = text(
        """
        INSERT INTO categories (name, description, parent_id)
        VALUES (:name, :description, :parent_id)
        RETURNING id, name, description, parent_id
        """
    )
    try:
        result = await session.execute(query, data.model_dump())
        category = dict(result.mappings().one())
        await session.commit()
    except IntegrityError as exc:
        await session.rollback()
        if getattr(exc.orig, "sqlstate", None) == "23503":
            raise HTTPException(404, "Родительская категория не найдена") from None
        raise
    return category
