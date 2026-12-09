# dolg10

API клиентов и тарифов: JWT, роли, поиск и пагинация. FastAPI, SQLModel, PostgreSQL.

Создайте отдельную БД `dolg10`. Скопируйте `.env.example` в `.env`, укажите `DATABASE_URL` и случайный `JWT_SECRET` (не менее 32 символов).

Из папки `dolg10`:
```bash
python -m pip install -r requirements.txt
python -c "import secrets; print(secrets.token_hex(32))"
python -m app.create_admin
python -m app.main
```
Вторая команда выводит значение для `JWT_SECRET`: вставьте его в `.env` перед созданием администратора.

Swagger: http://localhost:8000/api/v1/docs
Выполните `POST /auth/login`, скопируйте `access_token` в кнопку **Authorize**. Токен действует час.
Администратор создаёт менеджеров через `POST /employees`. Пароли хранятся в виде хешей.

Гостю доступны тарифы и общая статистика. Менеджер работает с клиентами; тарифами и сотрудниками управляет администратор.
При противоречиях PDF: удаление клиентов — только администратору; поиск телефона принимает префикс `+7` или `8`.
