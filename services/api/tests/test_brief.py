import pytest
from app.domain.brief import Brief
from pydantic import ValidationError


def test_rice_boundaries():
    fields = {
        "title": "Timing",
        "problem": "Delay",
        "journey": "Refund",
        "proposal": "Status",
        "open_questions": "When?",
        "decision": "deferred",
        "reach": 100,
        "impact": 0.25,
        "confidence": 100,
        "effort": 2,
        "period": "Q1",
    }
    assert Brief(**fields).score == 12.5
    for name in ("reach", "confidence"):
        assert Brief.model_validate(fields | {name: 0}).score == 0
    for key in ("reach", "impact", "effort", "period", "confidence"):
        assert (
            Brief.model_validate({k: v for k, v in fields.items() if k != key}).score
            is None
        )
    for bad in (
        {"effort": float("inf")},
        {"confidence": float("nan")},
        {"reach": 1e308, "impact": 3},
        {"period": "Q1", "title": "  "},
    ):
        with pytest.raises(ValidationError):
            Brief.model_validate(fields | bad)
