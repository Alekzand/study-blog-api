# Study Blog API

Учебный API блога на Django: пользователи, статьи, категории и фоновые письма.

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

В другом терминале запустите воркер:

```powershell
$env:PYTHONPATH='src'
.\.venv\Scripts\python.exe -m celery -A config worker --pool=solo --loglevel=INFO
```

PostgreSQL, RabbitMQ и Mailpit запускаются в Docker. Письма в учебном режиме
попадают в Mailpit: http://127.0.0.1:8025/; на реальные адреса они не уходят.
Картинки пока сохраняются локально в `media/`. Для настоящей почты понадобится SMTP.
Swagger: http://127.0.0.1:8000/api/docs/.

### Проверка через Swagger в браузере

1. Откройте Swagger и выполните `GET /api/auth/csrf/` через **Try it out → Execute**.
2. Скопируйте значение `csrfToken` из ответа. Браузер автоматически сохранит CSRF cookie.
3. В `POST /api/auth/register/` нажмите **Try it out**, вставьте токен в поле
   `X-CSRFToken`, заполните JSON и выполните запрос. Для существующего пользователя
   этот шаг пропустите.
4. В `POST /api/auth/login/` передайте тот же токен и логин с паролем. Браузер
   сохранит JWT cookie автоматически; вручную вводить её через Authorize не нужно.
5. Проверьте `GET /api/auth/me/`. Для создания, изменения и удаления через Swagger
   также указывайте токен в `X-CSRFToken`. Для статьи выберите multipart и файл.
6. После `POST /api/auth/logout/` проверьте, что личные данные больше недоступны.

Работайте в одной вкладке и по одному адресу `127.0.0.1`: cookie привязаны к адресу.

## Статьи

`GET/POST /api/categories/`, `GET/POST /api/articles/`,
`GET/PATCH/PUT/DELETE /api/articles/{id}/`. Чтение доступно всем, создание —
вошедшим, изменение и удаление — автору или сотруднику. Создание статьи:
multipart-форма с `title`, `text`, `category` (числовой id) и `image`.
Список принимает `search`, `category_id`, `page_number`, `page_size` (макс. 100).
Удаление переносит данные статьи в таблицу `DeletedArticle`.

Если брокер недоступен во время регистрации, пользователь может сохраниться,
а отправка задания завершиться ошибкой. Для надёжной доставки нужен outbox.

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
