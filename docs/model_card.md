# ProductPulse experimental baseline · M6 release notes

**Intended use** — Exercise synthetic feedback ingestion, multilingual encoding, abstention and traceable output storage on a local CPU. No real customer evaluation, automated prioritization, deployment or ranking is supported.

## Training

[Annotations v1](../data/synthetic/annotations_v1.csv) contains 50 authored fictional texts across English, Hindi and Hinglish. [Manifest](../data/manifests/annotations_v1.json) records rights, input and artifact SHA-256 and fixed split IDs. Only 30 training examples enter fitting. Dev and test have ten each. No human validation, agreement study or population sampling took place. The seven original grocery templates and their sidecar never enter fitting or scoring.

The [trainer](../ml/scripts/train.py) concatenates hashed word 1–2 grams and character-within-word 3–5 grams, with 4,096 bins each. A training-only IDF transform and L2 normalization feed balanced one-vs-rest logistic regression with alpha 0.125 and seed 1729. The portable [NPZ artifact](../ml/src/productpulse_ml/baseline.npz) stores numeric weights, biases and IDF. Workers check the manifest digest and load without pickle. Training is explicit. Recheck the manifest and regenerate evaluation records after changes. No feedback triggers retraining.

## Inference

- Intent tags use nonnegative decision margins. Empty predictions abstain. Sentiment uses the largest independent margin across negative, neutral, positive, mixed and unknown. Scores are uncalibrated. No confidence is shown.
- Shared grocery-v1 topic rules use keywords first. Without a match, the learned topic candidate needs a maximum margin of at least 0.15 and four characters. All nonnegative topic candidates then apply. The threshold is a heuristic. Outliers get unknown for all three tasks and cluster -1. This conservative coupling can suppress recognizable sentiment and intent.
- Topic assignment is distinct from discovery. K-means pools unique redacted texts within an import across products. It excludes outliers and uses ten initializations, seed 1729 and rounded square root of eligible unique count, capped by eight and the number of distinct vectors. Cluster numbers are local to a run and carry no semantic guarantee. Duplicate texts share computation and each revision receives a separate result.
- The [pinned multilingual MiniLM model](https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2/tree/e8f8c211226b894fcb81acc59f3b34ba3efd5f42) is listed under Apache-2.0. The [download command](../ml/scripts/cache_encoder.py) requests only the tokenizer and quantized AVX2 ONNX graph. Weights are outside the repository. See [hashes and implementation](../ml/src/productpulse_ml/encoder.py). CPU execution uses 128-token chunks, 16-token overlap, masked mean pooling and L2 normalization. Quantized output equivalence to the original weights was not assessed.
- The offline fallback is a 384-bin hashed character TF-IDF vector using the training IDF. Its coordinate system differs from MiniLM. Never compare vectors across encoders. Embeddings affect discovery. M5 also uses matching MiniLM vectors for retrieval. The M6 release container uses lexical discovery and BM25-only search. The recorded walkthrough uses MiniLM on the host. See the [release report](release.md) for the hardware and limits. The classifier does not use ratings, product names, dates or the evaluation sidecar.

## Known limitations

Tiny synthetic labels, vocabulary overlap and feature collisions limit transfer. The grocery lexicon cannot represent arbitrary verticals. The authored test split is visible in the repository and shares the same authoring process as training. It is not a blind benchmark. See the [evaluation report](evaluation_report.md) before interpreting results. Real inputs require the permission and privacy gates in §6.
