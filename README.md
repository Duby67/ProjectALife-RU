# ProjectALife-RU

[![CI](https://github.com/Duby67/ProjectALife-RU/actions/workflows/ci.yml/badge.svg?branch=develop)](https://github.com/Duby67/ProjectALife-RU/actions/workflows/ci.yml)

Независимый русификатор [Project A-Life](https://steamcommunity.com/sharedfiles/filedetails/?id=3803984183) для Project Zomboid (Build 42).

Проект на этапе подготовки. Готового перевода для установки пока нет. Первая целевая версия оригинального мода — 1.5.6. Совместимость будет проверена после получения его файлов.

Оригинальный мод устанавливается отдельно. Репозиторий не содержит его исходники, ресурсы или код стороннего русификатора.

## Разработка

- [Структура и работа с оригиналом](docs/DEVELOPMENT.md).
- [Изменения версий](docs/CHANGELOG.md).

Для локальной проверки нужен Python 3.11+:

```sh
python tools/check.py
python -m unittest discover -s tests
```
