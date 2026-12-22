# Участие в проекте

## Подготовка

Установите [uv](https://docs.astral.sh/uv/getting-started/installation/) и Git. Инструменты проекта работают на Python 3.11+, CI проверяет Windows и Linux.

```sh
uv sync --locked
uv run --locked pre-commit install
```

[Структура проекта и работа с оригиналом](DEVELOPMENT.md). Для новых строк придерживайтесь [правил перевода](TRANSLATION.md).

## Проверки

```sh
uv run --locked pre-commit run --all-files
uv run --locked python -m unittest discover -s tests
```

Pre-commit проверяет форматы файлов, Python через Ruff, JSON и границы репозитория. CI сначала запускает эти проверки, затем тесты на Windows и Linux. Для изменений игровых файлов отдельно нужна проверка в игре.

## Ветки и pull requests

- Рабочая ветка — `develop`. Создавайте ветку `<type>/<description>`: например, `feat/dialogue-export`, `fix/translation-keys`, `docs/release-guide`.
- Один PR на задачу в `develop`; слияние через **Squash and merge**.
- Релизный PR из `develop` в `main`; слияние через **Create a merge commit**.
- Не повышайте версию для внутренних изменений. Пользовательские изменения записывайте под `## Unreleased` в [CHANGELOG.md](CHANGELOG.md).
- Обычные ошибки и предложения оформляйте через Issues, уязвимости — по [SECURITY.md](SECURITY.md).

Настройки GitHub: требовать PR и статус `checks` для `develop` и `main`, отключить rebase-слияния. Для `main` дополнительно сохранять merge-коммит из `develop`; если настройки веток ещё не включены, применять этот порядок вручную.

## Выпуск

См. [RELEASING.md](RELEASING.md).
