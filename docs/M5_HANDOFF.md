# M5 handoff · 18 December 2026

The local build covers PP-022 through PP-025 with fictional feedback, deterministic answers and manual review. The coordinator handles pushing. Start with the [master plan](PRODUCTPULSE_MASTER_PLAN.md), [checkpoint](checkpoint.md), [architecture decisions](adr/README.md) and [evaluation report](evaluation_report.md).

## Reproduce on a local machine

Follow the [README](../README.md) prerequisites. Start Docker Desktop, stop the dev stack, and create .env from .env.example only for a fresh clone. Preserve existing database credentials. Use disposable local PostgreSQL databases for tests.

```sh
make setup
make migrate
make seed-demo
git diff --exit-code -- data
make test
make evaluate-signals
cd apps/web
npx playwright install chromium
cd ../..
make smoke
make dev
```

On Windows use mingw32-make and npx.cmd. Migration m5 follows m4_scope. Back up before changes. Downgrading drops placement and investigation history and revokes embedding reads. Restore from an owner-approved backup if needed. Never restore removed corpus data without resolving deletion obligations.

The commands above work without a model download. To reproduce the hybrid benchmark, use **make evaluate-retrieval** with the pinned MiniLM cache. If missing, the separate **make model-cache** command described in the [M2 handoff](M2_HANDOFF.md) downloads public weights. No feedback is sent. To use hybrid retrieval in the app, restart with those weights available and run a new import in a fresh workspace. Earlier lexical runs remain lexical. The benchmark writes [ranking results](../evals/results/retrieval_v1.json). The other evaluation target writes [contract results](../evals/results/answers_v1.json) and [simulation results](../evals/results/signals_v1.json).

## Walkthrough

1. Use the [M4 instructions](M4_HANDOFF.md) to register fictional sources with explicit display and export rights, import the bundled CSV and create a reviewed decision. Old permission snapshots are never automatically upgraded.
2. Open Copilot on the original snapshot. Choose **Refund rate and examples**. Check 154 mentions among 1,120 reviews. Open a revision and compare the quote, row and source. Use **Check metric** for the corresponding analysis. Apply just Demo Grocery A and check 98 mentions. Dates use an exclusive upper bound. For additional structured filters save a snapshot in Overview first. Transient product and date filters do not change a brief's stored metric.
3. Ask **How many reviews?**, **Compare Refund**, or **Refund weekly change**. Comparison uses a shared date window and the original comparability rules. Weekly changes require adequate consecutive full weeks. Search for a phrase to see excerpts. **How many orders?** should abstain. Prompts stay out of URLs and questions disappear when leaving the component. Only the owner can submit questions. Generation is disabled.
4. Open Roadmap for the same snapshot. A reviewed or decided brief starts under Unplaced. Choose Next, specify a review date and record a hypothesis and success metric. Save and inspect move history. Stale edits require reloading. Returning a brief to draft hides it from the board.
5. Open Trends. The bundled dataset has too few complete weeks for a candidate. Use **make evaluate-signals** to test missing weeks, low volume, nulls and injected spikes. The API integration test test_copilot_and_alerts creates a separate five-week corpus, reviews a candidate and verifies removal. Never label a candidate a confirmed incident.
6. Check deletion only in a disposable workspace. Verify former links stop resolving and owner receipts survive as described in M4. Prior downloads and data already rendered in open tabs cannot be recalled.

## Constraints and remaining work

- The local API scans permitted cohorts exactly. BM25 and vector ranking use up to 30 results per list. A lexical-only fallback is visible in the retrieval detail. There is no shared query cache, provider integration, generated summary or automated publication.
- Comparison, weekly and ad hoc metric IDs are deterministic references to a scoped calculation. Only persisted snapshot metrics can be pinned. Evidence answers quote redacted feedback verbatim. The grammar is deliberately narrow. Similarity and citation checks cannot establish meaning or user intent. Independent multilingual judgments, counterexample review and reviewer agreement remain open.
- The board stores append-only events with bucket and review date. It has no within-column ordering. Alerts require daily coverage and use observed activity as a proxy. They are experimental. The simulation measured a 6% null alert rate.
- Carry forward M4's manual retention and backup limits, production authentication, recruitment and real-data rights questions. No hosted CI or public deployment was verified here.

## Prompt for the receiving agent

> Read AGENTS.md and docs/PRODUCTPULSE_MASTER_PLAN.md in full. Inspect git status, docs/checkpoint.md and docs/adr before changes. Reproduce M5 using docs/M5_HANDOFF.md on disposable synthetic data. Check the pinned encoder and lexical fallback separately. Verify the evidence IDs, counts, scoped drilldowns, stale moves, abstentions, permission changes and purge behavior. Report failures and fix regressions within the authorized scope. Do not invent human judgments, interviews, source grants or deployment results. Consult the owner before material decisions, paid services or external processing. Stop at the M5 gate until the owner authorizes the next milestone.
