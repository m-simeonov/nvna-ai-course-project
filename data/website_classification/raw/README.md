# Суров файл: Company Classification

Пълният файл `classification-dataset-v1.csv` не е в git:

- 381 MB, а GitHub приема до 100 MB;
- лицензът е „Unknown“, затова не разпространяваме копие публично.

| | |
|---|---|
| Оригинален източник | [Kaggle: charanpuvvala/company-classification](https://www.kaggle.com/datasets/charanpuvvala/company-classification) |
| Копие (само за акаунти на ВВМУ) | *линкът към Google Drive ще бъде добавен* |
| Размер | 381 MB, 73 974 реда, 13 категории |
| SHA256 | виж `SHA256SUMS` в тази папка |

## Как да го получиш

1. Изтегли файла от Kaggle или от копието в Drive и го сложи в тази папка.
2. Провери целостта от тази папка: `shasum -a 256 -c SHA256SUMS`.

### Сваляне от Kaggle (команда)

Нужни са Kaggle акаунт и API токен, настроен по [документацията на Kaggle](https://www.kaggle.com/docs/api). Командите се пускат от корена на проекта.

**macOS / Linux**

```bash
python -m pip install kaggle
mkdir -p data/website_classification/raw
kaggle datasets download -d charanpuvvala/company-classification -p data/website_classification/raw --unzip
```

**Windows (PowerShell)**

```powershell
python -m pip install kaggle
New-Item -ItemType Directory -Force data\website_classification\raw
kaggle datasets download -d charanpuvvala/company-classification -p data\website_classification\raw --unzip
```

Без CLI: свали ръчно от страницата на набора в Kaggle и разархивирай тук. След това тук трябва да има `classification-dataset-v1.csv`.

Пътят към файла е в `src/config/data_prepare.yaml` (`input.path`).



```
df["Category"].value_counts()) >>
Category
Professional Services             7328
Healthcare                        7170
Corporate Services                7035
Financials                        6848
Commercial Services & Supplies    6445
Media, Marketing & Sales          6373
Transportation & Logistics        6369
Information Technology            6186
Energy & Utilities                5764
Consumer Staples                  5393
Industrials                       3414
Consumer Discretionary            2964
Materials                         2685
```

```
Shape:  (73974, 10)
Info
Data columns (total 10 columns):
 #   Column            Non-Null Count  Dtype
---  ------            --------------  -----
 0   Category          73974 non-null  str  
 1   website           73974 non-null  str  
 2   company_name      73974 non-null  str  
 3   homepage_text     73305 non-null  str  
 4   h1                46653 non-null  str  
 5   h2                53212 non-null  str  
 6   h3                44659 non-null  str  
 7   nav_link_text     48050 non-null  str  
 8   meta_keywords     23672 non-null  str  
 9   meta_description  66886 non-null  str  
```