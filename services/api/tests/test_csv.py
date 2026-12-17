import pytest
from app.domain.csv_input import parse, redact


def test_context_and_validation():
    raw = "product,text,published_at,rating\nA,बहुत अच्छा 😊,,\nA,बहुत अच्छा 😊,,\nA,ok,2026-02-30,2\nA,ok,,0\nA,,2026-02-28,3\n".encode()
    rows, errors, _ = parse(raw, {}, {"A": "a"})
    assert rows[0]["body"]["text"] == "बहुत अच्छा 😊"
    assert rows[0]["fingerprint"] != rows[1]["fingerprint"]
    assert [err["reason"] for err in errors] == [
        "invalid_date",
        "invalid_rating",
        "invalid_text",
    ]
    assert "12345" not in redact("Order ID 12345 and payment ref X12345")
    assert "@user" not in redact("ask @user")
    assert "Rose" not in redact("123 Rose Street")
    with pytest.raises(OverflowError):
        parse(b"product,text\n" + b"unknown,ok\n" * 50001, {}, {"A": "a"})
