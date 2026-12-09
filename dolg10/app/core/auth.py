from datetime import datetime, timedelta, timezone

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import VerificationError, InvalidHashError
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlmodel import Session

from app.core.config import JWT_SECRET
from app.db.session import get_session
from app.models.employee import Employee

hasher = PasswordHasher()
bearer = HTTPBearer(auto_error=False)


def verify_password(password: str, password_hash: str) -> bool:
    try:
        return hasher.verify(password_hash, password)
    except (VerificationError, InvalidHashError):
        return False


def create_token(employee: Employee) -> str:
    now = datetime.now(timezone.utc)
    return jwt.encode({"sub": str(employee.id), "iat": now, "exp": now + timedelta(hours=1)},
                      JWT_SECRET, algorithm="HS256")


def get_current_user(credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
                     session: Session = Depends(get_session)) -> Employee:
    error = HTTPException(401, "Учетные данные не были предоставлены или токен недействителен",
                          headers={"WWW-Authenticate": "Bearer"})
    if credentials is None:
        raise error
    try:
        payload = jwt.decode(credentials.credentials, JWT_SECRET, algorithms=["HS256"],
                             options={"require": ["sub", "exp", "iat"]})
        employee_id = int(payload["sub"])
    except (jwt.InvalidTokenError, ValueError, TypeError):
        raise error
    employee = session.get(Employee, employee_id)
    if employee is None or employee.role not in ("manager", "admin"):
        raise error
    return employee


def require_admin(employee: Employee = Depends(get_current_user)) -> Employee:
    if employee.role != "admin":
        raise HTTPException(403, "У вас недостаточно прав для этой операции")
    return employee
