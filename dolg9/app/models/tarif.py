from decimal import Decimal

from sqlalchemy import CheckConstraint
from sqlmodel import Field, Relationship, SQLModel


class Tarif(SQLModel, table=True):
    __tablename__ = "tarifs"
    __table_args__ = (
        CheckConstraint(
            "internet BETWEEN 0 AND 100000 AND count_minutes BETWEEN 0 AND 10000 "
            "AND count_sms BETWEEN 0 AND 10000 AND salary BETWEEN 0 AND 1000000",
            name="tarif_values_range",
        ),
    )

    id_tarif: int | None = Field(default=None, primary_key=True)
    tarif_name: str = Field(max_length=100, unique=True)
    internet: int
    count_minutes: int
    count_sms: int
    salary: Decimal = Field(max_digits=9, decimal_places=2)
    clients: list["Client"] = Relationship(
        back_populates="tarif", sa_relationship_kwargs={"passive_deletes": "all"}
    )
