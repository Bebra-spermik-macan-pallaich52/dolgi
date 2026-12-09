from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from app.core.auth import create_token, get_current_user, verify_password, hasher
from app.db.session import get_session
from app.models.employee import Employee, EmployeeRead, Login, Token

router = APIRouter(prefix="/auth", tags=["Auth"])
dummy_hash = hasher.hash("unused-login-placeholder")


@router.post("/login", response_model=Token)
def login(data: Login, session: Session = Depends(get_session)):
    employee = session.exec(select(Employee).where(Employee.username == data.username)).first()
    valid = verify_password(data.password, employee.password_hash if employee else dummy_hash)
    if employee is None or not valid:
        raise HTTPException(401, "Неверный логин или пароль", headers={"WWW-Authenticate": "Bearer"})
    return Token(access_token=create_token(employee), role=employee.role)


@router.get("/me", response_model=EmployeeRead)
def me(employee: Employee = Depends(get_current_user)):
    return employee
