from decimal import Decimal
from typing import Annotated

from fastapi import APIRouter, Depends, Query, Response, status
from sqlmodel import Session

from app.controllers.client_controller import ClientController
from app.db.session import get_session
from app.api.v1.auth_api_router import current_profile
from app.core.validation import Limit, PathPhone, PhonePrefix, QueryPhone, Year
from app.schemas.client import (
    ClientBirthday, ClientCreate, ClientPage, ClientPatch, ClientRead, ClientShort,
)

router = APIRouter(
    prefix="/clients", tags=["Clients"], dependencies=[Depends(current_profile)]
)


@router.post("", response_model=ClientRead, status_code=status.HTTP_201_CREATED)
def add_client(client: ClientCreate, session: Session = Depends(get_session)):
    return ClientController.add_client(client, session)


@router.get("", response_model=ClientPage)
def list_clients(
    limit: Limit = 20,
    offset: Annotated[int, Query(ge=0, le=9223372036854775807)] = 0,
    tarif_id: Annotated[int | None, Query(gt=0, le=2147483647)] = None,
    session: Session = Depends(get_session),
):
    return ClientController.list_clients(session, limit, offset, tarif_id)


@router.get("/search/phone", response_model=list[ClientShort])
def get_clients_by_phone_code(
    phone: PhonePrefix,
    session: Session = Depends(get_session),
):
    return ClientController.get_clients_by_phone_code(phone, session)


@router.get("/sorted-by-birthday", response_model=list[ClientBirthday])
def get_clients_sorted_by_birthday(session: Session = Depends(get_session)):
    return ClientController.get_clients_sorted_by_birthday(session)


@router.get("/search/passport-year", response_model=list[ClientShort])
def get_clients_by_passport_year(
    year: Year, session: Session = Depends(get_session)
):
    return ClientController.get_clients_by_passport_year(year, session)


@router.get("/search/tarif-cost", response_model=list[ClientRead])
def get_clients_by_tarif_cost(
    min_salary: Annotated[Decimal, Query(alias="minSalary", ge=0)],
    session: Session = Depends(get_session),
):
    if min_salary >= 1000000:
        return []
    return ClientController.get_clients_by_tarif_cost(min_salary, session)


@router.patch("/tarif", response_model=ClientRead)
def assign_tarif(
    phone: QueryPhone,
    id_tarif: Annotated[int, Query(gt=0, le=2147483647)],
    session: Session = Depends(get_session),
):
    return ClientController.assign_tarif(phone, id_tarif, session)


@router.get("/{phone}", response_model=ClientRead)
def get_client(phone: PathPhone, session: Session = Depends(get_session)):
    return ClientController.get_client(phone, session)


@router.patch("/{phone}", response_model=ClientRead)
def update_client(phone: PathPhone, client: ClientPatch, session: Session = Depends(get_session)):
    return ClientController.update_client(phone, client, session)


@router.delete("/{phone}", status_code=status.HTTP_204_NO_CONTENT)
def delete_client(phone: PathPhone, session: Session = Depends(get_session)) -> Response:
    ClientController.delete_client(phone, session)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
