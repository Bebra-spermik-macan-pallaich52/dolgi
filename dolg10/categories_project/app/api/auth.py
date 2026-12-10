from secrets import token_urlsafe
from typing import Annotated

import asyncpg
from fastapi import APIRouter, Depends, HTTPException, Request, Security
from fastapi.concurrency import run_in_threadpool
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.core.security import create_access_token, hash_password, token_admin_id, unauthorized, verify_password
from app.db.database import get_pool
from app.schemas.auth import AdminSetup, Login, Token

router = APIRouter(prefix="/api/auth", tags=["Авторизация"])
bearer = HTTPBearer(auto_error=False)
Pool = Annotated[asyncpg.Pool, Depends(get_pool)]
dummy_hash = hash_password(token_urlsafe())


async def admin_required(
    pool: Pool,
    credentials: Annotated[HTTPAuthorizationCredentials | None, Security(bearer)],
):
    if credentials is None:
        raise unauthorized()
    admin_id = token_admin_id(credentials.credentials)
    if admin_id != 1 or not await pool.fetchval("SELECT id FROM administrators WHERE id = 1"):
        raise unauthorized("Администратор не найден")


@router.post("/setup", status_code=201, summary="Создать первого администратора")
async def setup(data: AdminSetup, request: Request, pool: Pool):
    if (
        request.client is None
        or request.client.host not in {"127.0.0.1", "::1"}
        or request.url.hostname not in {"127.0.0.1", "::1", "localhost"}
    ):
        raise HTTPException(403, "Настройка доступна только на этом компьютере")
    if await pool.fetchval("SELECT id FROM administrators WHERE id = 1"):
        raise HTTPException(409, "Администратор уже создан")
    password_hash = await run_in_threadpool(hash_password, data.password)
    created = await pool.fetchval(
        """
        INSERT INTO administrators (id, username, password_hash)
        VALUES (1, $1, $2) ON CONFLICT (id) DO NOTHING RETURNING username
        """,
        data.username,
        password_hash,
    )
    if created is None:
        raise HTTPException(409, "Администратор уже создан")
    return {"username": created}


@router.post("/login", response_model=Token, summary="Войти")
async def login(data: Login, pool: Pool):
    password_hash = await pool.fetchval(
        "SELECT password_hash FROM administrators WHERE username = $1", data.username
    )
    verified = await run_in_threadpool(verify_password, data.password, password_hash or dummy_hash)
    if password_hash is None or not verified:
        raise unauthorized("Неверный логин или пароль")
    return Token(access_token=create_access_token(1))
