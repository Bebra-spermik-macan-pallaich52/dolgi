from collections.abc import Iterator
from contextlib import contextmanager

from sqlmodel import Session

from app.db import database


def get_session() -> Iterator[Session]:
    with Session(database.engine) as session:
        yield session


@contextmanager
def session_scope(session: Session | None) -> Iterator[Session]:
    if session is not None:
        yield session
    else:
        with Session(database.engine) as owned_session:
            yield owned_session
