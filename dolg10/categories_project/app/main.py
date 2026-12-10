from fastapi import FastAPI

from app.api.auth import router as auth_router
from app.api.categories import router as categories_router
from app.db.database import lifespan

app = FastAPI(title="Категории товаров", lifespan=lifespan)
app.include_router(auth_router)
app.include_router(categories_router)
