import logging

from sqlalchemy import delete, func
from sqlalchemy.exc import SQLAlchemyError
from sqlmodel import Session, select

from app.db.session import session_scope
from app.models.profile import Profile
from app.models.role import Role

logger = logging.getLogger(__name__)


class RoleController:
    @staticmethod
    def add_role(role: Role, session: Session | None = None) -> Role | None:
        name = role.name_role.strip() if isinstance(role.name_role, str) else ""
        if role.id_role is not None or not name or len(name) > 30:
            return None
        try:
            with session_scope(session) as active_session:
                duplicate = active_session.exec(select(Role).where(Role.name_role == name)).first()
                if duplicate is not None:
                    return None
                created = Role(name_role=name)
                active_session.add(created)
                active_session.commit()
                active_session.refresh(created)
                return created
        except SQLAlchemyError:
            if session is not None:
                raise
            logger.error("Не удалось добавить роль")
            return None

    @staticmethod
    def get_role_by_id(role_id: int, session: Session | None = None) -> Role | None:
        if role_id <= 0:
            return None
        try:
            with session_scope(session) as active_session:
                return active_session.get(Role, role_id)
        except SQLAlchemyError:
            if session is not None:
                raise
            logger.error("Не удалось найти роль")
            return None

    @staticmethod
    def get_all_roles(session: Session | None = None) -> list[Role]:
        try:
            with session_scope(session) as active_session:
                return list(active_session.exec(select(Role).order_by(Role.id_role)).all())
        except SQLAlchemyError:
            if session is not None:
                raise
            logger.error("Не удалось получить роли")
            return []

    @staticmethod
    def update_role(role_id: int, role: Role, session: Session | None = None) -> Role | None:
        name = role.name_role.strip() if isinstance(role.name_role, str) else ""
        if role_id <= 0 or not name or len(name) > 30:
            return None
        try:
            with session_scope(session) as active_session:
                current = active_session.get(Role, role_id)
                if current is None:
                    return None
                duplicate = active_session.exec(
                    select(Role).where(Role.name_role == name, Role.id_role != role_id)
                ).first()
                if duplicate is not None:
                    return None
                current.name_role = name
                active_session.commit()
                active_session.refresh(current)
                return current
        except SQLAlchemyError:
            if session is not None:
                raise
            logger.error("Не удалось изменить роль")
            return None

    @staticmethod
    def delete_role(role_id: int, session: Session | None = None) -> bool:
        if role_id <= 0:
            return False
        try:
            with session_scope(session) as active_session:
                current = active_session.get(Role, role_id)
                if current is None:
                    return False
                linked = active_session.exec(
                    select(Profile.id_users).where(Profile.role_id == role_id).limit(1)
                ).first()
                if linked is not None:
                    return False
                active_session.delete(current)
                active_session.commit()
                return True
        except SQLAlchemyError:
            if session is not None:
                raise
            logger.error("Не удалось удалить роль")
            return False

    @staticmethod
    def get_role_by_name(name_role: str, session: Session | None = None) -> Role | None:
        name = name_role.strip()
        if not name:
            return None
        try:
            with session_scope(session) as active_session:
                return active_session.exec(select(Role).where(Role.name_role == name)).first()
        except SQLAlchemyError:
            if session is not None:
                raise
            logger.error("Не удалось найти роль")
            return None

    @staticmethod
    def count_roles(session: Session | None = None) -> int:
        try:
            with session_scope(session) as active_session:
                return int(active_session.exec(select(func.count()).select_from(Role)).one())
        except SQLAlchemyError:
            if session is not None:
                raise
            logger.error("Не удалось подсчитать роли")
            return 0

    @staticmethod
    def get_roles_paginated(offset: int = 0, limit: int = 10, session: Session | None = None) -> list[Role]:
        if offset < 0 or limit < 0:
            return []
        try:
            with session_scope(session) as active_session:
                query = select(Role).order_by(Role.id_role).offset(offset).limit(limit)
                return list(active_session.exec(query).all())
        except SQLAlchemyError:
            if session is not None:
                raise
            logger.error("Не удалось получить страницу ролей")
            return []

    @staticmethod
    def search_roles(substring: str, session: Session | None = None) -> list[Role]:
        try:
            with session_scope(session) as active_session:
                query = select(Role).where(
                    Role.name_role.contains(substring, autoescape=True)
                ).order_by(Role.id_role)
                return list(active_session.exec(query).all())
        except SQLAlchemyError:
            if session is not None:
                raise
            logger.error("Не удалось найти роли")
            return []

    @staticmethod
    def get_roles_sorted(descending: bool = False, session: Session | None = None) -> list[Role]:
        try:
            with session_scope(session) as active_session:
                name_order = Role.name_role.desc() if descending else Role.name_role
                query = select(Role).order_by(name_order, Role.id_role)
                return list(active_session.exec(query).all())
        except SQLAlchemyError:
            if session is not None:
                raise
            logger.error("Не удалось отсортировать роли")
            return []

    @staticmethod
    def delete_all_roles(session: Session | None = None) -> int:
        try:
            with session_scope(session) as active_session:
                result = active_session.execute(delete(Role))
                deleted = result.rowcount
                active_session.commit()
                return deleted
        except SQLAlchemyError:
            if session is not None:
                raise
            logger.error("Не удалось удалить роли")
            return 0
