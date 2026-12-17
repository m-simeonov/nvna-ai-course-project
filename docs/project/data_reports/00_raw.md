# Профил на данните: 00_raw

Генерирано от `src/data_prepare/analysis.py`.

## Обем

- Редове: 73 974
- Размер на файла: 399.9 MB
- Знаци в текстовите колони: 391 679 919

| column | non_null | null_share | blank | chars | char_share |
|---|---|---|---|---|---|
| company_name | 73 974 | 0.0% | 0 | 1 875 191 | 0.5% |
| homepage_text | 73 305 | 0.9% | 633 | 329 367 820 | 84.1% |
| h1 | 46 653 | 36.9% | 0 | 3 733 476 | 1.0% |
| h2 | 53 212 | 28.1% | 0 | 9 654 554 | 2.5% |
| h3 | 44 659 | 39.6% | 0 | 9 120 592 | 2.3% |
| nav_link_text | 48 050 | 35.0% | 0 | 16 298 355 | 4.2% |
| meta_keywords | 23 672 | 68.0% | 0 | 8 534 992 | 2.2% |
| meta_description | 66 886 | 9.6% | 0 | 13 094 939 | 3.3% |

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
| homepage_text | 4 493 | 3 228 | 8 475 | 1.89 | 1 | 1 843 | 5 345 | 22 775 | 883 048 | 10.6% |
| h1 | 80 | 45 | 209 | 2.62 | 1 | 26 | 84 | 545 | 32 314 | 14.0% |
| h2 | 181 | 111 | 341 | 1.88 | 1 | 52 | 216 | 1 145 | 40 539 | 11.9% |
| h3 | 204 | 114 | 454 | 2.22 | 1 | 51 | 238 | 1 378 | 43 600 | 13.5% |
| nav_link_text | 339 | 170 | 1 740 | 5.13 | 1 | 73 | 378 | 2 448 | 345 861 | 16.2% |
| meta_keywords | 361 | 149 | 9 976 | 27.67 | 1 | 83 | 255 | 2 026 | 1 435 749 | 39.9% |
| meta_description | 196 | 155 | 377 | 1.92 | 1 | 136 | 217 | 661 | 82 976 | 6.6% |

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
| homepage_text / percentile_99 | 22 775 | 734 | 1.0% | 10.6% |
| homepage_text / iqr_log | 26 388 | 532 | 0.7% | 9.1% |
| h1 / percentile_99 | 545 | 467 | 1.0% | 14.0% |
| h1 / iqr_log | 474 | 624 | 1.3% | 16.1% |
| h2 / percentile_99 | 1 145 | 531 | 1.0% | 11.9% |
| h2 / iqr_log | 1 797 | 214 | 0.4% | 7.3% |
| h3 / percentile_99 | 1 378 | 447 | 1.0% | 13.5% |
| h3 / iqr_log | 2 354 | 156 | 0.3% | 8.0% |
| nav_link_text / percentile_99 | 2 448 | 481 | 1.0% | 16.2% |
| nav_link_text / iqr_log | 4 392 | 128 | 0.3% | 9.2% |
| meta_keywords / percentile_99 | 2 026 | 237 | 1.0% | 39.9% |
| meta_keywords / iqr_log | 1 361 | 430 | 1.8% | 43.7% |
| meta_description / percentile_99 | 661 | 669 | 1.0% | 6.6% |
| meta_description / iqr_log | 437 | 2 692 | 4.0% | 14.6% |

`threshold` е границата в знаци, `cells` е броят outliers, `cell_share` е делът им от клетките, а `char_share` е делът им от знаците на колоната.

## Дубликати

- Напълно еднакви редове: 39
- Повтарящ се `homepage_text`: 999
- Текстове с еднакъв `homepage_text`, но различен `Category`: 84

## Най-дългите клетки в `homepage_text`

| ред | Category | website | length |
|---|---|---|---|
| 68590 | Consumer Staples | leebeauty.com | 883 048 |
| 3562 | Commercial Services & Supplies | bothellfurniture.com | 823 618 |
| 66080 | Consumer Staples | farmvilla.co.in | 625 925 |
| 39598 | Corporate Services | sjpproperties.com | 559 090 |
| 50708 | Media, Marketing & Sales | eventorbiz.com | 494 084 |
| 57328 | Consumer Discretionary | gonebeachin.com | 454 694 |
| 35154 | Corporate Services | blueforcestaffing.com | 364 606 |
| 53868 | Media, Marketing & Sales | gabrielmarketing.com | 316 075 |
| 53210 | Consumer Discretionary | bigfootbasketball.co.uk | 250 715 |
| 64234 | Consumer Staples | buntingford-brewery.co.uk | 225 239 |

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
