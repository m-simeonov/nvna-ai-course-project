import argparse
import re
import warnings
from pathlib import Path

import pandas as pd
import yaml
from bs4 import BeautifulSoup, MarkupResemblesLocatorWarning

import analysis

# BeautifulSoup предупреждава, когато текстът прилича на име на файл или URL.
# Подаваме му обикновен текст и това е очаквано.
warnings.filterwarnings("ignore", category=MarkupResemblesLocatorWarning)

ROOT = Path(__file__).resolve().parents[2]
CONFIG_PATH = ROOT / "src" / "config" / "data_prepare.yaml"

# Текстовите полета, в които може да са останали JavaScript / CSS.
TEXT_COLUMNS = [
    "company_name",
    "homepage_text",
    "h1",
    "h2",
    "h3",
    "nav_link_text",
    "meta_keywords",
    "meta_description",
]

# @media (...) { ... }, @font-face { ... } и т.н.: махаме заглавието до `{`.
_CSS_AT_RULE_HEADER = re.compile(r"@[\w-]+[^{};]*(?=\{)")
# Най-вътрешен блок { ... }. Махаме и селектора пред него, но само когато е
# залепен за `{` (`.st0{`) или започва с `.`/`#` (`.menu {`), за да не изядем
# обикновена дума, която стои пред скобата (`more information. {...}`).
_BRACE_BLOCK = re.compile(r"(?:[.#][^\s{}]*\s*|[^\s{}]*)\{[^{}]*\}")

# Base64 (вградена картинка или шрифт): поне два реда подред по 60+ знака от
# `A-Za-z0-9+/`. Единичен дълъг токен не се маха нарочно: `/` е в азбуката и такъв
# израз хваща обикновени пътища (`content/uploads/2019/...`) и списъци (`Design/Create/...`).
_BASE64_BLOCK = re.compile(r"(?:[A-Za-z0-9+/]{60,}={0,2}[ \t]*\r?\n){2,}[A-Za-z0-9+/]*={0,2}")

# Всякаква поредица от интервали, табове и нови редове (след махането на кода
# на негово място са останали много празни места).
_WHITESPACE = re.compile(r"\s+")


def load_config() -> dict:
    with CONFIG_PATH.open(encoding="utf-8") as f:
        return yaml.safe_load(f)


def load_raw(config: dict) -> pd.DataFrame:
    path = ROOT / config["input"]["path"]
    if not path.is_file():
        raise FileNotFoundError(
            f"Няма входен файл: {path}\n"
            "Свали го по инструкциите в data/website_classification/raw/README.md"
        )
    return pd.read_csv(path)


def load_processed(config: dict, version: str) -> tuple[pd.DataFrame, Path]:
    """Зарежда вече записана версия (за продължаване с `--from`)."""
    path = ROOT / config["output"][version]
    if not path.is_file():
        raise FileNotFoundError(
            f"Няма записана версия: {path}\n"
            "Пусни скрипта без `--from`, за да се създаде от суровия файл."
        )
    return pd.read_csv(path), path


def remove_js_css(text: str) -> str:
    """Маха HTML, JavaScript, CSS и base64 блокове, останали в текста от сайта.

    Три части, защото кодът е различен:
      0. Base64 блок: само многоредов (виж `_BASE64_BLOCK`). Трябва да мине преди
         свиването на интервалите, защото разчита на новите редове.
      1. Код като обикновен текст (GTM скриптове, CSS правила, `{{ шаблони }}`):
         парсерът не го разпознава. Евристика: в нормален текст почти няма
         фигурни скоби, затова всеки блок `{ ... }` се приема за код.
      2. Истински HTML (`<script>`, `<style>`, коментари, други тагове): за него
         ползваме парсер (BeautifulSoup), а не регулярни изрази.

    Редът е важен: ако HTML парсерът мине първи, той приема `<l;j++){...` от
    минимизиран JavaScript за начало на таг, изяжда `{` и оставя `}` без двойка.

    Интервалите не се нормализират, това е отделна стъпка.
    """
    # Евтини проверки с `in`: в повечето текстове няма нито `{`, нито `<`, а
    # регулярните изрази и парсерът минават през целия текст.
    if "\n" in text:
        text = _BASE64_BLOCK.sub(" ", text)
    if "{" in text:
        text = _CSS_AT_RULE_HEADER.sub(" ", text)
        # Вложените блокове се махат отвътре навън, докато текстът спре да се променя.
        previous = None
        while previous != text:
            previous = text
            text = _BRACE_BLOCK.sub(" ", text)
    if "<" in text:
        text = BeautifulSoup(text, "html.parser").get_text(" ")
    return text


