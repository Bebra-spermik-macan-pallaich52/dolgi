import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, RedirectResponse
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from app.api.v1.link_api_router import redirects, router as link_router
from app.api.v1.profile_api_router import router as profile_router
from app.api.v1.role_api_router import router as role_router
from app.db import close_db, init_db

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    try:
        yield
    finally:
        close_db()


async def database_error(request: Request, exc: SQLAlchemyError):
    if isinstance(exc, IntegrityError):
        return JSONResponse(
            status_code=409, content={"detail": "Нарушение целостности данных"}
        )
    logger.error("Ошибка базы данных: %s", type(exc).__name__)
    return JSONResponse(status_code=500, content={"detail": "Ошибка базы данных"})


async def validation_error(request: Request, exc: RequestValidationError):
    # FastAPI по умолчанию возвращает исходные данные в ошибках валидации.
    errors = [
        {"loc": error["loc"], "type": error["type"], "msg": error["msg"]}
        for error in exc.errors()
    ]
    return JSONResponse(status_code=422, content={"detail": errors})


app_v1 = FastAPI(title="Работа № 7 — API v1", version="1.0.0", lifespan=lifespan)
app_v1.add_exception_handler(SQLAlchemyError, database_error)
app_v1.add_exception_handler(RequestValidationError, validation_error)
app_v1.include_router(role_router)
app_v1.include_router(profile_router)
app_v1.include_router(link_router)
app_v1.include_router(redirects, include_in_schema=False)

main_app = FastAPI(lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)
main_app.add_exception_handler(SQLAlchemyError, database_error)
main_app.include_router(redirects, include_in_schema=False)
main_app.mount("/api/v1", app_v1)


@main_app.get("/", include_in_schema=False)
def home():
    return RedirectResponse("/api/v1/docs")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(main_app, host="127.0.0.1", port=8000)
