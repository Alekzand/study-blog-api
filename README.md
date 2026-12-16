# Study Blog API

Учебный API блога на Django. Разрабатываем по блокам: окружение → аутентификация
и права → статьи и категории → фоновые задачи и хранилище → RAG.

## Запуск (PowerShell, из корня проекта)

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install poetry
.\.venv\Scripts\python.exe -m poetry install
Copy-Item .env.example .env
.\.venv\Scripts\python.exe src/manage.py check
.\.venv\Scripts\python.exe src/manage.py runserver
```

Текущий блок: окружение и каркас Django. База данных и API пока не реализованы.
Не запускаем миграции до добавления собственной модели пользователя.

## Проверки

```powershell
.\.venv\Scripts\python.exe -m poetry run ruff check .
.\.venv\Scripts\python.exe -m poetry run ruff format --check .
```
