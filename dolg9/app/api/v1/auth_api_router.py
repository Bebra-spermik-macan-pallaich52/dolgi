from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Security
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.controllers.auth_controller import authenticate
from app.core.security import create_access_token, token_profile_id, unauthorized
from app.db.session import DatabaseSession
from app.models import Profile
from app.schemas.auth import LoginRequest, ProfileRead, Token

router = APIRouter(prefix="/auth", tags=["Авторизация"])
bearer = HTTPBearer(auto_error=False)


def current_profile(
    session: DatabaseSession,
    credentials: Annotated[HTTPAuthorizationCredentials | None, Security(bearer)],
):
    if credentials is None:
        raise unauthorized()
    profile = session.get(Profile, token_profile_id(credentials.credentials))
    if profile is None:
        raise unauthorized("Пользователь не найден")
    if profile.role not in {"manager", "admin"}:
        raise HTTPException(403, "У вас недостаточно прав")
    return profile


def admin_access(detail):
    def require_admin(profile: UserProfile):
        if profile.role != "admin":
            raise HTTPException(403, detail)
        return profile

    return Depends(require_admin)


UserProfile = Annotated[Profile, Depends(current_profile)]


@router.post("/login", response_model=Token)
def login(data: LoginRequest, session: DatabaseSession):
    profile = authenticate(session, data.username, data.password)
    if profile is None:
        raise unauthorized("Неверный логин или пароль")
    return {"access_token": create_access_token(profile.id), "role": profile.role}


@router.get("/me", response_model=ProfileRead)
def me(profile: UserProfile):
    return profile
