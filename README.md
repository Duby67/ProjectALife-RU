# ProjectALife-RU

[![Release](https://img.shields.io/github/v/release/Duby67/ProjectALife-RU?label=Release&logo=github)](https://github.com/Duby67/ProjectALife-RU/releases)
[![Project Zomboid — B42.23+](https://img.shields.io/badge/Project%20Zomboid-B42.23%2B-876f49)](https://store.steampowered.com/app/108600/Project_Zomboid/)
[![CI](https://github.com/Duby67/ProjectALife-RU/actions/workflows/ci.yml/badge.svg?branch=develop)](https://github.com/Duby67/ProjectALife-RU/actions/workflows/ci.yml)
![Steam Workshop — скоро](https://img.shields.io/badge/Steam%20Workshop-%D0%A1%D0%BA%D0%BE%D1%80%D0%BE-171a21?logo=steam&logoColor=white)
<!-- После публикации русификатора замените последний бейдж ссылкой на его страницу Steam Workshop. -->

Независимый русификатор мода [Project A-Life](https://steamcommunity.com/sharedfiles/filedetails/?id=3803984183) для Project Zomboid.

Project A-Life добавляет в игру выживших NPC и группировки, которые исследуют мир, собирают ресурсы, сражаются и взаимодействуют с игроком. Цель русификатора — перевести интерфейс, настройки, диалоги и другие игровые тексты, сохранив механику оригинала.

## Установка

- [Оригинальный мод в Steam Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3803984183) (обязателен).
- Steam Workshop русификатора — после публикации.

Первая целевая версия: A-Life 1.5.6 для Project Zomboid Build 42.23+. Совместимость ещё не проверена, готового перевода для установки пока нет. Репозиторий не содержит исходники и ресурсы оригинального мода или код стороннего русификатора.

## Разработка

- [Структура и работа с оригиналом](docs/DEVELOPMENT.md).
- [Изменения версий](docs/CHANGELOG.md).

Для локальной проверки нужен Python 3.11+:

```sh
python tools/check.py
python -m unittest discover -s tests
```
