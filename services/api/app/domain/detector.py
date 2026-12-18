from datetime import timedelta
from math import sqrt
from statistics import median

from app.domain.metrics import trends

VERSION = "median-mad-4-v1"


def detect(rows, topic):
    weeks = trends(rows, topic)["weeks"]
    complete = [w for w in weeks if not w["partial"]]
    if len(complete) < 5:
        return None
    window = complete[-5:]
    current = window[-1]
    previous = window[:-1]
    total = sum(w["denominator"] for w in previous)
    if (
        any(w["missing"] for w in window)
        or current["denominator"] < 50
        or current["numerator"] < 5
        or total < 100
    ):
        return None
    # Require the same product and collector combinations on every day.
    coverage = {}
    for r in rows:
        if r["day"]:
            coverage.setdefault(r["day"], set()).add(
                (r["product_id"], r["provider"], r["channel"], r["locale"], r["scope"])
            )
    days = [coverage.get(window[0]["start"] + timedelta(days=i)) for i in range(35)]
    if not days[0] or any(d != days[0] for d in days):
        return None
    rates = [w["value"] for w in previous]
    baseline = median(rates)
    spread = 1.4826 * median(abs(r - baseline) for r in rates)
    pooled = (sum(w["numerator"] for w in window)) / (total + current["denominator"])
    scale = spread or sqrt(
        pooled * (1 - pooled) * (1 / total + 1 / current["denominator"])
    )
    change = current["value"] - baseline
    if round(change, 12) < 0.05 or not scale or change / scale <= 2.5:
        return None
    return {
        "detector": VERSION,
        "week": current["start"],
        "numerator": current["numerator"],
        "denominator": current["denominator"],
        "baseline": baseline,
        "delta_pp": round(100 * change, 6),
        "standardized": change / scale,
        "method": "MAD" if spread else "pooled SE",
    }
