# Автоматизирана оценка на риска при регистрация на онлайн търговци с методи на изкуствения интелект

Курсов проект, магистратура „Изкуствен интелект“, ВВМУ „Н. Й. Вапцаров“.

Системата чете публичния сайт на търговец, NLP модел определя реалната му дейност, а правила я сравняват с декларирания MCC код. Резултатът е решение `APPROVE`, `MANUAL_REVIEW` или `REJECT` с причини. Пълният план е в [`docs/project/plans/01_epic_plan.md`](docs/project/plans/01_epic_plan.md).

**Текущо в кода:** подготовка на данните, признаци по блокове, обучение на класификатора и отчети. Правилата, скенерът по URL и API-то са описани в плана; виж статуса по групи в [`docs/project/plans/01_epic_plan.md`](docs/project/plans/01_epic_plan.md).

**Карта на идеята** (изпратена за оценка, 21.12.2026): [`docs/task/02_idea_card.md`](docs/task/02_idea_card.md). Проверка на формулировката спрямо изискванията: [`docs/task/01_task_formulation_and_idea_check.md`](docs/task/01_task_formulation_and_idea_check.md).

## Структура

| Път | Съдържание | Група в плана |
|---|---|---|
| `docs/task/` | карта на идеята и проверка на формулировката | G1, G9 |
| `docs/project/plans/` | план на епика и `tasks/` (по файл на задача, обединени в групи G1–G9) | всички |
| `docs/project/` | документация по подготовката, признаците и отчетите | G2, G9 |
| `docs/ai_session_logs/` | архив на AI сесиите (виж по-долу) | G9 |
| `data/website_classification/` | `raw/` (суровите данни), `raw_sample/`, `processed/` (версии `v1`–`v6`), `generated/` (синтетика). Виж [`data/README.md`](data/README.md) | G2, G4 |
| `src/data_prepare/` | чистене по версии `v1`–`v5`, разделяне `v6_split`, анализ и отчети | G2 |
| `src/features.py` | TF-IDF признаци по блокове, fit само върху train | G2, G5 |
| `src/config/` | `data_prepare.yaml`, `features/` (набори признаци), `models/` (конфиг по модел) | G2, G5 |
| `src/train.py`, `src/report.py` | обучение по YAML конфиг, markdown отчет и joblib артефакт | G5 |
| `models/`, `reports/` | артефактите и отчетите от обученията (не са в git) | G5 |
| `scripts/` | `export_ai_session_logs.py` | G9 |
| `experiments/` | локални експерименти (не са в git) | — |
| `docs/researches/` | учебните материали по дисциплините, само локално | — |

## Пускане на данните и модела

```bash
pip install -r requirements.txt
.venv/bin/python src/data_prepare/prepare.py                                # данните от суровия файл, версии v1–v6
.venv/bin/python src/train.py --config models/linear_svm.yaml --split validation
```

Test се пуска с `--split test` само веднъж, в края. Отчетът се записва в `reports/`, артефактът в `models/`.

API и Docker ще бъдат описани, когато бъдат готови (групи G6 и G8).

## Лог на AI сесиите

Университетът изисква архив на разговорите с AI асистента. Компактните архиви (gzip JSONL с дата, час и модел) са в [`docs/ai_session_logs/archive/`](docs/ai_session_logs/archive/), а описанието е в [`docs/ai_session_logs/README.md`](docs/ai_session_logs/README.md).

Обновяване:

```bash
python3 scripts/export_ai_session_logs.py
```

Моделът по сесии се задава в `docs/ai_session_logs/export_config.json`.
