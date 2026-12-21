# Автоматизирана оценка на риска при регистрация на онлайн търговци с методи на изкуствения интелект

Курсов проект, магистратура „Изкуствен интелект“, ВВМУ „Н. Й. Вапцаров“.

Системата чете публичния сайт на търговец, NLP модел определя реалната му дейност, а правила я сравняват с декларирания MCC код. Резултатът е решение `APPROVE`, `EDD`, `MANUAL_REVIEW` или `REJECT` с причини. Пълният план е в [`docs/project/plans/01_epic_plan.md`](docs/project/plans/01_epic_plan.md).

**Карта на идеята** (изпратена за оценка, 21.12.2026): [`docs/task/02_idea_card.md`](docs/task/02_idea_card.md). Проверка на формулировката спрямо изискванията: [`docs/task/01_task_formulation_and_idea_check.md`](docs/task/01_task_formulation_and_idea_check.md).

## Структура

Папките следват етапите: данни → модел → услуга.

| Папка | Съдържание | Задачи от плана |
|---|---|---|
| `docs/project/plans/` | индекс на плана + `tasks/` (по файл на задача) | всички |
| `docs/researches/` | учебните материали по дисциплините, само локално за справка; не са в git | — |
| `data/website_classification/` | данните в слоеве raw / raw_sample / generated / processed, виж [`data/README.md`](data/README.md) | 2, 5, 6 |
| `config/` | MCC таблица, политика, правила, LLM конфигурация | 4, 9, 12 |
| `src/data/` | почистване, обща обработка на текста | 6 |
| `src/synthetic/` | промптове и генериране на синтетичния клас | 5 |
| `src/model/` | базово правило, обучение, оценка | 7, 8 |
| `src/service/` | API, rule engine, скенер, LLM, одит | 9–12 |
| `notebooks/` | EDA и графики за документа | 2, 8 |
| `models/`, `reports/` | обученият модел и метриките | 8, 15 |
| `web/` | HTML/JS страница | 13 |
| `tests/` | тестове | 9–11 |

## Лог на AI сесиите

Университетът изисква архив на разговорите с AI асистента. Компактните архиви (gzip JSONL с дата, час и модел) са в [`docs/ai_session_logs/archive/`](docs/ai_session_logs/archive/), а описанието е в [`docs/ai_session_logs/README.md`](docs/ai_session_logs/README.md).

Обновяване:

```bash
python3 scripts/export_ai_session_logs.py
```

Моделът по сесии се задава в `docs/ai_session_logs/export_config.json`.

## Пускане

Ще бъде описано, когато бъдат готови API-то и Docker (задачи 10 и 14).
