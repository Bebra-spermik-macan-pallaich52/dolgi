from typing import Literal
from pydantic import ConfigDict, Field as DataField, field_validator
from sqlmodel import Field, SQLModel


class Employee(SQLModel, table=True):
    __tablename__ = "employees"
    id: int | None = Field(default=None, primary_key=True)
    username: str = Field(unique=True, index=True, max_length=50)
    password_hash: str
    role: str
    full_name: str


class EmployeeCreate(SQLModel):
    model_config = ConfigDict(extra="forbid")
    username: str = DataField(min_length=3, max_length=50, pattern=r"^[a-zA-Z0-9_.-]+$")
    password: str = Field(min_length=8, max_length=128)
    role: Literal["manager", "admin"] = "manager"
    full_name: str = Field(min_length=2, max_length=150)


    @field_validator("username", "full_name", mode="before")
    @classmethod
    def strip_text(cls, value):
        return value.strip() if isinstance(value, str) else value


class EmployeeRead(SQLModel):
    id: int
    username: str
    role: Literal["manager", "admin"]
    full_name: str


class Login(SQLModel):
    username: str = Field(min_length=1, max_length=50)
    password: str = Field(min_length=1, max_length=128)


class Token(SQLModel):
    access_token: str
    token_type: str = "bearer"
    role: str
