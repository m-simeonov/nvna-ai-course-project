"""Измерваме едни и същи показатели преди и след всяка стъпка от подготовката."""

import pandas as pd


def get_column_stats(df, columns):
    """За всяка текстова колона броим липсите и измерваме дължината в знаци."""
    lengths = pd.DataFrame()
    blank = {}
    for column in columns:
        # Средна стойност има смисъл за броя знаци, не за самите думи.
        values = df[column].astype("string")
        lengths[column] = values.str.len()
        blank[column] = (values.str.strip() == "").sum()

    # describe() пропуска липсващите стойности. Транспонираме за един ред на колона.
    stats = lengths.describe().T
    stats["missing"] = df[columns].isna().sum()
    stats["blank"] = blank
    stats["chars"] = lengths.sum()
    return stats


def get_profile(df, columns, label, file_path=None):
    """Събира резултатите за един етап, без да променя данните."""
    stats = get_column_stats(df, columns)

    # Два сайта без текст не са доказателство за повторение.
    homepage = df["homepage_text"].fillna("")
    filled = df[homepage.str.strip() != ""]

    # Ако един текст има няколко категории, етикетът му е нееднозначен.
    categories_per_text = filled.groupby("homepage_text")["Category"].nunique()

    return {
        "label": label,
        "rows": len(df),
        "file_bytes": file_path.stat().st_size if file_path else None,
        "columns": stats,
        "total_chars": stats["chars"].sum(),
        "duplicate_rows": df.duplicated().sum(),
        "duplicate_texts": filled["homepage_text"].duplicated().sum(),
        "conflicting_texts": (categories_per_text > 1).sum(),
        "categories": df["Category"].value_counts(),
    }


def write_report(result, directory):
    """Записва таблиците от pandas в отчета на етапа."""
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"{result['label']}.md"
    report = f"""# Профил на данните: {result['label']}

- Редове: {result['rows']}
- Знаци в текстовите колони: {result['total_chars']}
- Повторения на цели редове: {result['duplicate_rows']}
- Повторения на непразен homepage_text: {result['duplicate_texts']}
- Текстове с повече от една категория: {result['conflicting_texts']}

## Текстови колони

`missing` са липсващите стойности, а `blank` са празните низове и тези само с интервали.
`chars` е общият брой знаци. `count` е броят на наличните стойности.
`mean` е средната дължина, `std` е стандартното отклонение, `min` и `max` са
най-малката и най-голямата дължина. `25%`, `50%` (медиана) и `75%` са квартилите.

```
{result['columns'].round(1).to_string(index_names=False)}
```

## Брой записи по категории

```
{result['categories'].to_string()}
```
"""
    path.write_text(report, encoding="utf-8")
    return path


def write_summary(profiles, directory):
    """Сравнява етапите от текущото пускане. За v6 MB е от локалния комбиниран CSV."""
    rows = []
    for result in profiles:
        homepage = result["columns"].loc["homepage_text"]
        size = result["file_bytes"]
        rows.append({
            "етап": result["label"],
            "редове": result["rows"],
            "MB": size / 1_000_000 if size is not None else None,
            "знаци": result["total_chars"],
            "без текст": int(homepage["missing"] + homepage["blank"]),
            "медиана": homepage["50%"],
            "максимум": homepage["max"],
        })

    table = pd.DataFrame(rows).round(1)
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / "summary.md"
    report = f"""# Сравнение на етапите от последното пускане

Последните три колони са за `homepage_text`. Размерът на v6 е файлът `v6_combined` (всички редове със `split`), не трите дяла поотделно.

```
{table.to_string(index=False)}
```
"""
    path.write_text(report, encoding="utf-8")
    return path

