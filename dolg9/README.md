# Практическая работа №9. API «Телефонные номера»

Клиенты и тарифы из работы №8. Добавлены валидация, вход по JWT и проверка прав.

## Запуск в PowerShell

Выполняйте команды из папки `dolg9`.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
.\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_urlsafe(32))"
```

Создайте пустую базу `dolg9` в pgAdmin. В `.env` укажите пароль PostgreSQL и вставьте сгенерированный ключ в `SECRET_KEY`. Спецсимволы в пароле для `DATABASE_URL` кодируйте в формате URL. Таблицы создаются при запуске.

```powershell
.\.venv\Scripts\python.exe -m app.core.create_user admin admin_anna "Анна Смирнова"
.\.venv\Scripts\python.exe -m app.core.create_user manager manager_ivan "Иван Иванов"
.\.venv\Scripts\python.exe -m app.main
```

Пароль для каждого сотрудника задаётся при создании.

## Проверка в Swagger

1. Откройте [Swagger](http://127.0.0.1:8000/api/v1/docs).
2. Выполните `POST /auth/login` с логином и паролем созданного сотрудника.
3. Нажмите **Authorize**, вставьте `access_token` без слова `Bearer`. Проверьте вход через `GET /auth/me`.
4. Создайте тариф под администратором и добавьте клиента. Номер телефона должен начинаться с `+7` или `8`, после которых идут 10 цифр.

Гость может смотреть тарифы и общую статистику. Менеджер и администратор работают с клиентами, включая удаление по пункту 3.9. Тарифы меняет администратор. Подключённый тариф следует сменить у клиентов перед удалением. Поиск по телефону принимает полный номер или префикс.
