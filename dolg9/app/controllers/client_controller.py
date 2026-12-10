from datetime import date
from decimal import Decimal

from sqlmodel import Session, select

from app.core.exceptions import ConflictError, NotFoundError
from fastapi import HTTPException
from sqlalchemy.orm import joinedload
from sqlmodel import func

from app.models import Client, Tarif
from app.schemas.client import (
    ClientBirthday, ClientCreate, ClientPatch, ClientRead, ClientShort,
)
from app.schemas.tarif import TarifRead


def _get_client(phone: str, session: Session, lock=False) -> Client:
    client = session.get(Client, phone, with_for_update=lock)
    if client is None:
        raise NotFoundError("Клиент с таким номером телефона не найден")
    return client


def _check_tarif(id_tarif: int | None, session: Session, location="body") -> None:
    if id_tarif is not None and session.get(Tarif, id_tarif) is None:
        if location == "query":
            raise NotFoundError("Тариф не найден")
        raise HTTPException(422, [{
            "loc": ["body", "id_tarif"], "msg": "Тариф не найден",
            "type": "value_error.tarif_not_found",
        }])


def _with_tarif(rows) -> list[ClientRead]:
    return [
        ClientRead(
            **client.model_dump(),
            tarif=TarifRead.model_validate(tarif) if tarif is not None else None,
        )
        for client, tarif in rows
    ]


class ClientController:
    @staticmethod
    def add_client(client: ClientCreate, session: Session) -> Client:
        if session.get(Client, client.number_phone) is not None:
            raise ConflictError("Клиент с таким номером телефона уже существует")
        _check_tarif(client.id_tarif, session)
        current = Client.model_validate(client)
        session.add(current)
        session.commit()
        session.refresh(current)
        return current

    @staticmethod
    def get_clients_by_phone_code(phone: str, session: Session) -> list[ClientShort]:
        query = (
            select(Client.number_phone, Client.lastname, Client.firstname)
            .where(Client.number_phone.startswith(phone, autoescape=True))
            .order_by(Client.number_phone)
        )
        return [
            ClientShort(number_phone=number, lastname=lastname, firstname=firstname)
            for number, lastname, firstname in session.exec(query).all()
        ]

    @staticmethod
    def get_clients_sorted_by_birthday(session: Session) -> list[ClientBirthday]:
        query = select(Client).order_by(Client.date_birthday, Client.number_phone)
        return [
            ClientBirthday(
                full_name=" ".join(
                    name for name in (client.lastname, client.firstname, client.patronymic_name)
                    if name
                ),
                date_birthday=client.date_birthday,
            )
            for client in session.exec(query).all()
        ]

    @staticmethod
    def get_clients_by_passport_year(year: int, session: Session) -> list[Client]:
        if year >= 9999:
            return []
        query = (
            select(Client)
            .where(Client.date_issue >= date(year + 1, 1, 1))
            .order_by(Client.number_phone)
        )
        return list(session.exec(query).all())

    @staticmethod
    def get_clients_by_tarif_cost(
        min_salary: Decimal, session: Session
    ) -> list[ClientRead]:
        query = (
            select(Client, Tarif)
            .join(Tarif, Client.id_tarif == Tarif.id_tarif)
            .where(Tarif.salary > min_salary)
            .order_by(Client.number_phone)
        )
        return _with_tarif(session.exec(query).all())

    @staticmethod
    def list_clients(session: Session, limit: int, offset: int, tarif_id: int | None):
        query = select(Client).options(joinedload(Client.tarif))
        count = select(func.count()).select_from(Client)
        if tarif_id is not None:
            query = query.where(Client.id_tarif == tarif_id)
            count = count.where(Client.id_tarif == tarif_id)
        items = session.exec(query.order_by(Client.number_phone).offset(offset).limit(limit)).all()
        return {"total": session.exec(count).one(), "limit": limit, "offset": offset, "items": items}

    @staticmethod
    def get_client(phone: str, session: Session) -> Client:
        return _get_client(phone, session)

    @staticmethod
    def update_client(phone: str, client: ClientPatch, session: Session) -> Client:
        current = _get_client(phone, session, lock=True)
        changes = client.model_dump(exclude_unset=True)
        birthday = changes.get("date_birthday", current.date_birthday)
        issue = changes.get("date_issue", current.date_issue)
        if issue < birthday:
            raise HTTPException(422, [{
                "loc": ["body", "date_issue"],
                "msg": "Дата выдачи паспорта не может быть раньше даты рождения",
                "type": "value_error.date_order",
            }])
        _check_tarif(changes.get("id_tarif"), session)
        current.sqlmodel_update(changes)
        session.commit()
        session.refresh(current)
        return current

    @staticmethod
    def delete_client(phone: str, session: Session) -> None:
        client = _get_client(phone, session)
        session.delete(client)
        session.commit()

    @staticmethod
    def assign_tarif(phone: str, id_tarif: int, session: Session) -> Client:
        client = _get_client(phone, session)
        _check_tarif(id_tarif, session, location="query")
        client.id_tarif = id_tarif
        session.add(client)
        session.commit()
        session.refresh(client)
        return client
