"""Анализ (профил) на данните преди и след всяка стъпка от подготовката.

Идеята: преди да чистим, измерваме. Така всяка стъпка има доказателство защо е
нужна и какъв е ефектът (колко е спаднал размерът, как са се променили дължините).
Същата функция `profile()` се вика върху суровия файл и след всяка стъпка, а
отчетите се сравняват в `summary.md`.

Какво мери:
  1. Обем: редове, размер на файла, знаци по колони.
  2. Дължина на клетките: средна, медиана, разпръскване, перцентили, дял на
     най-дългите 1% клетки.
  3. Outliers (прекалено дълги клетки) по три метода.
  4. Дубликати, включително еднакъв текст с различен клас.
  5. Баланс на класовете.

Анализът само чете данните. Лек е: около 3 секунди на етап.
Кодът е умишлено с прост pandas, като в упражненията по курса.
"""

from math import ceil
from pathlib import Path

import numpy as np
import pandas as pd

# Колко от най-дългите клетки наричаме "най-дългите 1%".
TOP_SHARE = 0.01

# Методите за откриване на прекалено дълги клетки.
OUTLIER_METHODS = ["percentile_99", "iqr_log", "lognormal_975"]


# ---------------------------------------------------------------------------
# Дължина на клетките
# ---------------------------------------------------------------------------

