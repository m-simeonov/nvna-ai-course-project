"""Markdown отчет за един пуск на модел."""

from __future__ import annotations

import time
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
)

ROOT = Path(__file__).resolve().parent.parent
REPORTS_DIR = ROOT / "reports"


def _complete_row_mask(df: pd.DataFrame, block_columns: list[str]) -> pd.Series:
    """Ред е „пълен“, когато всеки блок има непразен текст."""
    parts = [df[col].fillna("").astype(str).str.len() > 0 for col in block_columns]
    mask = parts[0]
    for p in parts[1:]:
        mask = mask & p
    return mask


def _metrics(y_true, y_pred) -> dict:
    labels = sorted(pd.unique(y_true))
    return {
        "macro_f1": f1_score(y_true, y_pred, average="macro"),
        "accuracy": accuracy_score(y_true, y_pred),
        "per_class_f1": dict(
            zip(
                labels,
                f1_score(y_true, y_pred, average=None, labels=labels),
                strict=True,
            )
        ),
        "labels": labels,
        "confusion": confusion_matrix(y_true, y_pred, labels=labels),
    }


def analyze(
    name: str,
    y_true: pd.Series,
    y_pred: np.ndarray,
    split: str,
    eval_df: pd.DataFrame,
    block_columns: list[str],
    model_config: dict,
    features_config: dict,
    predict_seconds: float,
    model_bytes: int,
) -> Path:
    """Записва `reports/<име>_<split>.md` и връща пътя."""
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    path = REPORTS_DIR / f"{name}_{split}.md"

    m_all = _metrics(y_true, y_pred)
    complete = _complete_row_mask(eval_df, block_columns)
    y_true_s = pd.Series(y_true).reset_index(drop=True)
    y_pred_a = np.asarray(y_pred)
    if complete.any():
        m_full = _metrics(y_true_s[complete.to_numpy()], y_pred_a[complete.to_numpy()])
    else:
        m_full = None
    incomplete = ~complete
    if incomplete.any():
        m_inc = _metrics(y_true_s[incomplete.to_numpy()], y_pred_a[incomplete.to_numpy()])
    else:
        m_inc = None

    lines = [
        f"# {name} — {split}",
        "",
        "## Обобщение",
        f"- macro-F1: **{m_all['macro_f1']:.4f}**",
        f"- accuracy: **{m_all['accuracy']:.4f}**",
        f"- време за предсказване: **{predict_seconds:.3f} s** ({len(y_true)} реда)",
        f"- размер на артефакта: **{model_bytes / 1e6:.2f} MB**",
        "",
        "## F1 по клас",
        "",
        "| клас | F1 |",
        "|---|---|",
    ]
    for label, f1 in sorted(m_all["per_class_f1"].items()):
        lines.append(f"| {label} | {f1:.4f} |")

    lines.extend(["", "## Матрица на грешките", ""])
    labels = m_all["labels"]
    header = "| | " + " | ".join(labels) + " |"
    sep = "|---|" + "---|" * len(labels)
    lines.append(header)
    lines.append(sep)
    for i, row_label in enumerate(labels):
        row = m_all["confusion"][i]
        lines.append("| " + row_label + " | " + " | ".join(str(int(x)) for x in row) + " |")

    def subsection(title: str, m: dict | None, mask: pd.Series) -> list[str]:
        out = [f"## {title}", f"- редове: {int(mask.sum())}"]
        if m is None or mask.sum() == 0:
            out.append("- няма данни")
            return out
        out.append(f"- macro-F1: **{m['macro_f1']:.4f}**")
        out.append(f"- accuracy: **{m['accuracy']:.4f}**")
        return out

    lines.extend(["", *subsection("Пълни редове (всички блокове непразни)", m_full, complete)])
    lines.append("")
    lines.extend(subsection("Непълни редове", m_inc, incomplete))

    lines.extend(
        [
            "",
            "## Конфигурация на модела",
            "",
            "```yaml",
            _yaml_dump(model_config),
            "```",
            "",
            "## Набор признаци",
            "",
            "```yaml",
            _yaml_dump(features_config),
            "```",
            "",
            "## classification_report",
            "",
            "```",
            classification_report(y_true, y_pred),
            "```",
        ]
    )

    path.write_text("\n".join(lines), encoding="utf-8")
    return path


def _yaml_dump(data: dict) -> str:
    import yaml

    return yaml.safe_dump(data, allow_unicode=True, sort_keys=False)