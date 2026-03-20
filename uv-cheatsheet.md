# Шпаргалка по uv

**uv** — быстрый менеджер пакетов и инструментов для Python (написан на Rust от Astral).

---

## Установка

| ОС | Команда |
|---|---|
| **Windows** | `powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"` |
| **macOS/Linux** | `curl -LsSf https://astral.sh/uv/install.sh | sh` |

---

## Создание проекта

| Команда | Описание |
|---------|----------|
| `uv init` | Инициализировать проект в текущей папке |
| `uv init myproject` | Создать папку и проект внутри |
| `uv init --app` | Проект-приложение |
| `uv init --lib` | Проект-библиотека |
| `uv init --package` | Пакет для публикации |
| `uv init --script` | Простой скрипт |
| `uv init --python 3.12` | Указать версию Python |

---

## Зависимости

| Команда | Описание |
|---------|----------|
| `uv add requests` | Добавить зависимость |
| `uv add --dev pytest` | Добавить dev-зависимость |
| `uv add requests@2.28` | Добавить конкретную версию |
| `uv remove requests` | Удалить зависимость |
| `uv sync` | Обновить окружение и lock-файл |
| `uv lock` | Создать/обновить lock-файл |
| `uv tree` | Показать дерево зависимостей |

---

## Запуск

| Команда | Описание |
|---------|----------|
| `uv run script.py` | Запустить скрипт в окружении проекта |
| `uv run python manage.py runserver` | Запустить команду |
| `uv run --with requests script.py` | Запуск с временными зависимостями (без установки в проект) |

---

## Инструменты (tools)

| Команда | Описание |
|---------|----------|
| `uvx pytest` | Запустить инструмент во временном окружении |
| `uvx ruff check .` | Пример: ruff без установки |
| `uv tool install ruff` | Установить инструмент глобально |
| `uv tool list` | Список установленных инструментов |
| `uv tool upgrade ruff` | Обновить инструмент |

---

## Управление Python

| Команда | Описание |
|---------|----------|
| `uv python list` | Список доступных версий Python |
| `uv python install 3.12` | Установить версию Python |
| `uv python pin 3.12` | Зафиксировать версию в проекте |

---

## Виртуальные окружения

| Команда | Описание |
|---------|----------|
| `uv venv` | Создать venv (по умолчанию `.venv`) |
| `uv venv .venv --python 3.12` | Создать с указанной версией |

**Активация:**

| ОС / Shell | Команда |
|------------|---------|
| Linux / WSL / macOS | `source .venv/bin/activate` |
| Windows PowerShell | `.venv\Scripts\Activate.ps1` |
| Windows CMD | `.venv\Scripts\activate.bat` |

> Если venv в другой папке — подставь свой путь вместо `.venv`.

---

## Сборка и публикация

| Команда | Описание |
|---------|----------|
| `uv build` | Собрать пакет |
| `uv publish` | Опубликовать на PyPI |
| `uv publish --publish-url https://test.pypi.org/legacy/` | Опубликовать на TestPyPI |

---

## Полезные флаги

| Флаг | Описание |
|------|----------|
| `--dev` | Dev-зависимость (с `uv add`) |
| `--python 3.12` | Версия Python |
| `--preview` | Разрешить pre-release версии |
| `-v` / `-vv` | Подробный вывод |

---

## Типичный рабочий процесс

```bash
# Новый проект
uv init myproject && cd myproject

# Добавить зависимости
uv add requests
uv add --dev pytest ruff

# Запуск
uv run main.py
uv run pytest

# Инструменты без установки
uvx ruff format .
```
