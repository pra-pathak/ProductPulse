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
