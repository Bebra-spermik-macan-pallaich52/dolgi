from argparse import ArgumentParser
from getpass import getpass

from sqlalchemy.exc import IntegrityError
from sqlmodel import Session

from app.core.security import hash_password
from app.db.database import engine, init_db
from app.models import Profile


def main():
    parser = ArgumentParser(description="Создание учётной записи сотрудника")
    parser.add_argument("role", choices=["manager", "admin"])
    parser.add_argument("username")
    parser.add_argument("full_name")
    args = parser.parse_args()
    username = args.username.strip()
    full_name = args.full_name.strip()
    if not (1 <= len(username) <= 100 and 1 <= len(full_name) <= 150):
        parser.error("Укажите логин длиной до 100 символов и имя длиной до 150 символов")

    password = getpass("Пароль: ")
    if not 8 <= len(password) <= 128:
        parser.error("Длина пароля должна быть от 8 до 128 символов")

    init_db()
    with Session(engine) as session:
        profile = Profile(
            username=username, full_name=full_name, role=args.role,
            password_hash=hash_password(password),
        )
        session.add(profile)
        try:
            session.commit()
        except IntegrityError:
            parser.error("Пользователь с таким логином уже существует")
    print("Учётная запись создана")


if __name__ == "__main__":
    main()
