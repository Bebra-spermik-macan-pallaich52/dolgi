from sqlmodel import Session, select
from app.core.auth import hasher
from app.core.exceptions import ConflictError, NotFoundError
from app.models.employee import Employee, EmployeeCreate


class EmployeeController:
    @staticmethod
    def add_employee(data: EmployeeCreate, session: Session) -> Employee:
        if session.exec(select(Employee).where(Employee.username == data.username)).first():
            raise ConflictError("Логин уже занят")
        employee = Employee(username=data.username, password_hash=hasher.hash(data.password),
                            role=data.role, full_name=data.full_name)
        session.add(employee)
        session.commit()
        session.refresh(employee)
        return employee

    @staticmethod
    def get_employees(session: Session) -> list[Employee]:
        return list(session.exec(select(Employee).order_by(Employee.id)).all())

    @staticmethod
    def delete_employee(employee_id: int, current_id: int, session: Session) -> None:
        if employee_id == current_id:
            raise ConflictError("Нельзя удалить собственную учетную запись")
        employee = session.get(Employee, employee_id)
        if employee is None:
            raise NotFoundError("Сотрудник не найден")
        session.delete(employee)
        session.commit()
