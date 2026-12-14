from secrets import token_urlsafe
from typing import Annotated

from fastapi import APIRouter, HTTPException, Request, Security
from fastapi.concurrency import run_in_threadpool
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from sqlalchemy.dialects.postgresql import insert
from sqlmodel import select

from app.core.security import create_access_token, hash_password, token_admin_id, unauthorized, verify_password
from app.db.session import DatabaseSession
from app.models.administrator import Administrator
from app.schemas.auth import AdminSetup, Login, Token

router = APIRouter(prefix="/api/auth", tags=["Авторизация"])
bearer = HTTPBearer(auto_error=False)
dummy_hash = hash_password(token_urlsafe())


async def admin_required(
    session: DatabaseSession,
    credentials: Annotated[HTTPAuthorizationCredentials | None, Security(bearer)],
):
    if credentials is None:
        raise unauthorized()
    admin_id = token_admin_id(credentials.credentials)
    if admin_id != 1 or await session.get(Administrator, admin_id) is None:
        raise unauthorized("Администратор не найден")


@router.post("/setup", status_code=201, summary="Создать первого администратора")
async def setup(data: AdminSetup, request: Request, session: DatabaseSession):
    if (
        request.client is None
        or request.client.host not in {"127.0.0.1", "::1"}
        or request.url.hostname not in {"127.0.0.1", "::1", "localhost"}
    ):
        raise HTTPException(403, "Настройка доступна только на этом компьютере")
    if await session.get(Administrator, 1) is not None:
        raise HTTPException(409, "Администратор уже создан")
    password_hash = await run_in_threadpool(hash_password, data.password)
    statement = (
        insert(Administrator)
        .values(id=1, username=data.username, password_hash=password_hash)
        .on_conflict_do_nothing(index_elements=[Administrator.id])
        .returning(Administrator.username)
    )
    created = await session.scalar(statement)
    await session.commit()
    if created is None:
        raise HTTPException(409, "Администратор уже создан")
    return {"username": created}


@router.post("/login", response_model=Token, summary="Войти")
async def login(data: Login, session: DatabaseSession):
    query = select(Administrator.password_hash).where(Administrator.username == data.username)
    password_hash = (await session.exec(query)).first()
    verified = await run_in_threadpool(verify_password, data.password, password_hash or dummy_hash)
    if password_hash is None or not verified:
        raise unauthorized("Неверный логин или пароль")
    return Token(access_token=create_access_token(1))
