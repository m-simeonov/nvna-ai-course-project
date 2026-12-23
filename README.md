# Автоматично определяне на бизнес категория от съдържание на фирмен уебсайт

Курсов проект, магистратура „Изкуствен интелект“, ВВМУ „Н. Й. Вапцаров“.

Според [карта v2](docs/task/02_idea_card_v2.md) моделът избира една от 13 бизнес категории по име, домейн и предоставен текст от сайта. [Работният план](docs/project/plans/tasks_v2/README.md) описва стъпките за реализация и проверка.

**Данни:** [Company classification](https://www.kaggle.com/datasets/charanpuvvala/company-classification) на Charan Puvvala, версия 1 от 30.03.2020 г. Лицензът в Kaggle е `Unknown`. Виж [произхода и ограниченията за употреба](data/website_classification/METADATA.md) и [инструкциите за локално получаване](data/website_classification/raw/README.md).

**Текущо в кода:** подготовка на данните, признаци по блокове, обучение на класификатора и отчети. Съпоставката с MCC, бизнес правилата и скенерът от [първоначалния епик](docs/project/plans/01_epic_plan.md) са [идеи за бъдещо развитие](docs/project/plans/tasks_v2/18_future_development.md).

**Първоначална карта на идеята** (изпратена за оценка, 21.12.2026): [`docs/task/02_idea_card.md`](docs/task/02_idea_card.md). Проверка на формулировката спрямо изискванията: [`docs/task/01_task_formulation_and_idea_check.md`](docs/task/01_task_formulation_and_idea_check.md).

## Структура

| Път | Съдържание | Група в първоначалния епик |
|---|---|---|
| `docs/task/` | карта на идеята и проверка на формулировката | G1, G9 |
| `docs/project/plans/` | [задачи v2](docs/project/plans/tasks_v2/README.md) и исторически епик | всички |
| `docs/project/` | документация по подготовката, признаците и отчетите | G2, G9 |
| `docs/ai_session_logs/` | архив на AI сесиите (виж по-долу) | G9 |
| `data/website_classification/` | Метаданни, оригинал и обработени версии `v1`–`v6`. Виж [правилата за локално съхранение](data/README.md) | G2 |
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
