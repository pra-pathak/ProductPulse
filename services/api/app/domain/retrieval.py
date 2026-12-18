"""Exact lexical retrieval and reciprocal rank fusion over scoped revisions."""

import re
from collections import Counter
from math import log

VERSION = "bm25-vector-rrf-v1"


def tokens(text):
    return re.findall(r"[^\W_]+", text.casefold())


STOP_WORDS = frozenset(
    [
        "the",
        "this",
        "that",
        "is",
        "of",
        "a",
        "and",
        "to",
        "what",
        "how",
        "it",
        "about",
        "are",
        "reviews",
        "feedback",
        "show",
        "me",
        "please",
        "tell",
        "us",
        "do",
        "say",
        "for",
        "in",
        "on",
        "my",
    ]
)


def keywords(text):
    return set(tokens(text)) - STOP_WORDS


def rank(question, documents, similarities):
    # Collapse repeated templates before either top-k cut.
    unique = {}
    for key in sorted(documents):
        unique.setdefault(" ".join(documents[key].casefold().split()), key)
    docs = {key: Counter(tokens(t)) for t, key in unique.items()}
    if not docs:
        return [], []
    terms = keywords(question)
    df = Counter(term for counts in docs.values() for term in counts if term in terms)
    n = len(docs)
    avg = sum(c.total() for c in docs.values()) / n or 1
    scores = {}
    for key, c in docs.items():
        norm = 1.2 * (0.25 + 0.75 * c.total() / avg)
        scores[key] = sum(
            log(1 + (n - f + 0.5) / (f + 0.5)) * c[t] * 2.2 / (c[t] + norm)
            for t, f in df.items()
        )

    def top(values):
        return sorted(
            (k for k in docs if values.get(k, 0) > 0), key=lambda k: (-values[k], k)
        )[:30]

    lexical = top(scores)
    fused = Counter()
    for ranking in (lexical, top(similarities)):
        for i, key in enumerate(ranking, 1):
            fused[key] += 1 / (60 + i)
    return lexical, sorted(fused, key=lambda k: (-fused[k], k))


def validated(claims, metrics, documents):
    for c in claims:
        if c.kind == "metric":
            if c.metric_id not in metrics or c.evidence_ids or c.text is not None:
                return False
        elif c.kind == "quote":
            if (
                c.metric_id
                or len(c.evidence_ids) != 1
                or not c.text
                or c.text not in documents.get(c.evidence_ids[0], "")
            ):
                return False
        else:
            return False
    return bool(claims)