def column_stats(df: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    """Обем и разпределение на дължината (в знаци) за всяка текстова колона."""
    rows = []
    for column in columns:
        text = df[column]
        lengths = text.str.len().dropna()
        total = lengths.sum()
        longest = lengths.nlargest(max(1, ceil(len(lengths) * TOP_SHARE)))
        rows.append(
            {
                "column": column,
                "non_null": len(lengths),
                "null_share": 1 - len(lengths) / len(df),
                # Клетки само от интервали/нови редове: без съдържание.
                "blank": int(text.dropna().str.fullmatch(r"\s*").sum()),
                "chars": int(total),
                "mean": lengths.mean(),
                "median": lengths.median(),
                "std": lengths.std(),
                "cv": lengths.std() / lengths.mean(),
                "min": lengths.min(),
                "p25": lengths.quantile(0.25),
                "p75": lengths.quantile(0.75),
                "p99": lengths.quantile(0.99),
                "max": lengths.max(),
                "top1_share": longest.sum() / total,
            }
        )
    stats = pd.DataFrame(rows).set_index("column")
    stats["char_share"] = stats["chars"] / stats["chars"].sum()
    return stats


# ---------------------------------------------------------------------------
# Outliers
# ---------------------------------------------------------------------------

def outlier_threshold(lengths: pd.Series, method: str) -> float:
    """Горна граница на дължината (в знаци): клетка над нея е outlier.

    percentile_99  Границата е 99-ият перцентил: най-дългите 1% клетки.
    iqr_log        Правилото на Tukey върху логаритъма на дължината:
                   Q3 + 1.5 * (Q3 - Q1), където Q1 и Q3 са 25-ият и 75-ият
                   перцентил. Логаритъмът е нужен, защото дължините имат дълга
                   опашка надясно. Резултатът се връща обратно в знаци.
    lognormal_975  Приемаме, че ln(1 + дължина) е приблизително нормално, и оценяваме
                   параметрите устойчиво (не се влияят от самите outliers):
                   m = медиана, s = IQR / 1,349 (за нормално разпределение IQR = 1,349 * сигма).
                   Граница = m + 1,96 * s, т.е. 97,5-ият перцентил на нормалното
                   разпределение. Резултатът се връща обратно в знаци.
    """
    if method == "percentile_99":
        return lengths.quantile(0.99)
    if method == "lognormal_975":
        logged = np.log1p(lengths)
        sigma = (logged.quantile(0.75) - logged.quantile(0.25)) / 1.349
        return np.expm1(logged.median() + 1.96 * sigma)
    if method == "iqr_log":
        logged = np.log1p(lengths)
        q1, q3 = logged.quantile(0.25), logged.quantile(0.75)
        return np.expm1(q3 + 1.5 * (q3 - q1))
    raise ValueError(f"Непознат метод: {method}")


def outlier_stats(df: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    """За всяка колона и метод: граница, брой клетки и дял от знаците."""
    rows = []
    for column in columns:
        lengths = df[column].str.len().dropna()
        for method in OUTLIER_METHODS:
            threshold = outlier_threshold(lengths, method)
            outliers = lengths[lengths > threshold]
            rows.append(
                {
                    "column": column,
                    "method": method,
                    "threshold": threshold,
                    "cells": len(outliers),
                    "cell_share": len(outliers) / len(lengths),
                    "char_share": outliers.sum() / lengths.sum(),
                }
            )
    return pd.DataFrame(rows)


def outlier_rows(df: pd.DataFrame, column: str, method: str = "percentile_99") -> pd.DataFrame:
    """Редовете с прекалено дълга клетка в `column` (за разглеждане или за лимит)."""
    lengths = df[column].str.len()
    threshold = outlier_threshold(lengths.dropna(), method)
    rows = df.loc[lengths > threshold, ["Category", "website"]].copy()
    rows["length"] = lengths[rows.index]
    return rows.sort_values("length", ascending=False)


# ---------------------------------------------------------------------------
# Дубликати
# ---------------------------------------------------------------------------

def duplicate_stats(df: pd.DataFrame, text_column: str = "homepage_text") -> dict:
    """Дубликати: пълни редове, еднакъв текст и еднакъв текст с различен клас.

    По `website` не броим: повтарящите се стойности са общи домейни (`uk.com`,
    `blogspot.com`), под които живеят различни компании, не дубликати.
    """
    # Празните клетки (NaN, "", само интервали) не са дубликати, те са липсващ текст.
    filled = df[~df[text_column].str.fullmatch(r"\s*", na=True)]
    labels_per_text = filled.groupby(text_column)["Category"].nunique()
    return {
        "full_rows": int(df.duplicated().sum()),
        "text": int(filled[text_column].duplicated().sum()),
        "text_with_different_category": int((labels_per_text > 1).sum()),
    }


# ---------------------------------------------------------------------------
# Профил и отчет
# ---------------------------------------------------------------------------

def profile(
    df: pd.DataFrame,
    columns: list[str],
    label: str,
    file_path: Path | None = None,
    top_n: int = 10,
) -> dict:
    """Събира всички измервания за един етап от подготовката в един речник."""
    stats = column_stats(df, columns)
    return {
        "label": label,
        "rows": len(df),
        "file_bytes": file_path.stat().st_size if file_path else None,
        "total_chars": int(stats["chars"].sum()),
        "columns": stats,
        "outliers": outlier_stats(df, columns),
        "duplicates": duplicate_stats(df),
        "categories": df["Category"].value_counts(),
        "longest": outlier_rows(df, "homepage_text").head(top_n),
    }


def _num(value) -> str:
    """Цяло число с интервал за хиляди."""
    return f"{int(round(value)):,}".replace(",", " ")


def _pct(value) -> str:
    return f"{value * 100:.1f}%"


def _md_table(df: pd.DataFrame, formats: dict | None = None) -> str:
    """Markdown таблица без допълнителни пакети. `formats`: колона -> функция."""
    formats = formats or {}
    header = [df.index.name or ""] + [str(c) for c in df.columns]
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    for index, row in df.iterrows():
        cells = [str(index)]
        for column in df.columns:
            value = row[column]
            if pd.isna(value):
                cells.append("-")
            else:
                cells.append(formats.get(column, str)(value))
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)


# Обяснения, които се слагат над таблиците във всеки отчет.
LENGTH_HELP = """\
Дължина = брой знаци в клетката. Смята се само за клетките, които не са липсващи (`null`).

- **mean (средна)**: сборът на дължините, разделен на броя клетки.
- **median (медиана)**: дължината, която е по-малка от половината клетки. Ако средната е
  много по-голяма от медианата, малко много дълги клетки я дърпат нагоре.
- **std**: колко средно се отклоняват дължините от средната.
- **cv** = std / mean: разпръскване спрямо средната. Над 1 значи, че разпръскването е
  по-голямо от самата средна дължина.
- **p25, p75, p99**: перцентили. p99 е дължината, под която са 99% от клетките.
- **top1_share**: дял от всички знаци на колоната, който държат най-дългите 1% клетки.
- **blank**: клетки само от интервали или нови редове (без съдържание)."""

OUTLIER_HELP = """\
Outlier е клетка, която е много по-дълга от обичайното. Границата е дължина в знаци.
Клетка над нея е outlier. Сравняваме три метода:

1. **percentile_99**: границата е p99, т.е. най-дългите 1% клетки. Проста е, но винаги
   маркира 1%, дори да няма истински аномалии.
2. **iqr_log**: правилото на Tukey. Q1 и Q3 са 25-ият и 75-ият перцентил, а
   IQR = Q3 − Q1 е размерът на „средната половина“ от данните. Граница = Q3 + 1,5 × IQR.
   Смята се върху log(1 + дължина), а не върху самата дължина. Дължините имат дълга
   опашка надясно (повечето клетки са къси, малцина са огромни) и без логаритъм правилото
   маркира в повечето колони 6–9% от клетките, което е твърде много. Границата се връща
   обратно в знаци.
3. **lognormal_975**: приемаме, че log(1 + дължина) е приблизително нормално.
   Оценяваме m = медиана и s = IQR / 1,349 (при нормално разпределение IQR = 1,349 × сигма;
   медианата и IQR не се влияят от самите outliers). Граница = m + 1,96 × s, т.е. 97,5-ият
   перцентил на нормалното разпределение: при добро съответствие над границата са около
   2,5% от клетките. Разликата с `iqr_log`: Tukey маркира само очевидните аномалии
   (при нормално разпределение 0,35% от клетките), а това правило отрязва по-ранно."""


def format_report(p: dict) -> str:
    """Чете се от човек: профилът като Markdown."""
    columns = p["columns"]
    out = [f"# Профил на данните: {p['label']}", ""]
    out.append("Генерирано от `src/data_prepare/analysis.py`.")
    out.append("")

    out.append("## Обем")
    out.append("")
    out.append(f"- Редове: {_num(p['rows'])}")
    if p["file_bytes"] is not None:
        out.append(f"- Размер на файла: {p['file_bytes'] / 1e6:.1f} MB")
    out.append(f"- Знаци в текстовите колони: {_num(p['total_chars'])}")
    out.append("")
    volume = columns[["non_null", "null_share", "blank", "chars", "char_share"]]
    out.append(
        _md_table(
            volume,
            {
                "non_null": _num,
                "null_share": _pct,
                "blank": _num,
                "chars": _num,
                "char_share": _pct,
            },
        )
    )
    out.append("")

    out.append("## Разпределение на дължината")
    out.append("")
    out.append(LENGTH_HELP)
    out.append("")
    spread = columns[
        ["mean", "median", "std", "cv", "min", "p25", "p75", "p99", "max", "top1_share"]
    ]
    spread_formats = {name: _num for name in spread.columns}
    spread_formats.update({"cv": lambda v: f"{v:.2f}", "top1_share": _pct})
    out.append(_md_table(spread, spread_formats))
    out.append("")

    out.append("## Outliers (прекалено дълги клетки)")
    out.append("")
    out.append(OUTLIER_HELP)
    out.append("")
    outliers = p["outliers"].copy()
    outliers["column / method"] = outliers["column"] + " / " + outliers["method"]
    outliers = outliers.set_index("column / method")[
        ["threshold", "cells", "cell_share", "char_share"]
    ]
    out.append(
        _md_table(
            outliers,
            {"threshold": _num, "cells": _num, "cell_share": _pct, "char_share": _pct},
        )
    )
    out.append("")
    out.append(
        "`threshold` е границата в знаци, `cells` е броят outliers, `cell_share` е делът им "
        "от клетките, а `char_share` е делът им от знаците на колоната."
    )
    out.append("")

    out.append("## Дубликати")
    out.append("")
    dup = p["duplicates"]
    out.append(f"- Напълно еднакви редове: {_num(dup['full_rows'])}")
    out.append(f"- Повтарящ се `homepage_text`: {_num(dup['text'])}")
    out.append(
        f"- Текстове с еднакъв `homepage_text`, но различен `Category`: "
        f"{_num(dup['text_with_different_category'])}"
    )
    out.append("")

    out.append("## Най-дългите клетки в `homepage_text`")
    out.append("")
    out.append(_md_table(p["longest"].rename_axis("ред"), {"length": _num}))
    out.append("")

    out.append("## Класове")
    out.append("")
    categories = p["categories"].to_frame("редове").rename_axis("Category")
    categories["дял"] = categories["редове"] / categories["редове"].sum()
    out.append(_md_table(categories, {"редове": _num, "дял": _pct}))
    out.append("")
    return "\n".join(out)


def format_summary(profiles: list[dict]) -> str:
    """Една таблица със основните числа за всички етапи, за да се сравняват."""
    rows = {}
    for p in profiles:
        homepage = p["columns"].loc["homepage_text"]
        rows[p["label"]] = {
            "редове": p["rows"],
            "файл (MB)": p["file_bytes"] / 1e6 if p["file_bytes"] else np.nan,
            "знаци": p["total_chars"],
            "homepage медиана": homepage["median"],
            "homepage p99": homepage["p99"],
            "homepage top1%": homepage["top1_share"],
            "homepage без съдържание": homepage["blank"],
            "еднакви редове": p["duplicates"]["full_rows"],
        }
    table = pd.DataFrame(rows).T.rename_axis("етап")
    formats = {c: _num for c in table.columns}
    formats["файл (MB)"] = lambda v: f"{v:.1f}"
    formats["homepage top1%"] = _pct
    return "\n".join(
        [
            "# Сравнение на етапите",
            "",
            "Всеки ред е профил на данните след съответната стъпка. Подробности "
            "в отчета на етапа (`<етап>.md`).",
            "",
            _md_table(table, formats),
            "",
        ]
    )


def write_report(p: dict, directory: Path) -> Path:
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"{p['label']}.md"
    path.write_text(format_report(p), encoding="utf-8")
    return path


def write_summary(profiles: list[dict], directory: Path) -> Path:
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / "summary.md"
    path.write_text(format_summary(profiles), encoding="utf-8")
    return path
