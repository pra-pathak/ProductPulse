import json
import socket

import numpy as np
import pytest
from productpulse_ml.encoder import CACHE, FILES, encode
from productpulse_ml.pipeline import ARTIFACT, analyze, digest

from ml.scripts.train import MANIFEST, split, train


def test_partition_and_artifact(tmp_path):
    parts = split()
    assert [len(rows) for rows in parts.values()] == [30, 10, 10]
    manifest = json.loads(MANIFEST.read_text(encoding="utf8"))
    assert digest(ARTIFACT) == manifest["artifact_sha256"]
    target = tmp_path / "new.npz"
    result = train(target)
    assert result["splits"] == manifest["splits"]
    with np.load(ARTIFACT) as frozen, np.load(target) as produced:
        for name in frozen.files:
            np.testing.assert_allclose(frozen[name], produced[name], atol=1e-5)


def test_discovery(monkeypatch):
    def forbidden(*args, **kwargs):
        pytest.fail("Network access")

    monkeypatch.setattr(socket, "create_connection", forbidden)
    texts = [
        "Order was late, but support was excellent 😊",
        "Moonlight?",
        "Checkout froze and my coupon disappeared.",
    ]
    rows = analyze(texts, "lexical")
    assert rows[0][0]["intents"] == ["problem", "praise"]
    assert rows[1][2] == -1 and rows[1][0]["topics"] == ["unknown"]
    assert set(rows[2][0]["topics"]) == {"checkout", "offers"}
    assert all(vec.shape == (384,) for _, vec, _ in rows)
    assert [group for _, _, group in rows] == [
        group for _, _, group in analyze(texts, "lexical")
    ]


@pytest.mark.skipif(
    not all((CACHE / f).exists() for f in FILES), reason="Optional MiniLM cache missing"
)
def test_minilm():
    vectors = encode(
        ["Delivery was late", "डिलीवरी में देरी हुई", "refund " * 500], "minilm"
    )
    assert vectors.shape == (3, 384)
    np.testing.assert_allclose(np.linalg.norm(vectors, axis=1), 1, atol=1e-5)
