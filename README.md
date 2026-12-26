# ProjectALife-RU

<img src="docs/assets/ProjectALife-RU-README.png" alt="Project A-Life RU" width="160">

[![Project A-Life 1.5.6](https://img.shields.io/badge/Project%20A--Life-1.5.6-2563eb)](https://steamcommunity.com/sharedfiles/filedetails/?id=3803984183)
[![Project Zomboid — B42.23+](https://img.shields.io/badge/Project%20Zomboid-B42.23%2B-876f49)](https://store.steampowered.com/app/108600/Project_Zomboid/)
[![CI](https://github.com/Duby67/ProjectALife-RU/actions/workflows/ci.yml/badge.svg?branch=develop)](https://github.com/Duby67/ProjectALife-RU/actions/workflows/ci.yml)
![Steam Workshop — скоро](https://img.shields.io/badge/Steam%20Workshop-%D0%A1%D0%BA%D0%BE%D1%80%D0%BE-171a21?logo=steam&logoColor=white)
<!-- После публикации русификатора замените последний бейдж ссылкой на его страницу Steam Workshop. -->

Независимый русификатор мода [Project A-Life](https://steamcommunity.com/sharedfiles/filedetails/?id=3803984183) для Project Zomboid.

Project A-Life добавляет в игру выживших NPC и группировки, которые исследуют мир, собирают ресурсы, сражаются и взаимодействуют с игроком. Цель русификатора — перевести интерфейс, настройки, диалоги и другие игровые тексты, сохранив механику оригинала.

Подготовлен черновик для [ревью и вычитки](docs/REVIEW.md).

## Установка

- [Оригинальный мод в Steam Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3803984183) (обязателен).
- Steam Workshop русификатора — после публикации.

Первая целевая версия: A-Life 1.5.6 для Project Zomboid Build 42.23+. Доступна локальная сборка для закрытых тестов. Совместимость в игре ещё не проверена. Репозиторий не содержит исходники и ресурсы оригинального мода или код стороннего русификатора.

Сборка ZIP после [подготовки оригинала](docs/DEVELOPMENT.md) — `uv run --locked python -m tools.localize --package`. Архив и SHA-256 сохраняются в `dist/`. См. [установку для игроков и сервера](docs/MULTIPLAYER.txt).

## Разработка

- [Участие в проекте](docs/CONTRIBUTING.md).
- [Структура и работа с оригиналом](docs/DEVELOPMENT.md).
- [Правила перевода](docs/TRANSLATION.md).
- [Порядок выпуска](docs/RELEASING.md), [история изменений](docs/CHANGELOG.md).
- [Безопасность](docs/SECURITY.md), [план разработки](docs/TODO.md).

## Лицензия

[MITNC-1.0](LICENSE) применяется к собственным материалам проекта в пределах принадлежащих ему прав. Права на A-Life, Project Zomboid и сторонние материалы остаются у их правообладателей.
