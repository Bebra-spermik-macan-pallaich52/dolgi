# Практическая работа № 7. REST API на FastAPI

Проект продолжает работу `dolg6`. Роли и профили хранятся в PostgreSQL. FastAPI передаёт контроллерам сессию SQLModel на время запроса. Для профилей пароли хешируются с помощью Argon2. Сервис коротких ссылок сохраняет адрес в БД и перенаправляет по сгенерированному коду.

## Запуск

Нужны Python 3.11+ и PostgreSQL. Из папки проекта выполните:

```bash
python -m venv .venv
```

Активируйте окружение через `source .venv/bin/activate` в Linux/macOS или `.venv\Scripts\Activate.ps1` в PowerShell. Затем установите зависимости:

```bash
python -m pip install -r requirements.txt
```

Создайте базу `dolg7` через pgAdmin или командой `createdb -h localhost -U postgres dolg7`. Чтобы продолжить работу с существующими ролями и профилями, можно указать базу из работы № 6.

Скопируйте `.env.example` в `.env` и укажите свои параметры. Спецсимволы в пароле URL-кодируйте, например `@` → `%40`.

```dotenv
DATABASE_URL="postgresql+psycopg://postgres:your_password@localhost:5432/dolg7"
```

```bash
python -m app.main
```

Таблицы создаются при запуске. Swagger UI доступен по адресу [http://127.0.0.1:8000/api/v1/docs](http://127.0.0.1:8000/api/v1/docs), ReDoc — [http://127.0.0.1:8000/api/v1/redoc](http://127.0.0.1:8000/api/v1/redoc). Для запуска с перезагрузкой используйте `uvicorn app.main:main_app --reload`. Консольное меню запускается через `python -m app.cli`.

## Маршруты

Операции с данными используют префикс `/api/v1`.

| Метод | Путь | Назначение |
|---|---|---|
| GET / POST / DELETE | `/roles/` | Список, создание, удаление всех ролей |
| GET / PUT / DELETE | `/roles/{role_id}` | Чтение, изменение, удаление роли |
| GET | `/roles/by-name?name_role=reader` | Роль по точному названию |
| GET | `/roles/count` | Количество ролей |
| GET | `/roles/page?offset=0&limit=10` | Страница ролей |
| GET | `/roles/search?substring=read` | Поиск по части названия |
| GET | `/roles/sorted?descending=true` | Сортировка по названию |
| GET / POST | `/profiles/` | Список и создание профилей |
| GET / PUT / DELETE | `/profiles/{profile_id}` | Чтение, изменение, удаление профиля |
| GET | `/profiles/by-role/{role_id}` | Профили по роли |
| POST | `/profiles/authenticate` | Проверка email и пароля |
| POST | `/links/` | Создание короткой ссылки |

## Проверка в Swagger UI

1. Создайте роль через `POST /roles/` с телом `{"name_role": "reader"}`. Ответ вернёт статус 201 и `id_role`. Повторный запрос с тем же названием вернёт 409.
2. Создайте профиль через `POST /profiles/` с телом `{"email": "user@example.test", "password": "Secret123!", "role_id": 1}`. Подставьте фактический `id_role`. Ответ содержит данные профиля без пароля и его хеша.
3. Проверьте пароль через `POST /profiles/authenticate` с телом `{"email": "user@example.test", "password": "Secret123!"}`. С правильным паролем вы получите профиль, с неверным — 401. При обновлении профиля можно опустить пароль, чтобы сохранить текущий.
4. Создайте ссылку через `POST /links/` с телом `{"url": "https://example.org/"}`. Откройте возвращённый `short_url`. Запрос `GET /s/{code}` перенаправит на исходный адрес со статусом 307.

Тесты контроллеров запускаются командой `python -m unittest discover -v`. По умолчанию они используют SQLite в памяти. Для запуска на PostgreSQL задайте `DOLG6_TEST_DATABASE_URL` с адресом отдельной тестовой базы. Тесты пересоздают таблицы этой базы.
