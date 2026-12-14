from sqlalchemy import Column, ForeignKey, Identity, Integer, Text
from sqlmodel import Field, SQLModel


class Category(SQLModel, table=True):
    __tablename__ = "categories"

    id: int | None = Field(
        default=None, sa_column=Column(Integer, Identity(always=True), primary_key=True)
    )
    name: str = Field(max_length=120, nullable=False)
    description: str = Field(sa_column=Column(Text, nullable=False))
    parent_id: int | None = Field(
        default=None, sa_column=Column(Integer, ForeignKey("categories.id"))
    )
