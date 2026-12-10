from secrets import token_urlsafe

from sqlmodel import select

from app.core.security import hash_password, verify_password
from app.models import Profile

dummy_password_hash = hash_password(token_urlsafe())


def authenticate(session, username, password):
    profile = session.exec(select(Profile).where(Profile.username == username)).first()
    password_hash = profile.password_hash if profile else dummy_password_hash
    if verify_password(password, password_hash):
        return profile
    return None
