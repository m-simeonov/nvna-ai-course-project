"""TF-IDF блокове за обучение: fit само върху train split."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
from scipy.sparse import hstack, spmatrix
from sklearn.feature_extraction.text import TfidfVectorizer

ROOT = Path(__file__).resolve().parent.parent
CONFIG_DIR = Path(__file__).resolve().parent / "config"
DATA_CONFIG = CONFIG_DIR / "data_prepare.yaml"


@dataclass
class FeatureMatrices:
    X_train: spmatrix
    y_train: pd.Series
    X_eval: spmatrix
    y_eval: pd.Series
    vectorizers: dict[str, TfidfVectorizer]
    weights: dict[str, float]
    eval_df: pd.DataFrame
    features_config: dict


def load_features_config(relative_path: str) -> dict:
    path = CONFIG_DIR / relative_path
    return yaml.safe_load(path.read_text())


def split_paths() -> dict[str, str]:
    config = yaml.safe_load(DATA_CONFIG.read_text())
    return config["output"]["v6_split"]


def _vectorizer(block_cfg: dict, file_cfg: dict) -> TfidfVectorizer:
    kwargs: dict = {
        "analyzer": block_cfg.get("analyzer", "word"),
        "ngram_range": tuple(block_cfg.get("ngram_range", [1, 1])),
        "min_df": block_cfg.get("min_df", 3),
        "max_features": file_cfg["max_features"],
        "sublinear_tf": bool(file_cfg.get("sublinear_tf", True)),
        "dtype": np.float32,
    }
    if block_cfg.get("analyzer") != "char_wb":
        sw = file_cfg.get("stop_words")
        if sw is not None:
            kwargs["stop_words"] = sw
    return TfidfVectorizer(**kwargs)


def build_features(features_config: dict, eval_split: str) -> FeatureMatrices:
    """Учи TF-IDF по блок върху train; връща матрици за train и избрания eval split."""
    paths = split_paths()
    train_df = pd.read_csv(ROOT / paths["train"])
    eval_df = pd.read_csv(ROOT / paths[eval_split])
    if eval_split not in paths:
        raise ValueError(f"Непознат split: {eval_split}")

    train_parts: list[spmatrix] = []
    eval_parts: list[spmatrix] = []
    vectorizers: dict[str, TfidfVectorizer] = {}
    weights: dict[str, float] = {}

    for name, block in features_config["blocks"].items():
        col = block["column"]
        vec = _vectorizer(block, features_config)
        train_text = train_df[col].fillna("")
        eval_text = eval_df[col].fillna("")
        Xt = vec.fit_transform(train_text)
        Xe = vec.transform(eval_text)
        w = float(block.get("weight", 1.0))
        if w != 1.0:
            Xt = Xt.multiply(w)
            Xe = Xe.multiply(w)
        train_parts.append(Xt)
        eval_parts.append(Xe)
        vectorizers[name] = vec
        weights[name] = w

    X_train = hstack(train_parts).tocsr()
    X_eval = hstack(eval_parts).tocsr()
    return FeatureMatrices(
        X_train=X_train,
        y_train=train_df["Category"],
        X_eval=X_eval,
        y_eval=eval_df["Category"],
        vectorizers=vectorizers,
        weights=weights,
        eval_df=eval_df,
        features_config=features_config,
    )