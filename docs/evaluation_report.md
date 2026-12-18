# M2 evaluation · synthetic only

Code revision **5ae9e64**. See [development output](../evals/results/synthetic_dev.json), [test output](../evals/results/synthetic_test.json), [model card](model_card.md) and [split manifest](../data/manifests/annotations_v1.json). Both reports include run ID, hashes, execution environment, timing, support, per-label metrics, per-language metrics, sentiment confusion matrix and failures by synthetic ID.

## Classification

These are macro F1 scores on authored examples. Each split contains ten texts. Classification uses a fixed label set and zero for unsupported labels. Unknown sentiment is a class. Intent and topic abstentions emit no positive labels in scoring.

| Method | Dev | Test |
|---|---:|---:|
| Intent, multi-label | 0.2333 | 0.4333 |
| Sentiment, majority baseline | 0.0923 | 0.0923 |
| Sentiment, pipeline | 0.6476 | 0.5533 |
| Topics, logistic regression alone | 0.2083 | 0.3333 |
| Topics, keyword rules alone | 1.0000 | 1.0000 |
| Topics, rules with classifier fallback | 1.0000 | 1.0000 |

The pipeline assigned topics to 9 of 10 test examples. The remaining example was authored without a supported topic. Simple keyword rules already match the small test vocabulary. There is no measured improvement from the learned topic fallback here. Neither intent nor sentiment reaches the numerical targets in §14. No human-held-out gate is established for any task.

| Test language | Texts | Intent macro F1 | Sentiment macro F1 |
|---|---:|---:|---:|
| English | 6 | 0.3333 | 0.4133 |
| Hindi | 2 | 0.0000 | 0.1333 |
| Hinglish | 2 | 0.4000 | 0.4000 |

The slices lack support for many classes. Their scores cannot rank language quality. There is no defensible population interval from this deliberately constructed set. Repeated evaluation on this published split is a regression check. Use new, permissioned and independently reviewed labels for future quality claims.

## Failure review

- s42 identified a problem but missed the simultaneous question.
- s44 missed the Hindi address question and predicted negative sentiment.
- s45 interpreted praise for support as a negative problem.
- s46 missed praise and reduced mixed sentiment to negative.
- s49 abstained on intent instead of assigning other.

These examples motivate reviewing multilabel boundaries, abstention and representation with a larger annotation effort. No threshold was adjusted on these test results.

## Encoder and integration checks

A local Windows CPU probe ran the full in-memory analysis function twice per encoder on the seven distinct grocery templates. MiniLM took 1.843 s and 0.0486 s. Lexical TF-IDF took 0.0911 s and 0.0169 s. All vectors were 384-dimensional and unit length. Both runs per encoder produced the same cluster IDs with the fixed seed, two candidate groups and one outlier. These are individual timings on a shared machine, excluding database writes. They establish neither production throughput nor cluster coherence. No human coherence review, cross-seed stability study, transformer fine-tuning or meaningful dense-versus-lexical quality comparison has been performed.

The separate integration fixture contains 1,131 CSV rows and 1,120 unique identities but only seven distinct texts. The tests check revision linkage, one vector and intent coverage per revision, multiple topics, noise count, missing-model failure and owner retry. They provide no additional independent classification examples.

## M5 synthetic checks · 18 December 2026

The [known-item benchmark](../evals/datasets/retrieval_v1.tsv) lists one fictional target per query. It reuses the 50 authored annotation documents across splits, with repeated targets. The 50 queries were written with access to the examples. The benchmark tests retrieval mechanics and cannot estimate relevance on independent user questions. [Raw ranking results](../evals/results/retrieval_v1.json) precede the shorter display limit and similarity cutoff.

| Method | Recall@5 | Recall@10 | MRR@10 | NDCG@10 |
|---|---:|---:|---:|---:|
| BM25 | 0.98 | 0.98 | 0.960 | 0.965 |
| BM25 + MiniLM fusion | 1.00 | 1.00 | 0.947 | 0.960 |

BM25 missed query 36 about apple freshness. Fusion recovered it, but ranked some other matches lower. The sample is small and correlated. No statistical superiority or independent language quality claim follows.

The [response contract cases](../evals/results/answers_v1.json) passed seven citation checks, two numeric checks and six unsupported routing checks. They include a mismatched ID, a missing reference, invented quote, numeric injection, stale count and unsupported request. Database tests also check inaccessible workspace IDs, membership, product and date restrictions, revocation and purge. No human reviewer support scores or agreement data exist.

The [seeded detector simulation](../evals/results/signals_v1.json) injected an 18 percentage point increase over a 10% base rate in the last week. The first eligible screen caught 186 of 200 spikes and missed 14. It flagged 12 of 200 null windows. Recall was 93%, precision was 93.94% under the artificial equal mix, and the false alarm rate was 6%. Separate groups of 200 low-volume and 200 missing-week cases produced zero candidates each. No delayed detection was measured beyond the first eligible week. No multiple-testing adjustment was made. These results justify an investigation queue only. The saved JSON includes example failure indices.
