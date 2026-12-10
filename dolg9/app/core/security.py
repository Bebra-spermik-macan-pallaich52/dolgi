from datetime import datetime, timedelta, timezone

from fastapi import HTTPException
from jose import JWTError, jwt
from passlib.context import CryptContext

from app.core.config import ACCESS_TOKEN_EXPIRE_MINUTES, SECRET_KEY

password_context = CryptContext(schemes=["argon2"], deprecated="auto")
ALGORITHM = "HS256"


def hash_password(password: str) -> str:
    return password_context.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    return password_context.verify(password, password_hash)


def require_secret() -> str:
    secret = SECRET_KEY
    if len(secret.encode()) < 32:
        raise RuntimeError("Укажите SECRET_KEY длиной от 32 байт в файле .env")
    return secret


def unauthorized(detail="Учетные данные не были предоставлены"):
    return HTTPException(401, detail, headers={"WWW-Authenticate": "Bearer"})


def create_access_token(profile_id: int) -> str:
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(profile_id),
        "iat": now,
        "exp": now + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
        "type": "access",
    }
    return jwt.encode(payload, require_secret(), algorithm=ALGORITHM)


def token_profile_id(token: str) -> int:
    secret = require_secret()
    try:
        payload = jwt.decode(
            token, secret, algorithms=[ALGORITHM],
            options={"require_exp": True, "require_sub": True},
        )
        if payload.get("type") != "access":
            raise ValueError
        return int(payload["sub"])
    except (JWTError, ValueError):
        raise unauthorized("Недействительный или просроченный токен") from None
