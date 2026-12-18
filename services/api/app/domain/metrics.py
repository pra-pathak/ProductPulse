"""Deterministic statistics on one record per feedback identity."""

from collections import Counter
from datetime import timedelta
from math import sqrt

from fastapi import HTTPException


def proportion(x, n):
    if not n:
        return {
            "numerator": x,
            "denominator": n,
            "value": None,
            "interval": None,
            "sparse": True,
        }
    p = x / n
    z = 1.959963984540054
    scale = 1 + z * z / n
    center = (p + z * z / (2 * n)) / scale
    delta = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / scale
    return {
        "numerator": x,
        "denominator": n,
        "value": p,
        "interval": [
            0 if x == 0 else max(0, center - delta),
            1 if x == n else min(1, center + delta),
        ],
        "sparse": n < 30 or x < 5,
    }


def topic_counts(rows, labels):
    counts = Counter()
    known = Counter()
    negative = Counter()
    for r in rows:
        counts.update(r["topics"])
        if r["sentiment"] != "unknown":
            known.update(r["topics"])
        if r["sentiment"] == "negative":
            negative.update(r["topics"])
    return [
        {
            "key": k,
            "label": labels[k],
            **proportion(counts[k], len(rows)),
            "negative": proportion(negative[k], known[k]),
        }
        for k in sorted(labels, key=lambda k: (k == "unknown", -counts[k], k))
    ]


def overview(rows, labels):
    sentiments = Counter(r["sentiment"] for r in rows)
    return {
        "count": len(rows),
        "coverage": proportion(len(rows), len(rows)),
        "sentiments": {
            k: sentiments[k]
            for k in ("negative", "mixed", "positive", "neutral", "unknown")
        },
        "negative": proportion(
            sentiments["negative"], len(rows) - sentiments["unknown"]
        ),
        "undated": sum(r["day"] is None for r in rows),
        "unrated": sum(r["rating"] is None for r in rows),
        "topics": topic_counts(rows, labels),
    }


def compare(rows, labels, products, scope):
    scope = scope or "quick_commerce"
    result = {
        "allowed": False,
        "reason": None,
        "warnings": [],
        "products": [],
        "scope": scope,
    }

    def block(reason):
        result["reason"] = reason
        return result

    if len(products) < 2:
        return block("Select at least two products.")
    if scope == "unknown":
        return block("Select a confirmed service scope.")
    groups = []
    for product in products:
        sample = [r for r in rows if r["product_id"] == product["id"]]
        eligible = [
            r
            for r in sample
            if r["scope"] == scope and r["day"] and r["locale"] not in (None, "unknown")
        ]
        result["products"].append(
            {
                **product,
                "seen": len(sample),
                "eligible": len(eligible),
                "excluded": len(sample) - len(eligible),
            }
        )
        groups.append(eligible)
    if any(not g for g in groups):
        return block(
            "Each product needs dated feedback with matching scope and known territory."
        )
    if any(
        len({r[field] for g in groups for r in g}) != 1
        for field in ("channel", "locale", "basis")
    ):
        return block("Channel, locale or territory basis differs. Align the filters.")
    start = max(min(r["day"] for r in g) for g in groups)
    end = min(max(r["day"] for r in g) for g in groups)
    if start > end:
        return block("The observed date ranges do not overlap.")
    groups = [[r for r in g if start <= r["day"] <= end] for g in groups]
    if any(not g for g in groups):
        return block("A product has no feedback in the shared period.")
    result.update(
        allowed=True,
        date_from=start,
        date_to_exclusive=end + timedelta(days=1),
        channel=groups[0][0]["channel"],
        locale=groups[0][0]["locale"],
    )
    sizes = list(map(len, groups))
    if max(sizes) > min(sizes) * 2:
        result["warnings"].append(
            "Uneven sample sizes. Rates have not been reweighted."
        )
    if len({frozenset(r["day"] for r in g) for g in groups}) > 1:
        result["warnings"].append("Observed days differ inside the shared window.")
    baseline = {}
    for i, (product, g) in enumerate(zip(result["products"], groups, strict=True)):
        stats = topic_counts(g, labels)
        for s in stats:
            if not i:
                baseline[s["key"]] = s
            ref = baseline[s["key"]]
            s["gap_pp"] = (
                None
                if not i or s["sparse"] or ref["sparse"]
                else round(100 * (s["value"] - ref["value"]), 6)
            )
        product.update(
            topics=stats,
            eligible=len(g),
            excluded=product["seen"] - len(g),
            coverage=proportion(len(g), len(g)),
            sources=dict(Counter(r["provider"] for r in g)),
        )
    if len({tuple(sorted(p["sources"])) for p in result["products"]}) > 1:
        result["warnings"].append(
            "Different source providers may affect comparability."
        )
    return result


def trends(rows, topic, start=None, end=None):
    dated = [r for r in rows if r["day"]]
    result = {"topic": topic, "weeks": [], "undated": len(rows) - len(dated)}
    if not dated and not (start and end):
        return result
    start = start or min(r["day"] for r in dated)
    end = end or max(r["day"] for r in dated) + timedelta(days=1)
    if (end - start).days > 3660:
        raise HTTPException(422, "Choose a trend range of at most ten years.")
    totals = Counter()
    mentions = Counter()
    for r in dated:
        week = r["day"] - timedelta(days=r["day"].weekday())
        totals[week] += 1
        mentions[week] += topic in r["topics"]
    week = start - timedelta(days=start.weekday())
    previous = None
    while week < end:
        stop = week + timedelta(days=7)
        stat = proportion(mentions[week], totals[week])
        partial = week < start or stop > end
        can_compare = (
            not partial
            and previous is not None
            and not previous["sparse"]
            and not stat["sparse"]
        )
        result["weeks"].append(
            {
                **stat,
                "start": max(start, week),
                "end": min(end, stop),
                "partial": partial,
                "missing": not totals[week],
                "delta_pp": round(100 * (stat["value"] - previous["value"]), 6)
                if can_compare
                else None,
            }
        )
        previous = None if partial else stat
        week = stop
    return result
