from sqlalchemy import CheckConstraint, Column, Integer, Text
from sqlmodel import Field, SQLModel


class Administrator(SQLModel, table=True):
    __tablename__ = "administrators"
    __table_args__ = (CheckConstraint("id = 1"),)

    id: int = Field(default=1, sa_column=Column(Integer, primary_key=True, autoincrement=False))
    username: str = Field(max_length=100, nullable=False)
    password_hash: str = Field(sa_column=Column(Text, nullable=False))
