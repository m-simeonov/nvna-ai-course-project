# Данни

[Метаданни за Company Classification](website_classification/METADATA.md) — произход, автор, лиценз, времеви обхват, формат и описание на колоните.

Използваме версия 1 на Charan Puvvala (Kaggle, 30.03.2020 г.). Посоченият източник People Data Labs е от 2019 г. За производния набор лицензът в Kaggle е `Unknown`. В Git са инструкции, метаданни, малка извадка в `raw_sample/` и обобщени отчети — не пълният оригинал.

```text
data/
  website_classification/
    METADATA.md                   описание на набора и ограниченията му
    raw/                          README.md; оригиналният CSV е само локално
    raw_sample/                   малка извадка (~400 реда) — структура на CSV, не за обучение
    processed/                    локални версии и дялове train / validation / test
```

| Слой | Предвидено за Git | Правило |
|---|---|---|
| `raw/` | README (+ локално целият CSV) | оригиналът не се качва в Git; виж [`raw/README.md`](website_classification/raw/README.md) |
| `raw_sample/` | извадка в Git | същите колони като raw; не се ползва в пайплайна за train/val/test |
| `processed/` | само `*.csv.zip` (три дяла) | CSV файловете са локално; zip-овете са в Git — виж [METADATA](website_classification/METADATA.md#какво-е-в-git-спрямо-processed) |
