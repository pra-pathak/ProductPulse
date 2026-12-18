# Product validation · PP-027

**Owner action pending.** The coordinator assigned the five sessions to the receiving owner. No interview or usability outcomes were supplied. The number of observed participants is zero. Task success, time savings, evidence accuracy, adoption and willingness to pay are unknown. Automated browser passes demonstrate software behavior only.

## Session protocol

Recruit five consenting adults, including at least three people with product, analytics or founder workflow experience where feasible. Give each a random code. Explain the purpose, voluntary participation, right to stop, intended use of aggregate results and deletion date. Obtain permission before taking notes. Use only fictional data. Keep the consent record, identifying details and notes outside Git. Do not record audio or video without separate explicit consent.

Start with a neutral interview. Ask how the participant last handled a non-sensitive example, what they used, how often, how long, which mistakes mattered, who owned the decision, what export permissions applied and whether CSV import fits their workflow. Do not show the product until this discussion ends.

### Matched tasks

Use the bundled quick-commerce CSV. Start each arm with the same file available and no analysis loaded. Prepare an empty, source-registered local workspace for the product arm and a blank spreadsheet with search for the manual arm. Give equal orientation time without revealing answers. Keep taxonomy and filters unchanged. Use the same 15-minute ceiling for each arm. Time from revealing the task to saving the brief, including processing. Record machine wait separately. Record help or timeout as unassisted failure.

- **A** asks whether to investigate a refund status timeline.
- **B** asks whether to investigate delivery timing updates.

For each arm ask the participant to load the CSV, find distinct matching reviews across both products, report numerator and eligible denominator, cite one traceable matching row, identify a caveat, record one unanswered question, and save a decision brief with a rationale. Use the same fictional estimates of 200 users per quarter, impact 2, confidence 50% and effort two person-months. Do not substitute observed review volume for reach. In the manual arm a saved spreadsheet or text brief is sufficient.

Use the sequence below to balance learning and topic effects as far as five people allow. Do not reveal the key or demo until both tasks finish.

| Slot | First | Second |
|---|---|---|
| 1 | Manual A | Product B |
| 2 | Product A | Manual B |
| 3 | Manual B | Product A |
| 4 | Product B | Manual A |
| 5 | Manual A | Product B |

### Moderator scoring and report

Check the original unfiltered fixture against the labels sidecar, which is reserved for scoring. A has 154 refund mentions and B has 152 delivery mentions among 1,120 distinct IDs. RICE is 100 in both cases. Confirm the citation against the original CSV row. A valid decision may include deferral or rejection. Mark success only for a complete unassisted brief with correct counts, citation and arithmetic. Score evidence separately as 0 unsupported, 1 partial or 2 fully traceable. Ask where users hesitated, what they mistrusted, and what they would change.

Copy this header into a private local sheet for each arm.

```csv
code,order,arm,task,seconds,processing_seconds,completed,help,timeout,counts_correct,citation_valid,rice_correct,evidence_score,failure_category,redacted_note
```

Report recruited, consented and completed counts, individual paired differences, medians by arm and median paired percentage reduction using 100 × (manual seconds − product seconds) / manual seconds. Use only successful pairs for speed and disclose excluded failures. Include every attempted product task in the success denominator. The targets are four of five successful users and a 30% reduction. No statistical significance claim is appropriate. Record failures, proposed changes, retest results and unknowns. Keep earlier M0 recruitment separate. No participant-driven iteration has occurred yet.
