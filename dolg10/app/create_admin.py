from getpass import getpass
from pydantic import ValidationError
from sqlmodel import Session
from app.controllers.employee_controller import EmployeeController
from app.core.exceptions import ConflictError
from app.db.database import engine, init_db, close_db
from app.models.employee import EmployeeCreate


def main():
    try:
        data = EmployeeCreate(username=input("Логин: ").strip(),
                              full_name=input("ФИО: ").strip(),
                              password=getpass("Пароль (от 8 символов, ввод скрыт): "), role="admin")
        init_db()
        with Session(engine) as session:
            EmployeeController.add_employee(data, session)
        print("Администратор создан")
    except ValidationError as exc:
        for error in exc.errors():
            print(f"{'.'.join(map(str, error['loc']))}: {error['msg']}")
    except ConflictError as exc:
        print(exc)
    finally:
        close_db()


if __name__ == "__main__":
    main()
