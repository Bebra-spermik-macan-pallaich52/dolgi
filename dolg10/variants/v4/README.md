# Практическая работа №10 — v4

Асинхронный API категорий товаров на FastAPI и PostgreSQL. Каждый запрос получает отдельную сессию SQLModel `AsyncSession` через `Depends(get_session)`. Драйвер PostgreSQL — `asyncpg`.

## Запуск

В pgAdmin создайте пустую базу `categories_v4`. В PowerShell из папки проекта выполните:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Укажите пароль PostgreSQL в `DATABASE_URL` в файле `.env`. Пароли со спецсимволами в адресе базы нужно URL-кодировать. Таблицы создаются при запуске из моделей SQLModel. Ключ подписи JWT генерируется автоматически.

```powershell
.\.venv\Scripts\python.exe main.py
```

## Swagger

Откройте [Swagger](http://127.0.0.1:8000/docs).

1. Один раз выполните `POST /api/auth/setup`. Придумайте логин и пароль от восьми символов.
2. Выполните `POST /api/auth/login`. Скопируйте `access_token` в окно **Authorize**.
3. Вызовите `POST /api/categories` с телом `{"name":"Напитки","description":"Чай и кофе"}`. Для подкатегории передайте `parent_id` существующей категории.
4. Просмотрите список через `GET /api/categories`, запись по ID через `GET /api/categories/{id}` или найдите по части названия через `GET /api/categories/find/{name}`. Для этих трёх запросов вход не нужен.

Реализация в `app/controllers/categories.py`. Чтение выполняется через `await session.stream_scalars(...)`. При добавлении используются `flush()`, `refresh()` и `commit()`.
