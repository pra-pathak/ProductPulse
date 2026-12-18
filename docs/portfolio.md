# ProductPulse · From a refund mention to a reviewable decision

**Synthetic case study** · [Watch the captioned demo](media/ProductPulse.mp4) · [Inspect the exported brief](media/sample-brief.md) · [Run locally](M6_HANDOFF.md)

## Decision

Should a product team investigate a refund status tracker? A support message can identify uncertainty about a refund. It cannot supply the number of people affected, a business case or the cause of a delay. ProductPulse keeps those questions visible while a reviewer follows a rate back to its sources.

![Overview of the fictional feedback snapshot](media/overview.png)

## Trace the evidence

The CSV has 1,131 rows and 11 repeats. The original taxonomy identifies 154 refund mentions among 1,120 distinct reviews, or 13.75%. The aligned comparison excludes undated or ineligible rows. Grocery A has 98 of 486 mentions (20.16%) and Grocery B has 56 of 478 (11.72%). The gap is about 8.45 percentage points. The generator intentionally changes the frequency of a refund template. This exercise establishes traceability and cannot support a conclusion about actual businesses.

![Aligned numerical comparison](media/comparison.png)

A selected review asks when a refund status update will arrive. The source drawer provides a revision and CSV row. The proposed action is to test a timeline with an estimated update date. An alternative explanation is that processing is slow even when status is clear. A follow-up study should separate time to payment from clarity of communication.

![Redacted evidence and source identifiers](media/evidence.png)

## Make assumptions inspectable

The walkthrough enters hypothetical quarterly reach of 200 users, impact 2, confidence 50% and effort two person-months. These give a RICE score of 100. Unknown inputs leave the brief unscored. The human reviewer moves the experiment to Next and proposes tracking repeat contacts per return. No outcome was measured.

![RICE assumptions](media/rice.png)
![Roadmap placement](media/roadmap.png)

## Engineering choices and counterexamples

The [master plan's competitive review](PRODUCTPULSE_MASTER_PLAN.md) treats prioritization and AI answers as existing capabilities. The hypothesis worth testing here is whether preserving evidence, exclusions and assumptions together makes the decision easier to defend than manual search. [Validation is pending](validation.md).

A local PostgreSQL store combines tenant policies, analysis versions, pgvector and a leased job queue. [Architecture decisions](adr/README.md) explain the trade-offs. Repeated texts reduce CPU work. A small dictionary fits the fictional topics unusually well. Sentiment macro F1 was only 0.553 on ten authored test texts. Hybrid retrieval recovered a lexical miss but reduced reciprocal rank. The detector flagged 12 of 200 unchanged simulations. The interface exposes excerpts, permits manual decisions and abstains on unsupported numeric requests.

![Cited local answer](media/copilot.png)

## Interview narrative and CV draft

I started with the decision a reviewer needs to defend. With no approved customer corpus, I built a fictional fixture containing deliberate duplicates and missing metadata. I used a shared taxonomy and saved denominators so that an analyst could reconcile each count. The main trade-off was coverage versus reliability. I kept generation disabled and tested unsupported questions, source revocation and deletion. Next I would run the paired usability study and collect independent relevance labels before expanding automation.

**CV draft** — Built ProductPulse, a local feedback-to-decision platform with multilingual retrieval, versioned evidence, RICE scoring and permission-checked exports. Measured warm API p95 below 300 ms across five routes in one local 10,000-record synthetic test with repeated texts.

See the [performance protocol](release.md) and [quality report](evaluation_report.md) for sample sizes and limitations.
