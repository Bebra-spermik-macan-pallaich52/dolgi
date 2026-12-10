from typing import Annotated

from fastapi import APIRouter, Depends, Path, Response, status
from sqlmodel import Session

from app.controllers.tarif_controller import TarifController
from app.db.session import get_session
from app.api.v1.auth_api_router import admin_access, current_profile
from app.core.validation import PathPhone
from app.schemas.tarif import (
    TarifStats,
    TarifCreate,
    TarifRead,
    TarifPatch,
    TarifWithCount,
)

router = APIRouter(prefix="/tarifs", tags=["Tarifs"])
TarifId = Annotated[int, Path(gt=0, le=2147483647)]
staff_access = [Depends(current_profile)]


@router.get("", response_model=list[TarifRead], summary="Список тарифов")
def get_all_tarifs(session: Session = Depends(get_session)):
    return TarifController.get_all_tarifs(session)


@router.post(
    "", response_model=TarifRead, status_code=status.HTTP_201_CREATED,
    summary="Добавить тариф",
    dependencies=[admin_access("У вас недостаточно прав для добавления тарифа")],
)
def add_tarif(tarif: TarifCreate, session: Session = Depends(get_session)):
    return TarifController.add_tarif(tarif, session)


@router.get(
    "/by-client/{phone}", response_model=TarifRead, summary="Тариф клиента", dependencies=staff_access
)
def get_tarif_by_client(phone: PathPhone, session: Session = Depends(get_session)):
    return TarifController.get_tarif_by_client(phone, session)


@router.get(
    "/stats/client-count", response_model=list[TarifStats],
    summary="Количество клиентов на каждом тарифе",
)
def get_client_counts(session: Session = Depends(get_session)):
    return TarifController.get_client_counts(session)


@router.get(
    "/with-client-count", response_model=list[TarifWithCount],
    summary="Тарифы с количеством клиентов", dependencies=staff_access,
)
def get_tarifs_with_client_count(session: Session = Depends(get_session)):
    return TarifController.get_tarifs_with_client_count(session)


@router.get(
    "/{id}/client-count", response_model=dict[str, int],
    summary="Количество клиентов тарифа", dependencies=staff_access,
)
def count_clients_for_tarif(id: TarifId, session: Session = Depends(get_session)):
    return {
        "tarif_id": id,
        "count": TarifController.count_clients_for_tarif(id, session),
    }


@router.patch(
    "/{id}", response_model=TarifRead, summary="Изменить тариф",
    dependencies=[admin_access("У вас недостаточно прав для изменения тарифа")],
)
def update_tarif(id: TarifId, tarif: TarifPatch, session: Session = Depends(get_session)):
    return TarifController.update_tarif(id, tarif, session)


@router.delete(
    "/{id_tarif}", status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response, summary="Удалить тариф",
    dependencies=[admin_access("У вас недостаточно прав для удаления тарифа")],
)
def delete_tarif(id_tarif: TarifId, session: Session = Depends(get_session)) -> Response:
    TarifController.delete_tarif(id_tarif, session)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
