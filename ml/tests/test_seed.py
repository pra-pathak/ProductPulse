import csv
import json
from collections import Counter

from ml.scripts.seed import ROOT, digest, generate


def test_seed(tmp_path):
    generate(tmp_path)
    for p in tmp_path.rglob("*.*"):
        assert p.read_bytes() == (ROOT / p.relative_to(tmp_path)).read_bytes()
    path = tmp_path / "synthetic/quick_commerce_v1.csv"
    labels = path.with_suffix(".labels.csv")
    manifest = json.loads((tmp_path / "manifests/quick_commerce_v1.json").read_text())
    assert (
        manifest["kind"] == "synthetic"
        and not manifest["allowed_uses"]["external_processing"]
    )
    assert manifest["checksum_sha256"] == digest(path)
    assert manifest["labels_sha256"] == digest(labels)
    with path.open(encoding="utf8") as f, labels.open(encoding="utf8") as g:
        rows = list(csv.DictReader(f))
        truth = {r["external_id"]: r for r in csv.DictReader(g)}
    unique = {r["external_id"]: r for r in rows}
    assert len(rows) == manifest["rows"] == 1131
    assert len(unique) == manifest["unique_ids"] == 1120
    assert unique.keys() == truth.keys()
    assert all(
        r == unique[r["external_id"]]
        and r["channel"] == "synthetic"
        and r["rating"] in ("", "1", "2", "3", "4", "5")
        for r in rows
    )
    assert any(not r["published_at"] for r in rows)
    assert {r["language"] for r in rows} == {"en", "hi", "hinglish"}
    assert any(
        r["sentiment"] == "mixed" and " " in r["intents"] for r in truth.values()
    )
    assert any(r["outlier"] == "True" for r in truth.values())
    counts = Counter(
        (r["product"][-1], int(r["published_at"][8:10]) >= 22)
        for uid, r in unique.items()
        if truth[uid]["topics"] == "refund"
    )
    assert counts == {
        ("A", False): 42,
        ("A", True): 56,
        ("B", False): 42,
        ("B", True): 14,
    }
