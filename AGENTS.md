# ProjectALife-RU

- `translations/` — редактируемые данные перевода; `runtime/` — только собственные необходимые хуки локализации; `tools/` — инструменты разработчика. Оригинал в `upstream/` и сборки в `dist/` не коммитить.
- Не переносить сторонние Lua целиком. Изменения игрового кода проверять относительно точной версии оригинала; не добавлять обработчики админских прав, телеметрию или сетевой обмен вне локализации.
- Для Python используйте `uv run --locked`. Правила разработки и проверок в [CONTRIBUTING.md](docs/CONTRIBUTING.md), структура оригинала в [DEVELOPMENT.md](docs/DEVELOPMENT.md), перевод в [TRANSLATION.md](docs/TRANSLATION.md), выпуск в [RELEASING.md](docs/RELEASING.md).
