"""Explicit synthetic training only. Never load executable model pickles."""

import csv
import json
from difflib import SequenceMatcher
from pathlib import Path

import numpy as np
from productpulse_ml.encoder import lexical_counts
from productpulse_ml.pipeline import (
    ARTIFACT,
    INTENTS,
    SEED,
    SENTIMENT,
    TOPICS,
    counts,
    digest,
)
from sklearn.feature_extraction.text import TfidfTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.multiclass import OneVsRestClassifier
from sklearn.preprocessing import MultiLabelBinarizer
from threadpoolctl import threadpool_limits

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data/synthetic/annotations_v1.csv"
MANIFEST = ROOT / "data/manifests/annotations_v1.json"


def split():
    with DATA.open(encoding="utf8") as f:
        rows = list(csv.DictReader(f))
    if len({r["id"] for r in rows}) != len(rows):
        raise ValueError("Repeated source ID")
    parts = {k: [r for r in rows if r["split"] == k] for k in ("train", "dev", "test")}
    if sum(map(len, parts.values())) != len(rows) or not all(parts.values()):
        raise ValueError("Invalid partition")
    for i, r in enumerate(rows):
        for b in rows[:i]:
            if (
                r["split"] != b["split"]
                and SequenceMatcher(
                    None, r["text"].casefold(), b["text"].casefold()
                ).ratio()
                >= 0.8
            ):
                raise ValueError("Near duplicate across splits")
    return parts


def train(target=ARTIFACT):
    parts = split()
    train_rows = parts["train"]
    tfidf = TfidfTransformer()
    x = tfidf.fit_transform(counts([r["text"] for r in train_rows]))
    weights = {
        "idf": tfidf.idf_,
        "lexical_idf": TfidfTransformer()
        .fit(lexical_counts([r["text"] for r in train_rows]))
        .idf_,
    }
    for task, field, classes in [
        ("intent", "intents", INTENTS),
        ("topic", "topics", TOPICS),
        ("sentiment", "sentiment", SENTIMENT),
    ]:
        y = MultiLabelBinarizer(classes=classes).fit_transform(
            [r[field].split() for r in train_rows]
        )
        if np.any(y.sum(0) == 0):
            raise ValueError("Missing training class")
        with threadpool_limits(limits=1):
            clf = OneVsRestClassifier(
                LogisticRegression(
                    alpha=0.125,
                    class_weight="balanced",
                    random_state=SEED,
                    max_iter=500,
                )
            ).fit(x, y)
        weights[task] = np.column_stack([e.coef_[0] for e in clf.estimators_])
        weights[task + "_bias"] = np.array([e.intercept_[0] for e in clf.estimators_])
    np.savez_compressed(target, **weights)
    return {
        "kind": "synthetic",
        "provider": "ProductPulse authored fictional examples",
        "version": "annotations_v1",
        "license_or_permission": "internal fictional fixture",
        "external_processing": False,
        "allowed_uses": {
            "analyze": True,
            "train": True,
            "external_processing": False,
            "display": True,
            "export": True,
        },
        "contains_personal_data": False,
        "retention_days": 90,
        "checksum_sha256": digest(DATA),
        "seed": SEED,
        "artifact_sha256": digest(target),
        "splits": {key: [r["id"] for r in items] for key, items in parts.items()},
    }


if __name__ == "__main__":
    MANIFEST.write_text(
        json.dumps(train(), indent=2) + "\n", encoding="utf8", newline="\n"
    )
