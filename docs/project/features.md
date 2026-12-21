# Признаци и обучение

След `v6_split` данните са в три CSV файла (train / validation / test). Обучението е отделен слой: конфигурация на блоковете, конфигурация на модела, скриптове `src/features.py`, `src/train.py`, `src/report.py`.

## Конфигурация

| Път | Роля |
|---|---|
| `src/config/features/*.yaml` | Блокове и TF-IDF параметри по блок; общи `max_features`, `sublinear_tf`, `stop_words` |
| `src/config/models/*.yaml` | Име, клас на модела (`LinearSVC`, …), хиперпараметри, ред `features:` към набор признаци |

Нов експеримент със същия модел: копие на YAML (напр. `linear_svm_c1.yaml`) или смяна на `features:` към друг файл (напр. `no_company_name.yaml`). Кодът не се пипа.

Пример пускане:

```
.venv/bin/python src/train.py --config models/linear_svm.yaml --split validation
.venv/bin/python src/train.py --config models/linear_svm.yaml --split test   # само финален пуск
```

## TF-IDF (`src/features.py`)

- За всеки блок в конфигурацията: колона, `analyzer` (`word` или `char_wb`), `ngram_range`, `min_df`, `weight`.
- `TfidfVectorizer` се **учи само върху train**; validation и test се `transform`.
- Празна клетка → празен низ → нулев вектор в този блок.
- Матриците на блоковете се слепват (`hstack`); `weight` е множител върху sparse матрицата на блока.

Пътищата към train/validation/test идват от `v6_split` в `src/config/data_prepare.yaml`.

## Артефакти

- `models/<име>.joblib` — модел, векторизатори, тегла, копие на двата конфига (в `.gitignore`).
- `reports/<име>_<split>.md` — macro-F1, accuracy, F1 по клас, confusion matrix, пълни/непълни редове, време и размер (в `.gitignore`).

Няма сравнение между модели и няма `results.csv` на този етап.

## Нов набор признаци

1. Копирай `src/config/features/default.yaml` под ново име.
2. Добави/махни ред в `blocks:` или смени `ngram_range`, `analyzer`, `weight`.
3. В моделния YAML посочи новия файл в `features:`.

Стеминг и нови блокове следват същия шаблон (отделен YAML, без промяна на Python), докато не е нужна специална логика.