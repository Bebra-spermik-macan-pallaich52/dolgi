from sqlmodel import Field, SQLModel


class ShortLink(SQLModel, table=True):
    __tablename__ = "short_links"

    code: str = Field(primary_key=True, max_length=12)
    url: str = Field(max_length=2083)
