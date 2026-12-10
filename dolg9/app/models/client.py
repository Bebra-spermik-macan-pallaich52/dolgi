from datetime import date

from sqlalchemy import CheckConstraint
from sqlmodel import Field, Relationship, SQLModel

from app.models.tarif import Tarif


class Client(SQLModel, table=True):
    __tablename__ = "clients"
    __table_args__ = (
        CheckConstraint("date_issue >= date_birthday", name="client_dates_order"),
    )

    number_phone: str = Field(primary_key=True, max_length=16)
    id_tarif: int | None = Field(default=None, foreign_key="tarifs.id_tarif", index=True)
    lastname: str = Field(max_length=50)
    firstname: str = Field(max_length=50)
    patronymic_name: str | None = Field(default=None, max_length=50)
    date_birthday: date
    pasport_serial: str = Field(max_length=4)
    pasport_number: str = Field(max_length=6)
    date_issue: date
    tarif: Tarif | None = Relationship(back_populates="clients")
