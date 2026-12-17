"""Score the frozen synthetic split. No fitting or network access."""

import argparse
import json
import platform
import subprocess
import time
from collections import Counter
from uuid import uuid4

import numpy as np
import sklearn
from productpulse_ml.pipeline import (
    ARTIFACT,
    INTENTS,
    SEED,
    SENTIMENT,
    TOPICS,
    digest,
    keyword,
    predict,
)
from sklearn.metrics import confusion_matrix, f1_score, precision_recall_fscore_support

from ml.scripts.train import DATA, MANIFEST, ROOT, split


def score(gold, guesses, classes):
    def matrix(items):
        return np.array([[c in labels for c in classes] for labels in items])

    y, p = matrix(gold), matrix(guesses)
    precision, recall, f1, support = precision_recall_fscore_support(
        y, p, average=None, zero_division=0
    )
    return {
        "macro_f1": round(float(f1.mean()), 4),
        "micro_f1": round(float(f1_score(y, p, average="micro", zero_division=0)), 4),
        "per_label": {
            c: {
                "precision": round(float(precision[i]), 4),
                "recall": round(float(recall[i]), 4),
                "f1": round(float(f1[i]), 4),
                "support": int(support[i]),
            }
            for i, c in enumerate(classes)
        },
    }


def evaluate(part):
    manifest = json.loads(MANIFEST.read_text(encoding="utf8"))
    if (
        digest(DATA) != manifest["checksum_sha256"]
        or digest(ARTIFACT) != manifest["artifact_sha256"]
    ):
        raise ValueError("Frozen inputs mismatch")
    parts = split()
    rows = parts[part]
    if manifest["splits"] != {k: [r["id"] for r in v] for k, v in parts.items()}:
        raise ValueError("Unexpected split")
    start = time.perf_counter()
    predictions = predict([r["text"] for r in rows])
    elapsed = time.perf_counter() - start
    majority = Counter(r["sentiment"] for r in parts["train"]).most_common(1)[0][0]

    def metrics(indices):
        result = {"n": len(indices)}
        for key, classes in [
            ("sentiment", SENTIMENT),
            ("intents", INTENTS),
            ("topics", TOPICS),
        ]:
            gold = [rows[i][key].split() for i in indices]
            guesses = [
                predictions[i][key] if key != "sentiment" else [predictions[i][key]]
                for i in indices
            ]
            result[key] = score(gold, guesses, classes)
            if key == "topics":
                result["keyword_only"] = score(
                    gold, [keyword(rows[i]["text"]) for i in indices], classes
                )
                result["topic_lr"] = score(
                    gold, [predictions[i]["candidate"] for i in indices], classes
                )
                result["assigned"] = sum("unknown" not in g for g in guesses)
            if key == "sentiment":
                result["majority"] = score(gold, [[majority]] * len(indices), classes)
                result["confusion_labels"] = classes
                result["confusion"] = confusion_matrix(
                    [g[0] for g in gold], [g[0] for g in guesses], labels=classes
                ).tolist()
        return result

    failures = [
        {"id": r["id"], "task": key, "expected": r[key], "predicted": p[key]}
        for r, p in zip(rows, predictions, strict=True)
        for key in ("sentiment", "intents", "topics")
        if set(r[key].split())
        != (set(p[key]) - {"unknown"} if key != "sentiment" else {p[key]})
    ]
    git = subprocess.run(
        ["git", "rev-parse", "HEAD"], capture_output=True, text=True, check=False
    )
    return {
        "pipeline_sha256": digest(ARTIFACT.with_name("pipeline.py")),
        "kind": "synthetic",
        "version": "annotations_v1",
        "run_id": str(uuid4()),
        "split": part,
        "git_head": git.stdout.strip(),
        "seed": SEED,
        "python": platform.python_version(),
        "sklearn": sklearn.__version__,
        "runtime_seconds": round(elapsed, 6),
        "dataset": digest(DATA),
        "artifact": digest(ARTIFACT),
        "uncertainty": "Authored smoke sample only. Fixed label sets, unsupported labels score zero. No population inference.",
        "overall": metrics(range(len(rows))),
        "languages": {
            lang: metrics([i for i, r in enumerate(rows) if r["language"] == lang])
            for lang in sorted({r["language"] for r in rows})
        },
        "failures": failures,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--split", choices=["dev", "test"], default="dev")
    args = parser.parse_args()
    result = evaluate(args.split)
    path = ROOT / "evals/results" / f"synthetic_{args.split}.json"
    path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf8", newline="\n")
    print(path)
    print(
        {k: v["macro_f1"] for k, v in result["overall"].items() if isinstance(v, dict)}
    )
