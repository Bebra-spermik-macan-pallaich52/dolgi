from typing import Annotated

import asyncpg
from fastapi import APIRouter, Depends, Path

from app.api.auth import admin_required
from app.controllers import categories
from app.db.database import get_pool
from app.schemas.category import Category, CategoryCreate, CategoryName

router = APIRouter(prefix="/api/categories", tags=["Категории"])
Pool = Annotated[asyncpg.Pool, Depends(get_pool)]


@router.get("", response_model=list[Category], summary="Список категорий")
async def list_categories(pool: Pool):
    return await categories.list_categories(pool)


@router.get("/find/{name}", response_model=list[Category], summary="Поиск по названию")
async def find_categories(name: CategoryName, pool: Pool):
    return await categories.find_categories(pool, name)


@router.get("/{id}", response_model=Category, summary="Категория по ID")
async def get_category(id: Annotated[int, Path(gt=0, le=2147483647)], pool: Pool):
    return await categories.get_category(pool, id)


@router.post(
    "", response_model=Category, status_code=201,
    dependencies=[Depends(admin_required)], summary="Добавить категорию",
)
async def create_category(data: CategoryCreate, pool: Pool):
    return await categories.create_category(pool, data)
