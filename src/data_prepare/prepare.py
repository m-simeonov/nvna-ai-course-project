import argparse
import re
import warnings
from pathlib import Path

import pandas as pd
import yaml
from bs4 import BeautifulSoup, MarkupResemblesLocatorWarning
from sklearn.model_selection import train_test_split
from langdetect import DetectorFactory, detect_langs

import analysis

# BeautifulSoup предупреждава, когато текстът прилича на име на файл или URL.
# Подаваме му обикновен текст и това е очаквано.
warnings.filterwarnings("ignore", category=MarkupResemblesLocatorWarning)

# langdetect е вероятностен: без фиксиран seed два пускания могат да дадат различен език.
DetectorFactory.seed = 0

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
    """Зарежда вече записана версия (за продължаване с `--from`)."""
    spec = config["output"][version]
    if isinstance(spec, dict):
        path = ROOT / spec["train"]
        parts = []
        for split_name, rel in spec.items():
            part = pd.read_csv(ROOT / rel)
            part["split"] = split_name
            parts.append(part)
        return pd.concat(parts, ignore_index=True), path
    path = ROOT / spec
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


def _phone_or_text(match: re.Match) -> str:
    """Телефон е поредица с 9–15 цифри. По-кратките (години, цени) остават."""
    digits = sum(char.isdigit() for char in match.group())
    return " " if 9 <= digits <= 15 else match.group()


def remove_contacts(text: str) -> str | None:
    """Маха имейли, URL и телефони. Те идентифицират фирмата, а не нейната дейност.

    Редът е важен: първо имейлът (съдържа домейн, иначе URL го чупи), после URL,
    накрая телефоните, защото тяхното правило е най-общото.
    """
    text = _EMAIL.sub(" ", text)
    text = _URL.sub(" ", text)
    text = _PHONE.sub(_phone_or_text, text)
    return collapse_whitespace(text)


SCANNER_SEPARATOR = "#sep#"


def clean_text(text: str) -> str | None:
    """Чисти една клетка от всичко, което не е текст за бизнеса: код, излишни
    интервали, имейли, URL и телефони. Клетка без съдържание става None.

    `#sep#` е разделител от скенера: когато на страницата има няколко елемента от един
    тип (всички `<h1>`, няколко мета описания), той ги е слепил с `#sep#` между тях.
    Не е текст на сайта. Ако остане, токенизаторът го превръща в дума `sep` в над 80%
    от клетките на заглавията и менюто, и броят ѝ показва само колко елемента е имало
    на страницата. Затова го заместваме с интервал, преди да пипаме друго.

    Редът е важен. Интервалите се свиват преди контактите, защото телефонното
    правило приема интервали и нови редове в номера и иначе би слепило числа от
    съседни редове. Всичко това е преди съкращаването по дължина: границата не
    трябва да реже имейл или телефон наполовина.
    """
    text = collapse_whitespace(remove_js_css(text.replace(SCANNER_SEPARATOR, " ")))
    if text is None:
        return None
    return remove_contacts(text)


def cap_lengths(df: pd.DataFrame, config: dict) -> pd.DataFrame:
    """Оставя първите N знака на всяка колона, като N е в `caps` в конфигурацията.

    Редът и етикетът се пазят: само една колона е аномална, не целият ред.
    Границите са фиксирани числа (не се смятат при всяко пускане), за да се
    прилагат същите при реална употреба. Как са получени: виж data_prepare.md.
    """
    for column, limit in config["caps"].items():
        df[column] = df[column].str.slice(0, limit)
    return df


def dedup_website(df: pd.DataFrame, config: dict) -> pd.DataFrame:
    """Оставя един ред на `website` (първия по ред във файла).

    Цел: един и същ сайт да не попадне и в train, и в test. Когато във файла няма
    повтарящи се `website`, нито едно разделяне не може да го наруши.

    Цена: повтарящите се `website` са общи домейни (`uk.com`, `us.com`,
    `blogspot.com`...), под които живеят различни компании, така че се губят и
    истински фирми (виж data_prepare.md). Реалният брой е в отчета.
    """
    return df.drop_duplicates(subset="website", keep="first").reset_index(drop=True)


def english_probability(text: str, sample_chars: int) -> float:
    """Вероятност текстът да е английски (0..1) според langdetect, по първите знаци.

    Когато езикът не може да се познае (например само цифри), връща 1: без доказателство
    за друг език реда не махаме.
    """
    try:
        probabilities = detect_langs(text[:sample_chars])
    except Exception:
        return 1.0
    return next((p.prob for p in probabilities if p.lang == "en"), 0.0)


# Порядъкът има значение: детекторът гледа първите знаци, а кратките описателни полета
# са по-показателни за езика от дългия `homepage_text`, който е последен.
LANGUAGE_COLUMNS = ["company_name", "meta_description", "h1", "h2", "h3", "nav_link_text", "meta_keywords", "homepage_text"]


def keep_english(df: pd.DataFrame, config: dict) -> pd.DataFrame:
    """Маха редовете, които не са на английски.

    Езикът се определя върху всички текстови полета на реда, слепени заедно (така
    редът е оценен и когато `homepage_text` липсва). Редът се маха, когато
    вероятността за английски е под `min_english_prob` и текстът има поне
    `min_words` думи. По-кратък текст не е достатъчно доказателство (`Site Moved`
    дава „датски“), затова такива редове остават.

    Праговете са в `language` в конфигурацията; как са избрани: data_prepare.md.
    """
    settings = config["language"]
    text = df[LANGUAGE_COLUMNS].fillna("").agg(" ".join, axis=1)
    words = text.str.split().str.len()
    p_english = text.map(lambda t: english_probability(t, settings["sample_chars"]))
    foreign = (words > settings["min_words"]) & (p_english < settings["min_english_prob"])
    return df[~foreign].reset_index(drop=True)


