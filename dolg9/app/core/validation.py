import re
from datetime import date
from typing import Annotated

from fastapi import Path, Query
from pydantic import AfterValidator, BeforeValidator
from pydantic_core import PydanticCustomError

PHONE_MASK = r"(?:\+7|8)[0-9]{10}"
PREFIX_MASK = r"(?:\+7|8)[0-9]{0,10}"


def validate_phone(value: str) -> str:
    if not re.fullmatch(PHONE_MASK, value):
        raise PydanticCustomError("value_error.phone_format", "Неверный формат номера телефона")
    return value


def validate_prefix(value: str) -> str:
    if not re.fullmatch(PREFIX_MASK, value):
        raise PydanticCustomError("value_error.phone_format", "Неверный формат префикса телефона")
    return value


def parse_date(value):
    if isinstance(value, date) and type(value) is date:
        return value
    if isinstance(value, str) and re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        try:
            return date.fromisoformat(value)
        except ValueError:
            pass
    raise PydanticCustomError("value_error.date_format", "Ожидается дата в формате YYYY-MM-DD")


def validate_birthday(value: date) -> date:
    today = date.today()
    age = today.year - value.year - ((today.month, today.day) < (value.month, value.day))
    if not 18 <= age <= 120:
        raise PydanticCustomError("value_error.age_range", "Возраст клиента должен быть от 18 до 120 лет")
    return value


def validate_issue(value: date) -> date:
    if value > date.today():
        raise PydanticCustomError("value_error.date_future", "Дата выдачи паспорта не может быть в будущем")
    return value


def validate_year(value: int) -> int:
    if not 1900 <= value <= date.today().year:
        raise PydanticCustomError("value_error.year_range", "Год должен быть от 1900 до текущего года")
    return value


def validate_limit(value: int) -> int:
    if value > 100:
        raise PydanticCustomError("value_error.limit_exceeded", "Максимальное значение limit — 100")
    return value


Phone = Annotated[str, AfterValidator(validate_phone)]
PathPhone = Annotated[str, Path(), AfterValidator(validate_phone)]
QueryPhone = Annotated[str, Query(), AfterValidator(validate_phone)]
PhonePrefix = Annotated[str, Query(), AfterValidator(validate_prefix)]
Year = Annotated[int, Query(), AfterValidator(validate_year)]
Limit = Annotated[int, Query(ge=1), AfterValidator(validate_limit)]
Birthday = Annotated[date, BeforeValidator(parse_date), AfterValidator(validate_birthday)]
IssueDate = Annotated[date, BeforeValidator(parse_date), AfterValidator(validate_issue)]
