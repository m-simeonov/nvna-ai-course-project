# Суров файл: Company Classification

Използваме [*Company classification* на Charan Puvvala](https://www.kaggle.com/datasets/charanpuvvala/company-classification), [версия 1 от 30.03.2020 г.](https://www.kaggle.com/api/v1/datasets/view/charanpuvvala/company-classification). Наборът включва текстове от фирмени сайтове и посочва като източник [People Data Labs (2019)](https://www.kaggle.com/datasets/peopledatalabssf/free-7-million-company-dataset). За проекта е необходим файлът на Puvvala, а не целият фирмен каталог на People Data Labs.

Лицензът на *Company classification* е `Unknown`. CC BY 4.0 в актуалната документация на People Data Labs не е потвърден лиценз на този файл. **Пълният** CSV не се качва в Git. Финалните дялове за обучение са в репото като ZIP (`processed/*.csv.zip`); виж [METADATA](../METADATA.md). Оригиналът тук е за локална обработка.

| | |
|---|---|
| Оригинален източник | [Kaggle: charanpuvvala/company-classification](https://www.kaggle.com/datasets/charanpuvvala/company-classification) |
| Файл и размер по Kaggle | `classification-dataset-v1.csv`, 399 850 400 байта |
| Структура | 73 974 реда, 10 колони, 13 категории |
| Проверка на целостта | Размер по Kaggle; по избор локално `shasum -a 256` (не е задължително за курсовия проект) |

## Как да го получиш

1. При правомерен достъп изтегли версия 1 от Kaggle и разархивирай CSV файла в тази папка.
2. По избор: `shasum -a 256 classification-dataset-v1.csv` и сравни с локална бележка. Размерът сам по себе си не доказва идентичност.
3. За дяловете train/validation/test без пълен пайплайн виж [възпроизвеждане в METADATA](../METADATA.md#възпроизвеждане-на-дяловете).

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