# Число е цяла дума от цифри: `2019`, `24/7` (и 24, и 7). `b2b`, `3d` и `co2` остават.
_NUMBER = re.compile(r"\b\d+\b")
# Редът във `page_summary` има значение: описанието е най-информативно и е първо.
SUMMARY_COLUMNS = ["meta_description", "h1", "h2", "h3", "nav_link_text", "meta_keywords"]
BLOCK_COLUMNS = ["company_name", "website", "homepage_text", "page_summary"]


def normalize_text(text: str) -> str | None:
    """Малки букви, без числа, свити интервали. Празното става None."""
    return collapse_whitespace(_NUMBER.sub(" ", text.lower()))


def assemble_blocks(df: pd.DataFrame, config: dict) -> pd.DataFrame:
    """Нормализира текстовите полета и ги групира в блокове за модела.

    Блокове: `company_name`, `website`, `homepage_text` и `page_summary` (= описание,
    заглавия, меню и ключови думи, слепени: всичко, което сайтът казва за себе си
    накратко). Полетата не са еднакво важни и всеки блок има свой TF-IDF по-късно; в
    един общ текст `company_name` би се загубил сред хиляди думи. `meta_description`
    не е отделен блок: липсва в 9% от редовете, а отделен малък блок е равен по
    тегло на големия и добавя шум (виж data_prepare.md). Липсващите блокове остават
    празни (None), не се попълват. `website` не се пипа: домейнът е вече в малки
    букви, а цифрите в него са част от името.
    """
    texts = df[TEXT_COLUMNS].map(normalize_text, na_action="ignore")
    texts["page_summary"] = texts[SUMMARY_COLUMNS].fillna("").agg(" ".join, axis=1).map(collapse_whitespace)
    texts["website"] = df["website"]
    return pd.concat([df[["Category"]], texts[BLOCK_COLUMNS]], axis=1)


def assign_split(df: pd.DataFrame, config: dict) -> pd.DataFrame:
    """Добавя колона `split` (train / validation / test) и проверява разделянето.

    Пропорциите са в `split` в конфигурацията. Стратифицирано по `Category`.
    След стъпката се записват три файла (един на дял); колоната остава в таблицата
    за отчета. Test не се чете при обучение, освен при явен `--split test`.
    """
    sp = config["split"]
    fractions = {name: float(sp[name]) for name in ("train", "validation", "test")}
    assert abs(sum(fractions.values()) - 1.0) < 1e-9, "долните от split трябва да са 1.0"

    seed = int(sp["random_state"])
    labels = df["Category"]
    train_idx = val_idx = test_idx = None

    if fractions["test"] > 0:
        rest, test_idx = train_test_split(
            df.index,
            test_size=fractions["test"],
            stratify=labels,
            random_state=seed,
        )
    else:
        rest = df.index
        test_idx = df.index[:0]

    remain = fractions["train"] + fractions["validation"]
    if fractions["validation"] > 0:
        val_size = fractions["validation"] / remain if remain > 0 else 0
        train_idx, val_idx = train_test_split(
            rest,
            test_size=val_size,
            stratify=labels.loc[rest],
            random_state=seed,
        )
    else:
        train_idx = rest
        val_idx = df.index[:0]

    out = df.copy()
    out["split"] = ""
    out.loc[train_idx, "split"] = "train"
    out.loc[val_idx, "split"] = "validation"
    out.loc[test_idx, "split"] = "test"
    assert (out["split"] != "").all()

    train_sites = set(out.loc[out["split"] == "train", "website"])
    test_sites = set(out.loc[out["split"] == "test", "website"])
    overlap = train_sites & test_sites
    assert not overlap, f"общи website между train и test: {len(overlap)}"

    print(
        "Разделяне:",
        out["split"].value_counts().to_dict(),
        f"| общи website train∩test: {len(overlap)}",
    )
    return out


def save_split_files(df: pd.DataFrame, paths: dict[str, str]) -> dict[str, Path]:
    """Записва по един CSV на дял от колоната `split`."""
    written = {}
    for name, relative_path in paths.items():
        part = df.loc[df["split"] == name]
        written[name] = save_processed(part, relative_path)
    return written


def per_cell(func):
    """Прави функция за една клетка (текст -> текст) стъпка за цялата таблица."""

    def step(df: pd.DataFrame, config: dict) -> pd.DataFrame:
        df[TEXT_COLUMNS] = df[TEXT_COLUMNS].map(func, na_action="ignore")
        return df

    return step


# Стъпките по ред: (име на версията, функция df, config -> df). Всяка версия се
# получава от предишната. Името е ключ в `output` в data_prepare.yaml.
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
    """Анализ на данните на този етап: записва отчет в docs/ и го връща."""
    # После `v5_blocks` колоните са други: профилираме само онези, които има.
    columns = [c for c in TEXT_COLUMNS + ["page_summary"] if c in df.columns]
    p = analysis.profile(df, columns, label, file_path)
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
        output_spec = config["output"][name]
        if isinstance(output_spec, dict):
            paths = save_split_files(df, output_spec)
            profile_path = paths["train"]
            profile = profile_step(df, f"{number:02d}_{name}", config, profile_path)
            profile["file_bytes"] = sum(p.stat().st_size for p in paths.values())
            profiles.append(profile)
        else:
            path = save_processed(df, output_spec)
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
