# RQ-Lab — рассылка email и фоновые задачи

Учебный Django-проект для изучения **RQ**, **Django Tasks** и **Celery**. Веб-форма для массовой рассылки писем с посекундным отображением прогресса (HTMX polling).

## Стек

- **Django 6** — веб-фреймворк
- **HTMX** — частичное обновление без перезагрузки страницы
- **Django Tasks** (django-tasks-local) — фоновые задачи в потоках
- **RQ** — очередь задач на Redis
- **Celery** — продвинутые задачи, очереди high/low, Flower
- **Redis** — брокер и кэш для RQ/Celery

## Быстрый старт

**Требования:** Python 3.13, [uv](https://docs.astral.sh/uv/), Redis (для RQ/Celery).

```bash
# Клонирование и зависимости
git clone <repo> RQ && cd RQ
uv sync

# Миграции
uv run python manage.py migrate

# Redis (WSL/Linux)
sudo service redis-server start

# Celery worker (отдельный терминал)
uv run celery -A config worker -Q high,low -l info

# Сервер
uv run python manage.py runserver
```

Открыть http://127.0.0.1:8000/

## Запуск

| Компонент    | Команда                                                         |
|--------------|-----------------------------------------------------------------|
| Redis        | `redis-server` или `sudo service redis-server start`           |
| Celery worker| `uv run celery -A config worker -Q high,low -l info`           |
| Django       | `uv run python manage.py runserver`                            |
| Flower       | `uv run celery -A config flower` → http://localhost:5555       |

## Структура проекта

- `core/` — views, tasks, celery_tasks, rq_jobs, шаблоны
- `config/` — settings, urls, celery
- `laba.md` — пошаговое руководство (шаги 0–8)
- `deploy.md` — деплой на VPS
- `.github/workflows/` — CI (тесты, checks) и CD (деплой по SSH)

## Документация

- **[laba.md](laba.md)** — полное пошаговое руководство от Django до Celery и CI/CD
- **[deploy.md](deploy.md)** — настройка сервера, systemd, Nginx, SSL

## Лицензия

Учебный проект.