def collapse_whitespace(text: str) -> str | None:
    """Свива всяка поредица от интервали, табове и нови редове до един интервал
    и маха интервалите в краищата. Клетка без съдържание става липсваща (None).

    Последното е нужно, за да са еднакви резултатът от пълното пускане и от
    продължаването с `--from`: записан в CSV, празен низ така или иначе се чете
    като липсваща стойност.
    """
    return _WHITESPACE.sub(" ", text).strip() or None


def cap_lengths(df: pd.DataFrame, config: dict) -> pd.DataFrame:
    """Оставя първите N знака на всяка колона, като N е в `caps` в конфигурацията.

    Редът и етикетът се пазят: само една колона е аномална, не целият ред.
    Границите са фиксирани числа (не се смятат при всяко пускане), за да се
    прилагат същите при реална употреба. Как са получени: виж data_prepare.md.
    """
    for column, limit in config["caps"].items():
        df[column] = df[column].str.slice(0, limit)
    return df


def per_cell(func):
    """Прави функция за една клетка (текст -> текст) стъпка за цялата таблица."""

    def step(df: pd.DataFrame, config: dict) -> pd.DataFrame:
        df[TEXT_COLUMNS] = df[TEXT_COLUMNS].map(func, na_action="ignore")
        return df

    return step


# Стъпките по ред: (име на версията, функция df, config -> df). Всяка версия се
# получава от предишната. Името е ключ в `output` в data_prepare.yaml.
STEPS = [
    ("v1_no_js_css", per_cell(remove_js_css)),
    ("v2_clean_whitespace", per_cell(collapse_whitespace)),
    ("v3_cap_lengths", cap_lengths),
]


def save_processed(df: pd.DataFrame, relative_path: str) -> Path:
    path = ROOT / relative_path
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)
    print(f"Записано: {path.relative_to(ROOT)} ({len(df)} реда)")
    return path


def profile_step(df: pd.DataFrame, label: str, config: dict, file_path: Path) -> dict:
    """Анализ на данните на този етап: записва отчет в docs/ и го връща."""
    p = analysis.profile(df, TEXT_COLUMNS, label, file_path)
    report = analysis.write_report(p, ROOT / config["reports"]["dir"])
    print(f"Отчет: {report.relative_to(ROOT)}")
    return p


def main(start_from: str | None = None) -> None:
    config = load_config()
    names = [name for name, _ in STEPS]
    first = names.index(start_from) if start_from else 0

    if first == 0:
        # Пълно пускане: от суровия файл.
        df = load_raw(config)
        profiles = [profile_step(df, "00_raw", config, ROOT / config["input"]["path"])]
    else:
        # Продължаване: започваме от записания файл на предишната версия.
        previous = names[first - 1]
        df, path = load_processed(config, previous)
        profiles = [profile_step(df, f"{first:02d}_{previous}", config, path)]

    for number, (name, func) in enumerate(STEPS[first:], start=first + 1):
        df = func(df, config)
        path = save_processed(df, config["output"][name])
        profiles.append(profile_step(df, f"{number:02d}_{name}", config, path))

    # Сравнение на етапите в една таблица.
    summary = analysis.write_summary(profiles, ROOT / config["reports"]["dir"])
    print(f"Сравнение: {summary.relative_to(ROOT)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Подготовка на данните по стъпки.")
    parser.add_argument(
        "--from",
        dest="start_from",
        choices=[name for name, _ in STEPS],
        help="Започни от тази стъпка, като заредиш записания файл на предишната версия.",
    )
    main(parser.parse_args().start_from)
