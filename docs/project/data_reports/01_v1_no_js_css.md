# Профил на данните: 01_v1_no_js_css

Генерирано от `src/data_prepare/analysis.py`.

## Обем

- Редове: 73 974
- Размер на файла: 394.8 MB
- Знаци в текстовите колони: 387 018 880

| column | non_null | null_share | blank | chars | char_share |
|---|---|---|---|---|---|
| company_name | 73 974 | 0.0% | 0 | 1 875 130 | 0.5% |
| homepage_text | 73 305 | 0.9% | 634 | 325 074 081 | 84.0% |
| h1 | 46 653 | 36.9% | 31 | 3 664 727 | 0.9% |
| h2 | 53 212 | 28.1% | 4 | 9 578 296 | 2.5% |
| h3 | 44 659 | 39.6% | 9 | 9 026 189 | 2.3% |
| nav_link_text | 48 050 | 35.0% | 4 | 16 195 354 | 4.2% |
| meta_keywords | 23 672 | 68.0% | 17 | 8 528 903 | 2.2% |
| meta_description | 66 886 | 9.6% | 21 | 13 076 200 | 3.4% |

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
| homepage_text | 4 435 | 3 211 | 7 096 | 1.60 | 1 | 1 832 | 5 306 | 22 625 | 625 925 | 10.0% |
| h1 | 79 | 44 | 201 | 2.56 | 0 | 26 | 84 | 529 | 32 314 | 13.0% |
| h2 | 180 | 111 | 284 | 1.58 | 0 | 52 | 216 | 1 141 | 15 088 | 11.3% |
| h3 | 202 | 114 | 414 | 2.05 | 0 | 51 | 237 | 1 365 | 43 600 | 12.8% |
| nav_link_text | 337 | 170 | 1 724 | 5.11 | 1 | 73 | 377 | 2 386 | 342 451 | 16.1% |
| meta_keywords | 360 | 149 | 9 976 | 27.69 | 0 | 83 | 255 | 2 026 | 1 435 749 | 39.9% |
| meta_description | 195 | 155 | 375 | 1.92 | 0 | 136 | 217 | 660 | 82 976 | 6.5% |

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
| company_name / iqr_log | 64 | 645 | 0.9% | 2.6% |
| homepage_text / percentile_99 | 22 625 | 734 | 1.0% | 10.0% |
| homepage_text / iqr_log | 26 143 | 531 | 0.7% | 8.5% |
| h1 / percentile_99 | 529 | 466 | 1.0% | 13.0% |
| h1 / iqr_log | 474 | 589 | 1.3% | 14.7% |
| h2 / percentile_99 | 1 141 | 532 | 1.0% | 11.3% |
| h2 / iqr_log | 1 797 | 205 | 0.4% | 6.6% |
| h3 / percentile_99 | 1 365 | 447 | 1.0% | 12.8% |
| h3 / iqr_log | 2 329 | 153 | 0.3% | 7.2% |
| nav_link_text / percentile_99 | 2 386 | 481 | 1.0% | 16.1% |
| nav_link_text / iqr_log | 4 363 | 127 | 0.3% | 9.2% |
| meta_keywords / percentile_99 | 2 026 | 237 | 1.0% | 39.9% |
| meta_keywords / iqr_log | 1 361 | 430 | 1.8% | 43.7% |
| meta_description / percentile_99 | 660 | 667 | 1.0% | 6.5% |
| meta_description / iqr_log | 437 | 2 679 | 4.0% | 14.5% |

`threshold` е границата в знаци, `cells` е броят outliers, `cell_share` е делът им от клетките, а `char_share` е делът им от знаците на колоната.

## Дубликати

- Напълно еднакви редове: 39
- Повтарящ се `homepage_text`: 1 001
- Текстове с еднакъв `homepage_text`, но различен `Category`: 85

## Най-дългите клетки в `homepage_text`

| ред | Category | website | length |
|---|---|---|---|
| 66080 | Consumer Staples | farmvilla.co.in | 625 925 |
| 39598 | Corporate Services | sjpproperties.com | 559 090 |
| 50708 | Media, Marketing & Sales | eventorbiz.com | 494 084 |
| 57328 | Consumer Discretionary | gonebeachin.com | 454 544 |
| 35154 | Corporate Services | blueforcestaffing.com | 364 606 |
| 53868 | Media, Marketing & Sales | gabrielmarketing.com | 316 075 |
| 64234 | Consumer Staples | buntingford-brewery.co.uk | 225 239 |
| 22204 | Healthcare | duncanregional.com | 216 344 |
| 35328 | Corporate Services | firstaidtraininginfo.co.uk | 210 432 |
| 61466 | Consumer Discretionary | allianceglobaled.org | 196 389 |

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
