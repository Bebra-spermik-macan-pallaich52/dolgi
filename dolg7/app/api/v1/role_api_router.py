from fastapi import APIRouter, HTTPException, Query

from app.api.v1.schemas import DbSession, RecordId, RoleInput, RoleName, RoleOutput
from app.controllers import RoleController
from app.models import Role

router = APIRouter(prefix="/roles", tags=["Роли"])


@router.get("/", response_model=list[RoleOutput])
def list_roles(session: DbSession):
    return RoleController.get_all_roles(session)


@router.post("/", response_model=RoleOutput, status_code=201)
def create_role(body: RoleInput, session: DbSession):
    role = RoleController.add_role(Role(**body.model_dump()), session)
    if role is None:
        raise HTTPException(409, "Роль с таким названием уже существует")
    return role


@router.get("/by-name", response_model=RoleOutput)
def get_role_by_name(name_role: RoleName, session: DbSession):
    role = RoleController.get_role_by_name(name_role, session)
    if role is None:
        raise HTTPException(404, "Роль не найдена")
    return role


@router.get("/count")
def count_roles(session: DbSession) -> dict[str, int]:
    return {"count": RoleController.count_roles(session)}


@router.get("/page", response_model=list[RoleOutput])
def page_roles(session: DbSession, offset: int = Query(0, ge=0), limit: int = Query(10, ge=0)):
    return RoleController.get_roles_paginated(offset, limit, session)


@router.get("/search", response_model=list[RoleOutput])
def search_roles(substring: str, session: DbSession):
    return RoleController.search_roles(substring, session)


@router.get("/sorted", response_model=list[RoleOutput])
def sorted_roles(session: DbSession, descending: bool = False):
    return RoleController.get_roles_sorted(descending, session)


@router.get("/{role_id}", response_model=RoleOutput)
def get_role(role_id: RecordId, session: DbSession):
    role = RoleController.get_role_by_id(role_id, session)
    if role is None:
        raise HTTPException(404, "Роль не найдена")
    return role


@router.put("/{role_id}", response_model=RoleOutput)
def update_role(role_id: RecordId, body: RoleInput, session: DbSession):
    role = RoleController.update_role(role_id, Role(**body.model_dump()), session)
    if role is not None:
        return role
    get_role(role_id, session)
    raise HTTPException(409, "Роль с таким названием уже существует")


@router.delete("/{role_id}")
def delete_role(role_id: RecordId, session: DbSession) -> dict[str, str]:
    if not RoleController.delete_role(role_id, session):
        get_role(role_id, session)
        raise HTTPException(409, "Эта роль назначена профилям")
    return {"message": f"Роль с id={role_id} удалена"}


@router.delete("/")
def delete_all_roles(session: DbSession) -> dict[str, int]:
    return {"deleted": RoleController.delete_all_roles(session)}
