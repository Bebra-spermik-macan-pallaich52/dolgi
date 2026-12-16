from fastapi import APIRouter, HTTPException

from app.api.v1.schemas import (
    Credentials,
    DbSession,
    ProfileCreate,
    ProfileOutput,
    ProfileUpdate,
    RecordId,
)
from app.controllers import ProfileController, RoleController
from app.models import Profile

router = APIRouter(prefix="/profiles", tags=["Профили"])


def check_role(role_id: int, session: DbSession) -> None:
    if RoleController.get_role_by_id(role_id, session) is None:
        raise HTTPException(404, "Роль не найдена")


@router.get("/", response_model=list[ProfileOutput])
def list_profiles(session: DbSession):
    return ProfileController.get_all_profiles(session)


@router.post("/", response_model=ProfileOutput, status_code=201)
def create_profile(body: ProfileCreate, session: DbSession):
    check_role(body.role_id, session)
    profile = ProfileController.add_profile(Profile(**body.model_dump()), session)
    if profile is None:
        raise HTTPException(409, "Профиль с таким email уже существует")
    return profile


@router.post("/authenticate", response_model=ProfileOutput)
def authenticate(body: Credentials, session: DbSession):
    profile = ProfileController.authenticate(body.email, body.password, session)
    if profile is None:
        raise HTTPException(401, "Неверный email или пароль")
    return profile


@router.get("/by-role/{role_id}", response_model=list[ProfileOutput])
def profiles_by_role(role_id: RecordId, session: DbSession):
    return ProfileController.get_profiles_by_role(role_id, session)


@router.get("/{profile_id}", response_model=ProfileOutput)
def get_profile(profile_id: RecordId, session: DbSession):
    profile = ProfileController.get_profile_by_id(profile_id, session)
    if profile is None:
        raise HTTPException(404, "Профиль не найден")
    return profile


@router.put("/{profile_id}", response_model=ProfileOutput)
def update_profile(profile_id: RecordId, body: ProfileUpdate, session: DbSession):
    check_role(body.role_id, session)
    profile = ProfileController.update_profile(profile_id, Profile(**body.model_dump()), session)
    if profile is not None:
        return profile
    get_profile(profile_id, session)
    raise HTTPException(409, "Профиль с таким email уже существует")


@router.delete("/{profile_id}")
def delete_profile(profile_id: RecordId, session: DbSession) -> dict[str, str]:
    if not ProfileController.delete_profile(profile_id, session):
        raise HTTPException(404, "Профиль не найден")
    return {"message": f"Профиль с id={profile_id} удалён"}
