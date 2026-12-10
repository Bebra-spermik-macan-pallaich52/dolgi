from secrets import token_urlsafe

from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from sqlmodel import select

from app.core.exceptions import ConflictError
from app.core.security import hash_password, verify_password
from app.models import Profile

dummy_password_hash = hash_password(token_urlsafe())


def authenticate(session, username, password):
    profile = session.exec(select(Profile).where(Profile.username == username)).first()
    password_hash = profile.password_hash if profile else dummy_password_hash
    if verify_password(password, password_hash):
        return profile
    return None


def create_profile(session, data, role):
    profile = Profile(
        username=data.username, full_name=data.full_name.strip(), role=role,
        password_hash=hash_password(data.password),
    )
    session.add(profile)
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        raise ConflictError("Пользователь с таким логином уже существует") from None
    session.refresh(profile)
    return profile


def setup_admin(session, data):
    session.exec(text("LOCK TABLE profile IN SHARE ROW EXCLUSIVE MODE"))
    existing = session.exec(select(Profile.id).where(Profile.role == "admin").limit(1)).first()
    if existing is not None:
        raise ConflictError("Администратор уже создан. Войдите через /auth/login.")
    return create_profile(session, data, "admin")
