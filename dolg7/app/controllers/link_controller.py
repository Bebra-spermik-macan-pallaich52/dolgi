from secrets import token_urlsafe

from sqlalchemy.exc import IntegrityError
from sqlmodel import Session

from app.models import ShortLink


class LinkController:
    @staticmethod
    def add_link(url: str, session: Session) -> ShortLink:
        for attempt in range(5):
            link = ShortLink(code=token_urlsafe(9), url=url)
            session.add(link)
            try:
                session.commit()
            except IntegrityError:
                session.rollback()
                if attempt == 4:
                    raise
            else:
                session.refresh(link)
                return link

    @staticmethod
    def get_link(code: str, session: Session) -> ShortLink | None:
        return session.get(ShortLink, code)
