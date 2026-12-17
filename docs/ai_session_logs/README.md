# Лог на AI сесиите (изискване на университета)

Курсовата работа използва AI асистент (Cursor) за подготовка на данни, код и документация.
Университетът изисква **проследим лог** на тези разговори. Тук пазим **компактен архив**,
не пълните вътрешни транскрипти на редактора.

## Какво се записва

| Включено | Изключено (намалява размера) |
|---|---|
| Въпроси и отговори (user / assistant) | Извиквания на инструменти (`Read`, `Grep`, …) |
| **Дата и час** (`at`, `at_display`) | Резултати от инструменти и системни събития |
| **Модел** при отговорите на асистента | Вътрешно „размисляне“ след видимия отговор |
| Контролна сума SHA-256 в `manifest.json` | Системни инжекции в чата (без `<user_query>`) |

Първи ред във всеки `.jsonl.gz` е метаданни за сесията (`type: session_meta`).
След това редове от вида:

```json
{"role":"user","at":"2026-12-16T09:19:00+02:00","at_display":"Wednesday, Dec 16, 2026, 9:19 AM (UTC+2)","text":"..."}
{"role":"assistant","at":"2026-12-16T09:19:00+02:00","at_display":"...","model":"Composer 2.5","text":"..."}
```

Часът на отговора е времето на съответния потребителски въпрос (така го записва Cursor в съобщението).

## Модел (важно)

Cursor **не записва** избрания модел в `agent-transcripts`. Затова имената идват от
[`export_config.json`](export_config.json):

- `default_model` — за всички сесии;
- `sessions.<session-id>.model` — override за конкретен чат (UUID е в `manifest.json`).

Попълни реалните имена, както ги виждаш в IDE (напр. `Auto`, `Composer 2.5`, `Claude Sonnet 4.5`).
Преди защита архивът трябва да съвпада с това, което си ползвал.

## Обновяване на архива

От корена на репото:

```bash
python3 scripts/export_ai_session_logs.py
```

Опционално:

```bash
python3 scripts/export_ai_session_logs.py --default-model "Composer 2.5"
```

По подразбиране скриптът чете:

`~/.cursor/projects/Users-martin-simeonov-projects-nvna-ai-course-project/agent-transcripts`

Изход:

- `docs/ai_session_logs/archive/<session-id>.jsonl.gz`
- `docs/ai_session_logs/archive/manifest.json` (брой сесии, модел, размери, checksums)

Пуснете скрипта след важни етапи и commit-нете актуализирания `archive/` в git.

## Преглед на една сесия

```bash
gzip -dc docs/ai_session_logs/archive/<session-id>.jsonl.gz | less
```

## Връзка с проекта

В [плана](../project/plans/01_epic_plan.md) синтетичният клас `Prohibited` се генерира с AI в Cursor;
логът тук допълва одитния SQLite лог на услугата (задача 10) с **документация на процеса на разработка**.

## Лични данни

Преди commit проверете архивите за API ключове, пароли или лични данни.