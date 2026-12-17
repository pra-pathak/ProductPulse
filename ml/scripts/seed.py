"""Rebuild the fictional M0 corpus without network, clock or database access."""

import csv
import hashlib
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / "data"
HEADER = [
    "external_id",
    "product",
    "channel",
    "published_at",
    "text",
    "rating",
    "language",
    "locale",
    "service_scope",
    "app_version",
    "source_url",
]
# Text, language, sentiment, intents, topics
CASES = [
    (
        "Refund abhi tak nahi aaya. Status kab milega?",
        "hinglish",
        "negative",
        "problem question",
        "refund",
    ),
    (
        "Order was late, but support was excellent 😊",
        "en",
        "mixed",
        "problem praise",
        "delivery support",
    ),
    ("कृपया स्टॉक की सूचना दें।", "hi", "neutral", "feature_request", "stock"),
    ("Love the fresh fruit!", "en", "positive", "praise", "freshness"),
    ("Moonlight?", "en", "unknown", "other", ""),
    (
        "Checkout froze and my coupon disappeared.",
        "en",
        "negative",
        "problem",
        "checkout offers",
    ),
    ("Where can I change my address?", "en", "neutral", "question", "address"),
]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def generate(root=ROOT, seed=1729):
    rng = random.Random(seed)
    for folder in ("synthetic", "manifests"):
        (root / folder).mkdir(parents=True, exist_ok=True)
    path = root / "synthetic/quick_commerce_v1.csv"
    labels = path.with_suffix(".labels.csv")
    with (
        path.open("w", encoding="utf8", newline="") as f,
        labels.open("w", encoding="utf8", newline="") as g,
    ):
        rows, truth = (
            csv.writer(f, lineterminator="\n"),
            csv.writer(g, lineterminator="\n"),
        )
        rows.writerow(HEADER)
        truth.writerow(
            [
                "external_id",
                "template_group",
                "sentiment",
                "intents",
                "topics",
                "outlier",
            ]
        )
        n = 0
        for day in range(1, 29):
            for product in ("Demo Grocery A", "Demo Grocery B"):
                refunds = 8 if day >= 22 and product.endswith("A") else 2
                cases = [0] * refunds + list(range(1, len(CASES)))
                cases += rng.choices(range(1, len(CASES)), k=20 - len(cases))
                rng.shuffle(cases)
                for hour, case in enumerate(cases):
                    n += 1
                    text, lang, sentiment, intents, topics = CASES[case]
                    uid = f"syn-{n:04}"
                    date = f"2026-11-{day:02}T{hour:02}:00:00Z"
                    row = [
                        uid,
                        product,
                        "synthetic",
                        date,
                        text,
                        rng.randint(1, 5) if n % 11 else "",
                        lang,
                        "IN",
                        "quick_commerce",
                        "1.0" if n % 13 else "",
                        "",
                    ]
                    if case == 4:
                        row[7:9] = ["", "unknown"]
                        if day % 2 == 0:
                            row[3] = ""
                    rows.writerow(row)
                    if n % 100 == 0:
                        rows.writerow(row)
                    truth.writerow([uid, case, sentiment, intents, topics, case == 4])
    manifest = {
        "name": "synthetic_quick_commerce_v1",
        "kind": "synthetic",
        "provider": "ProductPulse fixture generator",
        "license_or_permission": "internal fictional fixture",
        "source_url": None,
        "collection_method": "seeded_generator",
        "collected_at": "2026-12-01T00:00:00Z",
        "clock": "scenario",
        "coverage_start": "2026-11-01T00:00:00Z",
        "coverage_end": "2026-11-28T19:00:00Z",
        "territory_basis": "scenario_metadata",
        "allowed_uses": {
            "analyze": True,
            "train": True,
            "external_processing": False,
            "display": True,
            "export": True,
        },
        "retention_days": 90,
        "contains_personal_data": False,
        "checksum_sha256": digest(path),
        "labels_sha256": digest(labels),
        "generator_version": "v1",
        "seed": seed,
        "unique_ids": n,
        "rows": n + n // 100,
    }
    (root / "manifests/quick_commerce_v1.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf8", newline="\n"
    )


if __name__ == "__main__":
    generate()
