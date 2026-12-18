from datetime import date

from app.domain.metrics import compare, proportion, trends


def test_empty_intervals_and_missing_weeks():
    assert proportion(0, 0)["value"] is None
    assert proportion(30, 30)["interval"][1] == 1
    assert proportion(0, 100)["interval"][0] == 0
    assert proportion(4, 100)["sparse"]
    rows = [{"day": date(2026, 11, d), "topics": ["support"]} for d in (3, 17)]
    weeks = trends(rows, "refund", None, None)["weeks"]
    assert [w["value"] for w in weeks] == [0, None, 0]
    assert [w["partial"] for w in weeks] == [True, False, True]
    assert weeks[1]["missing"] and weeks[2]["delta_pp"] is None


def test_incompatible_period_or_territory():
    product = [{"id": 1}, {"id": 2}]
    rows = [
        {
            "scope": "quick_commerce",
            "product_id": i,
            "day": date(2026, 11, i),
            "locale": "IN",
            "basis": "fixture",
            "channel": "synthetic",
        }
        for i in (1, 2)
    ]
    assert not compare(rows, {}, product, None)["allowed"]
    rows[1].update(day=rows[0]["day"], locale="US")
    assert not compare(rows, {}, product, None)["allowed"]
