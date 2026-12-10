from pathlib import Path

from dotenv import dotenv_values

PROJECT_DIR = Path(__file__).resolve().parents[2]
settings = dotenv_values(PROJECT_DIR / ".env")
DATABASE_URL = settings.get("DATABASE_URL") or "postgresql+psycopg://postgres@localhost:5432/dolg9"
SECRET_KEY = settings.get("SECRET_KEY") or ""
ACCESS_TOKEN_EXPIRE_MINUTES = 30
