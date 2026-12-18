"""Run locally from the repository root. No network fallback."""

import csv
import hashlib
import json
import math
import sys
from pathlib import Path

from productpulse_ml.encoder import REVISION, encode

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "services/api"))
from app.domain.retrieval import VERSION, rank


def run():
    source = Path("data/synthetic/annotations_v1.csv")
    queries = Path("evals/datasets/retrieval_v1.tsv")
    docs = {
        r["id"]: r["text"]
        for r in csv.DictReader(source.read_text(encoding="utf8").splitlines())
    }
    pairs = [
        line.split("\t") for line in queries.read_text(encoding="utf8").splitlines()
    ]
    matrix = encode(list(docs.values()), "minilm")
    prompts = encode([q for _, q in pairs], "minilm")
    results = {"bm25": [], "hybrid": []}
    for (gold, q), vec in zip(pairs, prompts, strict=True):
        assert gold in docs
        ranks = rank(q, docs, dict(zip(docs, matrix @ vec, strict=True)))
        for key, order in zip(results, ranks, strict=True):
            results[key].append(order.index(gold) + 1 if gold in order else 99)
    report = {
        "dataset": source.stem,
        "query_set": queries.stem,
        "encoder": REVISION,
        "config": VERSION,
        "run_id": hashlib.sha256(
            source.read_bytes() + queries.read_bytes() + (VERSION + REVISION).encode()
        ).hexdigest(),
        "n": len(pairs),
        "uncertainty": "Authored known-item queries reuse targets and training documents. No independent human relevance judgments or population inference.",
    }
    for k, r in results.items():
        report[k] = {
            "recall_at_5": sum(i <= 5 for i in r) / len(r),
            "recall_at_10": sum(i <= 10 for i in r) / len(r),
            "mrr_at_10": sum(1 / i for i in r if i <= 10) / len(r),
            "ndcg_at_10": sum(1 / math.log2(i + 1) for i in r if i <= 10) / len(r),
            "missed_query_numbers": [j for j, i in enumerate(r, 1) if i > 10],
        }
    output = json.dumps(report, indent=2) + "\n"
    Path("evals/results/retrieval_v1.json").write_text(output, encoding="utf8")
    print(output)


if __name__ == "__main__":
    run()
