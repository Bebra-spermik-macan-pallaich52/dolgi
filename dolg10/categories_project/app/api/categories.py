from typing import Annotated

from fastapi import APIRouter, Depends, Path

from app.api.auth import admin_required
from app.controllers import categories
from app.db.session import DatabaseSession
from app.schemas.category import Category, CategoryCreate, CategoryName

router = APIRouter(prefix="/api/categories", tags=["Категории"])


@router.get("", response_model=list[Category], summary="Список категорий")
async def list_categories(session: DatabaseSession):
    return await categories.list_categories(session)


@router.get("/find/{name}", response_model=list[Category], summary="Поиск по названию")
async def find_categories(name: CategoryName, session: DatabaseSession):
    return await categories.find_categories(session, name)


@router.get("/{id}", response_model=Category, summary="Категория по ID")
async def get_category(id: Annotated[int, Path(gt=0, le=2147483647)], session: DatabaseSession):
    return await categories.get_category(session, id)


@router.post(
    "", response_model=Category, status_code=201,
    dependencies=[Depends(admin_required)], summary="Добавить категорию",
)
async def create_category(data: CategoryCreate, session: DatabaseSession):
    return await categories.create_category(session, data)
