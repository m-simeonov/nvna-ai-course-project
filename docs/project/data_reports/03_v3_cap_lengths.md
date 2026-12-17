# Профил на данните: 03_v3_cap_lengths

Генерирано от `src/data_prepare/analysis.py`.

## Обем

- Редове: 73 974
- Размер на файла: 344.9 MB
- Знаци в текстовите колони: 338 690 358

| column | non_null | null_share | blank | chars | char_share |
|---|---|---|---|---|---|
| company_name | 73 974 | 0.0% | 0 | 1 874 988 | 0.6% |
| homepage_text | 72 671 | 1.8% | 0 | 282 568 496 | 83.4% |
| h1 | 46 622 | 37.0% | 0 | 3 370 314 | 1.0% |
| h2 | 53 208 | 28.1% | 0 | 9 266 735 | 2.7% |
| h3 | 44 650 | 39.6% | 0 | 8 685 551 | 2.6% |
| nav_link_text | 48 046 | 35.1% | 0 | 15 203 480 | 4.5% |
| meta_keywords | 23 655 | 68.0% | 0 | 5 385 838 | 1.6% |
| meta_description | 66 865 | 9.6% | 0 | 12 334 956 | 3.6% |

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
| homepage_text | 3 888 | 2 887 | 3 716 | 0.96 | 1 | 1 634 | 4 843 | 21 319 | 24 701 | 6.2% |
| h1 | 72 | 44 | 81 | 1.12 | 1 | 26 | 83 | 460 | 460 | 6.4% |
| h2 | 174 | 111 | 212 | 1.22 | 1 | 52 | 215 | 1 139 | 1 776 | 8.7% |
| h3 | 195 | 114 | 261 | 1.34 | 1 | 51 | 236 | 1 350 | 2 305 | 9.8% |
| nav_link_text | 316 | 170 | 460 | 1.45 | 1 | 73 | 376 | 2 355 | 4 334 | 10.9% |
| meta_keywords | 228 | 149 | 250 | 1.10 | 1 | 83 | 255 | 1 361 | 1 361 | 6.0% |
| meta_description | 184 | 155 | 92 | 0.50 | 1 | 136 | 217 | 437 | 437 | 2.4% |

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
| homepage_text / percentile_99 | 21 319 | 727 | 1.0% | 6.2% |
| homepage_text / iqr_log | 24 701 | 0 | 0.0% | 0.0% |
| h1 / percentile_99 | 460 | 0 | 0.0% | 0.0% |
| h1 / iqr_log | 460 | 608 | 1.3% | 8.3% |
| h2 / percentile_99 | 1 139 | 529 | 1.0% | 8.7% |
| h2 / iqr_log | 1 776 | 0 | 0.0% | 0.0% |
| h3 / percentile_99 | 1 350 | 447 | 1.0% | 9.8% |
| h3 / iqr_log | 2 305 | 0 | 0.0% | 0.0% |
| nav_link_text / percentile_99 | 2 355 | 481 | 1.0% | 10.9% |
| nav_link_text / iqr_log | 4 334 | 0 | 0.0% | 0.0% |
| meta_keywords / percentile_99 | 1 361 | 0 | 0.0% | 0.0% |
| meta_keywords / iqr_log | 1 361 | 0 | 0.0% | 0.0% |
| meta_description / percentile_99 | 437 | 0 | 0.0% | 0.0% |
| meta_description / iqr_log | 437 | 2 655 | 4.0% | 9.4% |

`threshold` е границата в знаци, `cells` е броят outliers, `cell_share` е делът им от клетките, а `char_share` е делът им от знаците на колоната.

## Дубликати

- Напълно еднакви редове: 39
- Повтарящ се `homepage_text`: 1 060
- Текстове с еднакъв `homepage_text`, но различен `Category`: 99

## Най-дългите клетки в `homepage_text`

| ред | Category | website | length |
|---|---|---|---|
| 189 | Healthcare | glebehealthcare.com | 24 701 |
| 42349 | Corporate Services | northgatetraining.co.uk | 24 701 |
| 42446 | Corporate Services | nnnpropertiesgroup.com | 24 701 |
| 42890 | Media, Marketing & Sales | gobigevent.com | 24 701 |
| 43272 | Corporate Services | tatz.co.za | 24 701 |
| 43276 | Media, Marketing & Sales | cartermg.com | 24 701 |
| 43312 | Corporate Services | westcottproperties.com | 24 701 |
| 43328 | Corporate Services | firstchoicebb.com.au | 24 701 |
| 43636 | Corporate Services | fitness-havit.co.uk | 24 701 |
| 43700 | Corporate Services | mynorandassociates.com | 24 701 |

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
