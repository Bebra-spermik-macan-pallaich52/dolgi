from typing import Annotated

from fastapi import Depends, Path
from pydantic import BaseModel, ConfigDict, Field, HttpUrl, StringConstraints
from sqlmodel import Session

from app.db import get_session

DbSession = Annotated[Session, Depends(get_session)]
RecordId = Annotated[int, Path(gt=0)]
RoleName = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=30)]
Email = Annotated[
    str,
    StringConstraints(strip_whitespace=True, max_length=30, pattern=r"^[^\s@]+@[^\s@]+$"),
]
PersonName = Annotated[str, StringConstraints(max_length=50)]


class InputModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class RoleInput(InputModel):
    name_role: RoleName


class RoleOutput(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id_role: int
    name_role: str


class ProfileFields(BaseModel):
    email: Email
    role_id: int = Field(default=1, gt=0)
    second_name: PersonName | None = None
    first_name: PersonName | None = None
    patronymic: PersonName | None = None


class ProfileCreate(ProfileFields, InputModel):
    password: str = Field(min_length=1, repr=False)


class ProfileUpdate(ProfileFields, InputModel):
    password: str = Field(default="", repr=False)


class ProfileOutput(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id_users: int
    email: str
    role_id: int
    second_name: str | None
    first_name: str | None
    patronymic: str | None


class Credentials(InputModel):
    email: Email
    password: str = Field(min_length=1, repr=False)


class LinkInput(InputModel):
    url: HttpUrl


class LinkOutput(BaseModel):
    code: str
    url: str
    short_url: str
