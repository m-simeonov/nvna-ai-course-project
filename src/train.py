"""Обучение на един класификатор от конфигурационен файл."""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

_SRC = Path(__file__).resolve().parent
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))

import joblib
import yaml
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB
from sklearn.svm import LinearSVC

from features import build_features, load_features_config
from report import analyze

ROOT = Path(__file__).resolve().parent.parent
CONFIG_DIR = Path(__file__).resolve().parent / "config"
MODELS_DIR = ROOT / "models"

MODELS = {
    "LinearSVC": LinearSVC,
    "LogisticRegression": LogisticRegression,
    "MultinomialNB": MultinomialNB,
}


def load_model_config(relative: str) -> dict:
    path = Path(relative)
    if not path.is_absolute():
        path = CONFIG_DIR / relative
    return yaml.safe_load(path.read_text())


def main() -> None:
    parser = argparse.ArgumentParser(description="Обучи класификатор от YAML конфиг.")
    parser.add_argument(
        "--config",
        default="models/linear_svm.yaml",
        help="Път към конфигурацията на модела (спрямо src/config/).",
    )
    parser.add_argument(
        "--split",
        default="validation",
        choices=["validation", "test"],
        help="На кой split да се оцени (test само за финален пуск).",
    )
    args = parser.parse_args()

    model_cfg = load_model_config(args.config)
    name = model_cfg["name"]
    features_cfg = load_features_config(model_cfg["features"])
    block_columns = [b["column"] for b in features_cfg["blocks"].values()]

    bundle = build_features(features_cfg, args.split)

    model_cls = MODELS[model_cfg["model"]]
    params = dict(model_cfg.get("params") or {})
    if params.get("class_weight") is None and "class_weight" in params:
        params.pop("class_weight")

    model = model_cls(**params)
    model.fit(bundle.X_train, bundle.y_train)

    t0 = time.perf_counter()
    y_pred = model.predict(bundle.X_eval)
    predict_seconds = time.perf_counter() - t0

    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    artifact_path = MODELS_DIR / f"{name}.joblib"
    artifact = {
        "model": model,
        "vectorizers": bundle.vectorizers,
        "weights": bundle.weights,
        "model_config": model_cfg,
        "features_config": features_cfg,
        "eval_split": args.split,
    }
    joblib.dump(artifact, artifact_path)
    model_bytes = artifact_path.stat().st_size

    report_path = analyze(
        name=name,
        y_true=bundle.y_eval,
        y_pred=y_pred,
        split=args.split,
        eval_df=bundle.eval_df,
        block_columns=block_columns,
        model_config=model_cfg,
        features_config=features_cfg,
        predict_seconds=predict_seconds,
        model_bytes=model_bytes,
    )
    print(f"Артефакт: {artifact_path.relative_to(ROOT)} ({model_bytes / 1e6:.1f} MB)")
    print(f"Отчет: {report_path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()