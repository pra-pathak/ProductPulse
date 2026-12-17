"""Frozen linear baselines and independent candidate discovery."""

import hashlib
import re
from pathlib import Path

import numpy as np
from sklearn.cluster import KMeans
from sklearn.feature_extraction.text import HashingVectorizer
from sklearn.preprocessing import normalize
from threadpoolctl import threadpool_limits

from productpulse_ml.encoder import encode

ARTIFACT = Path(__file__).with_name("baseline.npz")
SEED = 1729
INTENTS = ["problem", "feature_request", "praise", "question", "other"]
SENTIMENT = ["negative", "neutral", "positive", "mixed", "unknown"]
LEXICON = {
    "delivery": r"deliver|courier|\blate\b|डिलीवरी",
    "refund": r"refund|money back|पैसे वापस",
    "offers": r"coupon|discount|offer",
    "support": r"support|customer service|\bagent\b|मदद",
    "address": r"address|पता",
    "freshness": r"fresh|rotten|fruit|ताज़",
    "stock": r"stock|स्टॉक",
    "checkout": r"checkout|payment",
}
TOPICS = list(LEXICON)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def counts(texts):
    from scipy.sparse import hstack

    return hstack(
        [
            HashingVectorizer(
                n_features=4096,
                analyzer=kind,
                ngram_range=grams,
                alternate_sign=False,
                norm=None,
            ).transform(texts)
            for kind, grams in [("word", (1, 2)), ("char_wb", (3, 5))]
        ],
        format="csr",
    )


def keyword(text):
    return [k for k, v in LEXICON.items() if re.search(v, text, re.IGNORECASE)]


def predict(texts, path=ARTIFACT):
    with np.load(path, allow_pickle=False) as model:
        features = normalize(counts(texts).multiply(model["idf"]))

        def scores(key):
            return features @ model[key] + model[key + "_bias"]

        intent = scores("intent")
        sentiment = scores("sentiment")
        topics = scores("topic")
    output = []
    for i, text in enumerate(texts):
        labels = [k for k, v in zip(INTENTS, intent[i], strict=True) if v >= 0]
        candidate = [k for k, v in zip(TOPICS, topics[i], strict=True) if v >= 0]
        tags = keyword(text)
        unknown = not tags and (max(topics[i]) < 0.15 or len(text.strip()) < 4)
        if not tags and not unknown:
            tags = candidate
        polarity = SENTIMENT[int(sentiment[i].argmax())]
        output.append(
            {
                "intents": labels if labels and not unknown else ["unknown"],
                "sentiment": polarity if not unknown else "unknown",
                "topics": tags or ["unknown"],
                "candidate": candidate,
                "outlier": bool(unknown),
            }
        )
    return output


def analyze(texts, mode):
    if not texts:
        raise ValueError("No inputs")
    distinct = sorted(set(texts))
    index = {t: i for i, t in enumerate(distinct)}
    results = predict(distinct)
    vectors = encode(distinct, mode)
    eligible = [i for i, r in enumerate(results) if not r["outlier"]]
    groups = np.full(len(results), -1)
    if eligible:
        k = min(
            8,
            max(1, round(len(eligible) ** 0.5)),
            len(np.unique(vectors[eligible], axis=0)),
        )
        with threadpool_limits(limits=1):
            groups[eligible] = KMeans(
                n_clusters=k, n_init=10, random_state=SEED
            ).fit_predict(vectors[eligible])
    return [
        (results[index[t]], vectors[index[t]], int(groups[index[t]])) for t in texts
    ]
