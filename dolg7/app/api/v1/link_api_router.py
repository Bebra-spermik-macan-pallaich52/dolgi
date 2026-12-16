from typing import Annotated

from fastapi import APIRouter, HTTPException, Path, Request
from fastapi.responses import RedirectResponse

from app.api.v1.schemas import DbSession, LinkInput, LinkOutput
from app.controllers.link_controller import LinkController

router = APIRouter(prefix="/links", tags=["Короткие ссылки"])
redirects = APIRouter()


@router.post("/", response_model=LinkOutput, status_code=201)
def create_link(body: LinkInput, request: Request, session: DbSession):
    link = LinkController.add_link(str(body.url), session)
    return LinkOutput(
        code=link.code,
        url=link.url,
        short_url=str(request.url_for("follow_link", code=link.code)),
    )


@redirects.get("/s/{code}", response_class=RedirectResponse, status_code=307)
def follow_link(code: Annotated[str, Path(pattern=r"^[A-Za-z0-9_-]{12}$")], session: DbSession):
    link = LinkController.get_link(code, session)
    if link is None:
        raise HTTPException(404, "Короткая ссылка не найдена")
    return RedirectResponse(link.url)
