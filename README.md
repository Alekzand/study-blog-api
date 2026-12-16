# Study Blog API

Учебный API блога на Django. Разрабатываем по блокам: окружение → аутентификация
и права → статьи и категории → фоновые задачи и хранилище → RAG.

## Запуск (PowerShell, из корня проекта)

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install poetry
.\.venv\Scripts\python.exe -m poetry install
Copy-Item .env.example .env
docker compose up -d --wait
.\.venv\Scripts\python.exe src/manage.py migrate
.\.venv\Scripts\python.exe src/manage.py check
.\.venv\Scripts\python.exe src/manage.py runserver
```

PostgreSQL запускается в Docker, данные хранятся в отдельном томе.
Регистрационное письмо через очередь пока не подключено.

## Аутентификация

Получите CSRF-токен через `GET /api/auth/csrf/` и передавайте его в заголовке
`X-CSRFToken` вместе с cookie при POST-запросах. Затем используйте
`POST /api/auth/register/` (username, email, password), `POST /api/auth/login/`
(username, password), `GET /api/auth/me/` и `POST /api/auth/logout/`.
Для локального HTTP установите `DJANGO_COOKIE_SECURE=false` в `.env`.
JWT хранится в HttpOnly cookie один час; выход удаляет cookie в браузере.
Для запуска базы выполните `docker compose up -d --wait`, затем примените миграции.

## Проверки

```powershell
.\.venv\Scripts\python.exe -m poetry run ruff check .
.\.venv\Scripts\python.exe -m poetry run ruff format --check .
.\.venv\Scripts\python.exe -m pytest -q
```
