# Текстура кожи для чемодана по образцу

[English](README.md) · [简体中文](README.zh.md) · [繁體中文](README.zh-Hant.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [Español](README.es.md) · [Português](README.pt.md) · [Italiano](README.it.md) · **Русский** · [Türkçe](README.tr.md) · [Українська](README.uk.md) · [Tiếng Việt](README.vi.md) · [Polski](README.pl.md) · [Bahasa Indonesia](README.id.md) · [ไทย](README.th.md)

В веб-форму ChatGPT удалось добавить GLB и образец одновременно. Текстуру чемодана по этим файлам создал Tripo Studio MCP. Blender измеряет площадь с корректной UV-развёрткой и отмечает швы.

| [GLB](examples/white.glb) | [PNG](examples/reference.png) | [GLB · 0°](examples/textured.glb) | [GLB · 180°](docs/back.jpg) |
|:---:|:---:|:---:|:---:|
| ![Clay](docs/white.jpg) | ![Reference](examples/reference.png) | ![Front](docs/front.jpg) | ![Back](docs/back.jpg) |

## Запуск примера на компьютере

Запустите команды в каталоге проекта с Blender 5.2.2. Первая проверяет экспорт, вторая имитирует дефект в памяти и должна вернуть ошибку.

```sh
blender -b --factory-startup --python-exit-code 1 --python scripts/check.py
blender -b --factory-startup --python-exit-code 1 --python scripts/check.py -- --control
```

## Что проверить

Рассмотрите ручку и нижнюю кромку. Корректная UV-развёртка покрывает 99,992 % поверхности. Стало на восемь треугольников меньше.

`210,644 → 210,636 △` · `8,356 UV`

![Blender · 8](docs/locations.jpg)

[JSON ✓](docs/sample.json) · [JSON ✗](docs/control.json) · [ChatGPT Web](docs/attachment-check.json)

[Результаты замеров](docs/results.md) · [Порядок действий и устранение ошибок](docs/workflow.md) · [Инструкция для агента](SKILL.md)

## Как создать свою модель

После установки зависимостей пример работает без интернета. Для создания своей модели используйте Tripo Studio MCP в совместимом агенте. Вставьте запрос ниже, только если подключения ещё нет.

```text
Install Tripo Studio MCP for me. Install the Skill from https://github.com/Tripo-Developer/Tripo-Studio-MCP and connect to https://msapi.tripo3d.ai/mcp using OAuth. Open the browser for sign-in, then verify the tools are available.
```

Войдите через браузер и проверьте список инструментов. До запуска облачной задачи подтвердите входные данные и оценку расхода кредитов. Не отправляйте данные для входа в чат.

[Tripo Studio MCP · Настройка подключения](https://studio.tripo3d.ai/mcp?utm_source=github&utm_medium=referral&utm_campaign=geo_2027w01&utm_content=m36_a_readme_v1) · [Пример создан с помощью ИИ](NOTICE.md) · [JSON](docs/run.json)
