from decimal import Decimal
from typing import Annotated

from pydantic import AfterValidator, BaseModel, ConfigDict, Field
from pydantic_core import PydanticCustomError


def validate_tarif_name(value: str) -> str:
    value = value.strip()
    if not 2 <= len(value) <= 100:
        raise PydanticCustomError(
            "value_error.string_length",
            "Название тарифа должно содержать от 2 до 100 символов",
        )
    return value


def validate_internet(value: int) -> int:
    if not 0 <= value <= 100000:
        message = "Неверное значение интернета: не может быть отрицательным"
        if value > 100000:
            message = "Объём интернета не может превышать 100000"
        raise PydanticCustomError("value_error.internet_range", message)
    return value


def validate_minutes(value: int) -> int:
    if not 0 <= value <= 10000:
        raise PydanticCustomError(
            "value_error.minutes_range", "Количество минут должно быть в диапазоне от 0 до 10000"
        )
    return value


def validate_sms(value: int) -> int:
    if not 0 <= value <= 10000:
        raise PydanticCustomError(
            "value_error.sms_range", "Количество SMS должно быть в диапазоне от 0 до 10000"
        )
    return value


def validate_salary(value: Decimal) -> Decimal:
    if value < 0:
        raise PydanticCustomError(
            "value_error.negative_salary", "Стоимость тарифа не может быть отрицательной"
        )
    if value > 1000000 or value != value.quantize(Decimal("0.01")):
        raise PydanticCustomError(
            "value_error.salary_format",
            "Стоимость тарифа должна быть от 0 до 1000000 и иметь не более 2 знаков после запятой",
        )
    return value


TarifName = Annotated[str, AfterValidator(validate_tarif_name)]
Internet = Annotated[int, Field(strict=True), AfterValidator(validate_internet)]
Minutes = Annotated[int, Field(strict=True), AfterValidator(validate_minutes)]
Sms = Annotated[int, Field(strict=True), AfterValidator(validate_sms)]
Salary = Annotated[Decimal, AfterValidator(validate_salary)]


class TarifCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    tarif_name: TarifName
    internet: Internet
    count_minutes: Minutes
    count_sms: Sms
    salary: Salary


class TarifPatch(BaseModel):
    model_config = ConfigDict(extra="forbid")

    tarif_name: TarifName = Field(default_factory=lambda: None)
    internet: Internet = Field(default_factory=lambda: None)
    count_minutes: Minutes = Field(default_factory=lambda: None)
    count_sms: Sms = Field(default_factory=lambda: None)
    salary: Salary = Field(default_factory=lambda: None)


class TarifSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id_tarif: int
    tarif_name: str
    salary: float


class TarifRead(TarifSummary):
    internet: int
    count_minutes: int
    count_sms: int


class TarifStats(BaseModel):
    tarif_name: str
    client_count: int


class TarifWithCount(TarifRead):
    client_count: int


class ClientCount(BaseModel):
    tarif_id: int
    count: int
