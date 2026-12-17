# Профил на данните: 02_v2_clean_whitespace

Генерирано от `src/data_prepare/analysis.py`.

## Обем

- Редове: 73 974
- Размер на файла: 364.7 MB
- Знаци в текстовите колони: 357 200 405

| column | non_null | null_share | blank | chars | char_share |
|---|---|---|---|---|---|
| company_name | 73 974 | 0.0% | 0 | 1 874 988 | 0.5% |
| homepage_text | 72 671 | 1.8% | 0 | 295 486 281 | 82.7% |
| h1 | 46 622 | 37.0% | 0 | 3 630 428 | 1.0% |
| h2 | 53 208 | 28.1% | 0 | 9 529 633 | 2.7% |
| h3 | 44 650 | 39.6% | 0 | 8 975 858 | 2.5% |
| nav_link_text | 48 046 | 35.1% | 0 | 16 129 952 | 4.5% |
| meta_keywords | 23 655 | 68.0% | 0 | 8 520 436 | 2.4% |
| meta_description | 66 865 | 9.6% | 0 | 13 052 829 | 3.7% |

## Разпределение на дължината

Дължина = брой знаци в клетката. Смята се само за клетките, които не са липсващи (`null`).

- **mean (средна)**: сборът на дължините, разделен на броя клетки.
- **median (медиана)**: дължината, която е по-малка от половината клетки. Ако средната е
  много по-голяма от медианата, малко много дълги клетки я дърпат нагоре.
- **std**: колко средно се отклоняват дължините от средната.
- **cv** = std / mean: разпръскване спрямо средната. Над 1 значи, че разпръскването е
  по-голямо от самата средна дължина.
- **p25, p75, p99**: перцентили. p99 е дължината, под която са 99% от клетките.
- **top1_share**: дял от всички знаци на колоната, който държат най-дългите 1% клетки.
- **blank**: клетки само от интервали или нови редове (без съдържание).

| column | mean | median | std | cv | min | p25 | p75 | p99 | max | top1_share |
|---|---|---|---|---|---|---|---|---|---|---|
| company_name | 25 | 24 | 10 | 0.41 | 4 | 18 | 30 | 62 | 113 | 2.9% |
| homepage_text | 4 066 | 2 887 | 6 735 | 1.66 | 1 | 1 634 | 4 843 | 21 319 | 624 955 | 10.3% |
| h1 | 78 | 44 | 200 | 2.57 | 1 | 26 | 83 | 524 | 32 305 | 13.0% |
| h2 | 179 | 111 | 281 | 1.57 | 1 | 52 | 215 | 1 139 | 15 088 | 11.3% |
| h3 | 201 | 114 | 408 | 2.03 | 1 | 51 | 236 | 1 350 | 43 154 | 12.7% |
| nav_link_text | 336 | 170 | 1 714 | 5.11 | 1 | 73 | 376 | 2 355 | 340 955 | 16.0% |
| meta_keywords | 360 | 149 | 9 980 | 27.71 | 1 | 83 | 255 | 2 025 | 1 435 749 | 39.9% |
| meta_description | 195 | 155 | 374 | 1.92 | 1 | 136 | 217 | 656 | 82 976 | 6.5% |

## Outliers (прекалено дълги клетки)

Outlier е клетка, която е много по-дълга от обичайното. Границата е дължина в знаци.
Клетка над нея е outlier. Сравняваме два метода:

1. **percentile_99**: границата е p99, т.е. най-дългите 1% клетки. Проста е, но винаги
   маркира 1%, дори да няма истински аномалии.
2. **iqr_log**: правилото на Tukey. Q1 и Q3 са 25-ият и 75-ият перцентил, а
   IQR = Q3 − Q1 е размерът на „средната половина“ от данните. Граница = Q3 + 1,5 × IQR.
   Смята се върху log(1 + дължина), а не върху самата дължина. Дължините имат дълга
   опашка надясно (повечето клетки са къси, малцина са огромни) и без логаритъм правилото
   маркира в повечето колони 6–9% от клетките, което е твърде много. Границата се връща
   обратно в знаци.

| column / method | threshold | cells | cell_share | char_share |
|---|---|---|---|---|
| company_name / percentile_99 | 62 | 690 | 0.9% | 2.8% |
| company_name / iqr_log | 64 | 643 | 0.9% | 2.6% |
| homepage_text / percentile_99 | 21 319 | 727 | 1.0% | 10.3% |
| homepage_text / iqr_log | 24 701 | 517 | 0.7% | 8.7% |
| h1 / percentile_99 | 524 | 465 | 1.0% | 12.9% |
| h1 / iqr_log | 460 | 608 | 1.3% | 14.9% |
| h2 / percentile_99 | 1 139 | 529 | 1.0% | 11.2% |
| h2 / iqr_log | 1 776 | 205 | 0.4% | 6.6% |
| h3 / percentile_99 | 1 350 | 447 | 1.0% | 12.7% |
| h3 / iqr_log | 2 305 | 150 | 0.3% | 7.1% |
| nav_link_text / percentile_99 | 2 355 | 481 | 1.0% | 16.0% |
| nav_link_text / iqr_log | 4 334 | 127 | 0.3% | 9.2% |
| meta_keywords / percentile_99 | 2 025 | 237 | 1.0% | 39.9% |
| meta_keywords / iqr_log | 1 361 | 426 | 1.8% | 43.6% |
| meta_description / percentile_99 | 656 | 663 | 1.0% | 6.5% |
| meta_description / iqr_log | 437 | 2 655 | 4.0% | 14.4% |

`threshold` е границата в знаци, `cells` е броят outliers, `cell_share` е делът им от клетките, а `char_share` е делът им от знаците на колоната.

## Дубликати

- Напълно еднакви редове: 39
- Повтарящ се `homepage_text`: 1 060
- Текстове с еднакъв `homepage_text`, но различен `Category`: 99

## Най-дългите клетки в `homepage_text`

| ред | Category | website | length |
|---|---|---|---|
| 66080 | Consumer Staples | farmvilla.co.in | 624 955 |
| 39598 | Corporate Services | sjpproperties.com | 556 322 |
| 57328 | Consumer Discretionary | gonebeachin.com | 423 760 |
| 50708 | Media, Marketing & Sales | eventorbiz.com | 422 235 |
| 35154 | Corporate Services | blueforcestaffing.com | 344 412 |
| 53868 | Media, Marketing & Sales | gabrielmarketing.com | 295 923 |
| 64234 | Consumer Staples | buntingford-brewery.co.uk | 224 001 |
| 35328 | Corporate Services | firstaidtraininginfo.co.uk | 207 804 |
| 61466 | Consumer Discretionary | allianceglobaled.org | 182 440 |
| 29911 | Professional Services | mdlab.org | 177 859 |

## Класове

| Category | редове | дял |
|---|---|---|
| Professional Services | 7 328 | 9.9% |
| Healthcare | 7 170 | 9.7% |
| Corporate Services | 7 035 | 9.5% |
| Financials | 6 848 | 9.3% |
| Commercial Services & Supplies | 6 445 | 8.7% |
| Media, Marketing & Sales | 6 373 | 8.6% |
| Transportation & Logistics | 6 369 | 8.6% |
| Information Technology | 6 186 | 8.4% |
| Energy & Utilities | 5 764 | 7.8% |
| Consumer Staples | 5 393 | 7.3% |
| Industrials | 3 414 | 4.6% |
| Consumer Discretionary | 2 964 | 4.0% |
| Materials | 2 685 | 3.6% |
