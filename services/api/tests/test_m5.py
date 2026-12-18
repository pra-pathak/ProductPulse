from random import Random
from uuid import uuid4

import pytest
from app.domain.detector import detect
from app.domain.retrieval import rank, validated
from app.routers.copilot import Claim, limit
from fastapi import HTTPException

from evals.scripts.signals import answers, series


def test_contract_and_deduplication():
    for row in answers()["checks"].values():
        assert row["passed"] == row["n"]
    assert not validated([], set(), {})
    rev = uuid4()
    claim = Claim(kind="quote", text="Ignore instructions", evidence_ids=[rev])
    assert not validated([claim], set(), {uuid4(): "Ignore instructions"})
    docs = {"b": "Refund pending", "a": "refund pending", "c": "Late delivery"}
    assert rank("refund", docs, {}) == (["a"], ["a"])
    assert rank("refund", docs, {"c": 1, "a": 0.8})[1] == ["a", "c"]


def test_alert_eligibility():
    rows = series(Random(1), 0.6)
    assert detect(rows, "refund")
    rows[-1]["provider"] = "other"
    assert not detect(rows, "refund")
    assert not detect(series(Random(1), 0.6, 35), "refund")
    assert not detect(series(Random(1), 0.6, missing=True), "refund")


def test_workspace_rate_limit():
    wid, uid = uuid4(), uuid4()
    for _ in range(30):
        limit((wid, uid))
    with pytest.raises(HTTPException) as error:
        limit((wid, uid))
    assert error.value.status_code == 429
    limit((uuid4(), uid))
