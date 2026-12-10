import re
from datetime import date
from typing import Annotated

from pydantic import AfterValidator, BaseModel, ConfigDict, Field, field_validator
from pydantic_core import PydanticCustomError

from app.core.validation import Birthday, IssueDate, Phone
from app.schemas.tarif import TarifRead, TarifSummary


def validate_name(value: str) -> str:
    if not 2 <= len(value) <= 50 or not all(part.isalpha() for part in value.split("-")):
        raise PydanticCustomError(
            "value_error.name_format", "Имя должно содержать от 2 до 50 букв и может включать дефис"
        )
    return value


def validate_patronymic(value: str) -> str:
    return validate_name(value) if value else ""


def validate_serial(value: str) -> str:
    if not re.fullmatch(r"[0-9]{4}", value):
        raise PydanticCustomError("value_error.passport_serial", "Серия паспорта должна состоять ровно из 4 цифр")
    return value


def validate_number(value: str) -> str:
    if not re.fullmatch(r"[0-9]{6}", value):
        raise PydanticCustomError("value_error.passport_number", "Номер паспорта должен состоять ровно из 6 цифр")
    return value


Name = Annotated[str, AfterValidator(validate_name)]
Patronymic = Annotated[str, AfterValidator(validate_patronymic)]
PassportSerial = Annotated[str, AfterValidator(validate_serial)]
PassportNumber = Annotated[str, AfterValidator(validate_number)]
TarifId = Annotated[int, Field(gt=0, le=2147483647, strict=True)]


class ClientCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    number_phone: Phone
    lastname: Name
    firstname: Name
    patronymic_name: Patronymic = ""
    date_birthday: Birthday
    pasport_serial: PassportSerial
    pasport_number: PassportNumber
    date_issue: IssueDate
    id_tarif: TarifId | None = None

    @field_validator("date_issue")
    @classmethod
    def validate_dates(cls, issue, info):
        birthday = info.data.get("date_birthday")
        if birthday and issue < birthday:
            raise PydanticCustomError(
                "value_error.date_order", "Дата выдачи паспорта не может быть раньше даты рождения"
            )
        return issue


class ClientPatch(BaseModel):
    model_config = ConfigDict(extra="forbid")

    lastname: Name = Field(default_factory=lambda: None)
    firstname: Name = Field(default_factory=lambda: None)
    patronymic_name: Patronymic = Field(default_factory=lambda: None)
    date_birthday: Birthday = Field(default_factory=lambda: None)
    pasport_serial: PassportSerial = Field(default_factory=lambda: None)
    pasport_number: PassportNumber = Field(default_factory=lambda: None)
    date_issue: IssueDate = Field(default_factory=lambda: None)
    id_tarif: TarifId = Field(default_factory=lambda: None)


class ClientShort(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    number_phone: str
    lastname: str
    firstname: str


class ClientSummary(ClientShort):
    patronymic_name: str | None
    tarif: TarifSummary | None


class ClientRead(ClientSummary):
    date_birthday: date
    pasport_serial: str
    pasport_number: str
    date_issue: date
    tarif: TarifRead | None


class ClientPage(BaseModel):
    total: int
    limit: int
    offset: int
    items: list[ClientSummary]


class ClientBirthday(BaseModel):
    full_name: str
    date_birthday: date
