from fastapi import APIRouter, Depends, Path, Response
from sqlmodel import Session
from app.core.auth import require_admin
from app.db.session import get_session
from app.controllers.employee_controller import EmployeeController
from app.models.employee import Employee, EmployeeCreate, EmployeeRead

router = APIRouter(prefix="/employees", tags=["Employees"], dependencies=[Depends(require_admin)])


@router.get("", response_model=list[EmployeeRead])
def get_employees(session: Session = Depends(get_session)):
    return EmployeeController.get_employees(session)


@router.post("", response_model=EmployeeRead, status_code=201)
def add_employee(data: EmployeeCreate, session: Session = Depends(get_session)):
    return EmployeeController.add_employee(data, session)


@router.delete("/{employee_id}", status_code=204)
def delete_employee(employee_id: int = Path(gt=0), session: Session = Depends(get_session),
                    current: Employee = Depends(require_admin)):
    EmployeeController.delete_employee(employee_id, current.id, session)
    return Response(status_code=204)
