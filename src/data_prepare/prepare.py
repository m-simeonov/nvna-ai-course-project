"""Подготовка на данните v1–v6 (чистене → блокове → train/val/test).

Как се пуска — от корена на проекта (първо pip install -r requirements.txt):

  .venv/bin/python src/data_prepare/prepare.py
      от суровия CSV, всички стъпки (~30 s)

  .venv/bin/python src/data_prepare/prepare.py --from v2_cap_lengths
      чете вече записаната v1, пуска само v2 и нататък (~6 s)

Конфиг: src/config/data_prepare.yaml. Отчети: docs/project/data_reports/.
Подробно какво прави всяка стъпка: docs/project/data_prepare.md.
"""

import argparse
import re
import warnings
import zipfile
from pathlib import Path

import pandas as pd
import yaml
from bs4 import BeautifulSoup, MarkupResemblesLocatorWarning
from sklearn.model_selection import train_test_split
from langdetect import DetectorFactory, detect_langs

import analysis

warnings.filterwarnings("ignore", category=MarkupResemblesLocatorWarning)

# langdetect е вероятностен: без фиксиран seed два пускания могат да дадат различен език.
DetectorFactory.seed = 0

ROOT = Path(__file__).resolve().parents[2]
CONFIG_PATH = ROOT / "src" / "config" / "data_prepare.yaml"

# Колони с текст от сайта (ползват се за clean, cap, език, профил).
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

# Имейл, URL и кандидат за телефон (после `_phone_or_text` проверява броя на цифрите).
_EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
_URL = re.compile(r"(?:https?://|www\.)\S+", re.IGNORECASE)
_PHONE = re.compile(r"\+?[\d(][\d\s().-]{6,}\d")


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
    # един csv v1–v5 за --from (не v6 — той е 3 файла)
    spec = config["output"][version]
    if isinstance(spec, dict):
        raise ValueError(
            f"{version} е три файла на диска. `--from` зарежда предишната единична версия (напр. v5_blocks)."
        )
    path = ROOT / spec
    if not path.is_file():
        raise FileNotFoundError(
            f"Няма записана версия: {path}\n"
            "Пусни скрипта без `--from`, за да се създаде от суровия файл."
        )
    return pd.read_csv(path), path


def remove_js_css(text: str) -> str:
    # Махаме остатъчен код от скрап. { } с regex, после <тегове> с BS — редът е важен, виж data_prepare.md 2а
    if "\n" in text:
        text = _BASE64_BLOCK.sub(" ", text)
    if "{" in text:
        text = _CSS_AT_RULE_HEADER.sub(" ", text)
        # вложени { } — на всеки кръг махаме най-вътрешните
        previous = None
        while previous != text:
            previous = text
            text = _BRACE_BLOCK.sub(" ", text)
    if "<" in text:
        text = BeautifulSoup(text, "html.parser").get_text(" ")
    return text


def collapse_whitespace(text: str) -> str | None:
    ### Свива всяка поредица от интервали, табове и нови редове до един интервал и маха интервалите в краищата. Клетка без съдържание става липсваща (None).
    return _WHITESPACE.sub(" ", text).strip() or None


def _phone_or_text(match: re.Match) -> str:
    # ако в match-а има 9–15 цифри → махаме, иначе оставяме (година, цена)
    digits = sum(char.isdigit() for char in match.group())
    return " " if 9 <= digits <= 15 else match.group()


def remove_contacts(text: str) -> str | None:
    # имейл → url → телефон (този ред, иначе regex-ите си пречат)
    text = _EMAIL.sub(" ", text)
    text = _URL.sub(" ", text)
    text = _PHONE.sub(_phone_or_text, text)
    return collapse_whitespace(text)


SCANNER_SEPARATOR = "#sep#"


def clean_text(text: str) -> str | None:
    # `#sep#` е разделител от скенера: когато на страницата има няколко елемента от един тип (всички `<h1>`, няколко мета описания), той ги е слепил с `#sep#` между тях.
    text = collapse_whitespace(remove_js_css(text.replace(SCANNER_SEPARATOR, " ")))
    if text is None:
        return None
    return remove_contacts(text)


def cap_lengths(df: pd.DataFrame, config: dict) -> pd.DataFrame:
    ### Оставя първите N знака на всяка колона, като N е в `caps` в конфигурацията.
    for column, limit in config["caps"].items():
        df[column] = df[column].str.slice(0, limit)
    return df


def dedup_website(df: pd.DataFrame, config: dict) -> pd.DataFrame:
    ### Оставя един ред на `website` (първия по ред във файла).
    return df.drop_duplicates(subset="website", keep="first").reset_index(drop=True)


def english_probability(text: str, sample_chars: int) -> float:
    # detect_langs е функция на langdetect, която връща списък с вероятности за различни езици. Ако текстът е твърде кратък или не съдържа достатъчно информация, тя може да хвърли изключение.
    # В такъв случай връщаме 1.0, което означава, че няма доказателство за друг език.
    try:
        probabilities = detect_langs(text[:sample_chars])
    except Exception:
        return 1.0
    return next((p.prob for p in probabilities if p.lang == "en"), 0.0)


def keep_english(df: pd.DataFrame, config: dict) -> pd.DataFrame:
    lang = config["language"]
    combinedText = df[TEXT_COLUMNS].fillna("").agg(" ".join, axis=1) #събираме текста на едно
    word_count = combinedText.str.split().str.len() # разделяме на думи и броим колко са
    p_en = combinedText.apply(english_probability, args=(lang["sample_chars"],))

    short = word_count <= lang["min_words"]
    english_ok = p_en >= lang["min_english_prob"]
    return df[short | english_ok].reset_index(drop=True)


