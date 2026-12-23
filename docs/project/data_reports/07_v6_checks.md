# Проверка на дяловете v6

Еднократна проверка на v6 (запазен отчет; при нужда подобни проверки отиват в `analysis.py`).

## Редове

| дял | редове | уникални website | празен website |
|---|---|---|---|
| train | 51 076 | 51 076 | 0 |
| validation | 10 946 | 10 946 | 0 |
| test | 10 946 | 10 946 | 0 |
| общо | 72 968 | 72 968 | 0 |

В `v5_blocks`: 72 968 реда.

## Примери по категория и дял

| Category | train | validation | test |
|---|---|---|---|
| Professional Services | 5 063 | 1 085 | 1 085 |
| Healthcare | 4 990 | 1 069 | 1 069 |
| Corporate Services | 4 866 | 1 043 | 1 043 |
| Financials | 4 752 | 1 019 | 1 019 |
| Commercial Services & Supplies | 4 462 | 956 | 956 |
| Media, Marketing & Sales | 4 384 | 939 | 939 |
| Transportation & Logistics | 4 355 | 933 | 933 |
| Information Technology | 4 249 | 910 | 911 |
| Energy & Utilities | 3 989 | 855 | 855 |
| Consumer Staples | 3 728 | 799 | 799 |
| Industrials | 2 338 | 501 | 501 |
| Consumer Discretionary | 2 041 | 438 | 438 |
| Materials | 1 859 | 399 | 398 |
| общо | 51 076 | 10 946 | 10 946 |

Празни клетки (категория без примери в дял): 0 от 39.

## Общи `website` между дяловете

| двойка | общи website |
|---|---|
| train – validation | 0 |
| train – test | 0 |
| validation – test | 0 |

## Общ непразен `homepage_text` между дяловете

| двойка | общи текстове |
|---|---|
| train – validation | 118 |
| train – test | 129 |
| validation – test | 37 |

Това е информация, не провал. Общ текст не значи общ сайт (шаблонни страници или една и съща фраза), затова не се премахва автоматично.

## Пълни и непълни записи

| дял | пълни | непълни | празен company_name | празен website | празен homepage_text | празен page_summary |
|---|---|---|---|---|---|---|
| train | 49 621 | 1 455 | 6 | 0 | 909 | 937 |
| validation | 10 624 | 322 | 1 | 0 | 192 | 228 |
| test | 10 642 | 304 | 0 | 0 | 196 | 182 |

## Резултат

Всички проверки на редове, категории и пресичания по `website` са успешни.