# Число е цяла дума от цифри: `2019`, `24/7` (и 24, и 7). `b2b`, `3d` и `co2` остават.
_NUMBER = re.compile(r"\b\d+\b")

def normalize_text(text: str) -> str | None:
    # lower, махаме отделни числови думи, празно → None
    return collapse_whitespace(_NUMBER.sub(" ", text.lower()))

SUMMARY_COLUMNS = ["meta_description", "h1", "h2", "h3", "nav_link_text", "meta_keywords"]
BLOCK_COLUMNS = ["company_name", "website", "homepage_text", "page_summary"]

def assemble_blocks(df: pd.DataFrame, config: dict) -> pd.DataFrame:
    # v5: normalize на текстовете, слепяме page_summary, website копираме както е
    texts = df[TEXT_COLUMNS].map(normalize_text, na_action="ignore")
    texts["page_summary"] = texts[SUMMARY_COLUMNS].fillna("").agg(" ".join, axis=1).map(collapse_whitespace)
    texts["website"] = df["website"]
    return pd.concat([df[["Category"]], texts[BLOCK_COLUMNS]], axis=1)


def assign_split(df: pd.DataFrame, config: dict) -> pd.DataFrame:
    # v6: train_test_split 2 пъти; в main() първо един csv със split, после три дяла
    split_config_map = config["split"]
    seed_config = int(split_config_map["random_state"])
    labels = df["Category"]

    test_percent = float(split_config_map["test"])
    validation_percent = float(split_config_map["validation"])
    train_percent = float(split_config_map["train"])

    rest_idx, test_idx = train_test_split(
        df.index,
        test_size=test_percent,
        stratify=labels,
        random_state=seed_config,
    )
    # от останалите 85% колко да е validation (при 70/15/15 → 15/85)
    val_share = validation_percent / (train_percent + validation_percent)
    train_idx, val_idx = train_test_split(
        rest_idx,
        test_size=val_share,
        stratify=labels.loc[rest_idx],
        random_state=seed_config,
    )

    # накратко добавяме нова колона в dataframe кой ред към кои данни принадлежи
    out = df.copy()
    out.loc[train_idx, "split"] = "train"
    out.loc[val_idx, "split"] = "validation"
    out.loc[test_idx, "split"] = "test"

    return out


def save_split_files(df: pd.DataFrame, paths: dict[str, str]) -> dict[str, Path]:
    # реже по колона split → train / validation / test CSV
    written = {}
    for name, relative_path in paths.items():
        part = df.loc[df["split"] == name]
        written[name] = save_processed(part, relative_path)
    return written


def archive_split(csv_paths: dict[str, Path], config: dict) -> None:
    # zip до всеки дял, пътищата в archives в yaml
    for name, rel in config["archives"].items():
        csv_path = csv_paths[name]
        zip_path = ROOT / rel
        zip_path.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as z:
            z.write(csv_path, arcname=csv_path.name)
        print(f"Архивиран: {zip_path.relative_to(ROOT)}")


def per_cell(func):
    # clean_text работи клетка по клетка — това го обвива за цял df (v1)

    def step(df: pd.DataFrame, config: dict) -> pd.DataFrame:
        df[TEXT_COLUMNS] = df[TEXT_COLUMNS].map(func, na_action="ignore")
        return df

    return step


# ред на стъпките = ред в yaml output (v2 включва всичко от v1)
STEPS = [
    ("v1_clean_text", per_cell(clean_text)),
    ("v2_cap_lengths", cap_lengths),
    ("v3_dedup_website", dedup_website),
    ("v4_language", keep_english),
    ("v5_blocks", assemble_blocks),
    ("v6_split", assign_split),
]


def save_processed(df: pd.DataFrame, relative_path: str) -> Path:
    path = ROOT / relative_path
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)
    print(f"Записано: {path.relative_to(ROOT)} ({len(df)} реда)")
    return path


def profile_step(df: pd.DataFrame, label: str, config: dict, file_path: Path) -> dict:
    # числа за етапа → analysis.py → md в data_reports
    columns = [c for c in TEXT_COLUMNS + ["page_summary"] if c in df.columns]
    p = analysis.get_profile(df, columns, label, file_path)
    report = analysis.write_report(p, ROOT / config["reports"]["dir"])
    print(f"Отчет: {report.relative_to(ROOT)}")
    return p


def main(start_from: str | None = None) -> None:
    config = load_config()
    names = [name for name, _ in STEPS]
    first = names.index(start_from) if start_from else 0

    if first == 0:
        # от raw
        df = load_raw(config)
        profiles = [profile_step(df, "00_raw", config, ROOT / config["input"]["path"])]
    else:
        # --from: зареждаме csv от предишната стъпка (v5 ако пускаме от v6)
        previous = names[first - 1]
        df, path = load_processed(config, previous)
        profiles = [profile_step(df, f"{first:02d}_{previous}", config, path)]

    report_dir = ROOT / config["reports"]["dir"]
    steps_to_run = STEPS[first:]

    for number, (name, func) in enumerate(steps_to_run, start=first + 1):
        df = func(df, config)
        if name == "v6_split":
            continue  # тук само маркираме split; файловете пишем след цикъла
        label = f"{number:02d}_{name}"
        path = save_processed(df, config["output"][name])
        profiles.append(profile_step(df, label, config, path))

    # ако стигнахме до v6 — един локален csv за профил/MB, после три дяла + zip
    if steps_to_run and steps_to_run[-1][0] == "v6_split":
        number = first + len(steps_to_run)
        label = f"{number:02d}_v6_split"
        combined_path = save_processed(df, config["output"]["v6_combined"])
        profiles.append(profile_step(df, label, config, combined_path))
        paths = save_split_files(df, config["output"]["v6_split"])
        archive_split(paths, config)

    summary = analysis.write_summary(profiles, report_dir)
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
