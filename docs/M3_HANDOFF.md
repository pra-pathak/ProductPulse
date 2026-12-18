# M3 handoff · 18 December 2026

The local synthetic workflow now goes from a ready model run to a versioned analysis workspace. Start with the [master plan](PRODUCTPULSE_MASTER_PLAN.md), [checkpoint](checkpoint.md) and [architecture decisions](adr/README.md). See the [M1 setup notes](M1_HANDOFF.md) for database roles and the [M2 handoff](M2_HANDOFF.md) for encoder options. The coordinator is responsible for pushing the local commits.

## Reproduce locally

Use the [README](../README.md) prerequisites. Start Docker Desktop with Linux containers. For a fresh clone, copy .env.example to .env once. Preserve existing M1 or M2 settings. Stop any running dev stack first.

```sh
make setup
make migrate
make seed-demo
make test
cd apps/web
npx playwright install chromium
cd ../..
make smoke
git diff --exit-code -- data
make dev
```

On Windows PowerShell substitute mingw32-make and npx.cmd. The setup and tests use a local PostgreSQL owner for migrations and disposable test databases. Never point them at production. No new model download is required.

1. Visit http://127.0.0.1:3000. Follow the [sample import walkthrough](demo_script.md) with both fictional products. The read-only CSV excerpt does not create a snapshot.
2. Choose **Open overview** once analysis is ready. For earlier M2 runs select the workspace and **Explore analysis snapshots**. Only completed runs with pinned revisions qualify. M1-only imports must be repeated in a fresh workspace.
3. Select **Refund** in the topic table to inspect product counts, examples and cluster neighbors. Click the numerical count to see the underlying reviews. Open **View evidence** to inspect a redacted revision and source row.
4. In Compare, click the Demo Grocery A refund cell. The explorer should show exactly 98 matching records. Date, locale, scope, channel, product and snapshot are represented in the drilldown URL.
5. From the unfiltered overview choose **Trend for Refund**. Verify the five observed Monday bins below. Missing windows display no rate. Choose a weekly count to inspect the matching reviews.
6. Save a filtered snapshot from Overview. Its membership stays fixed. Return to the current full version for editing. In Topics select Delivery and Support and publish a combined label. The sample mentions both in the same reviews, so merging must not double the count. Select the original version to check history.
7. To split a topic manually, open a review in the current version, clear the old label and enter a new topic name. The new label becomes available for further corrections. No model is retrained. These are persistent workspace edits. Use a disposable workspace for the walkthrough.

## Fixture checks

| Measurement | Expected result |
|---|---|
| Deduplicated feedback | 1,120 from 1,131 imported rows |
| Refund mentions, all feedback | 154 / 1,120 |
| Dated population before comparison controls | 1,043 dated, 77 undated |
| Demo Grocery A, aligned refund sample | 98 / 486, 74 excluded |
| Demo Grocery B, aligned refund sample | 56 / 478, 82 excluded |

| Monday beginning the week in Asia/Kolkata | Refund mentions / dated feedback |
|---|---:|
| 26 Oct 2026, partial window beginning 1 Nov | 4 / 38 |
| 2 Nov 2026 | 28 / 258 |
| 9 Nov 2026 | 28 / 261 |
| 16 Nov 2026 | 34 / 258 |
| 23 Nov 2026 | 60 / 228 |

These are synthetic test expectations. The CSV contains seven repeated templates. The figures describe fixture behavior only. All counts above refer to the original taxonomy and default filters. Topic edits intentionally change results in subsequent versions.

## Engineering map

- [M3 migration](../services/api/migrations/versions/m3.py) freezes one row per feedback ID as a model run becomes ready. Existing ready M2 runs are backfilled in the migration. [Metric counts](../services/api/migrations/versions/m3_counts.py) materializes snapshot-level counts and IDs for topic prevalence, coverage and negative share. Filtered queries recompute on demand. Save a selection to persist its own membership and counts.
- [Analytics router](../services/api/app/routers/analytics.py) scopes every read by workspace and snapshot, verifies current analysis permission and serves the explorer, detail and aggregate routes. [Statistics](../services/api/app/domain/metrics.py) computes Wilson bounds, source mix, comparison controls and weekly bins.
- [Taxonomy router](../services/api/app/routers/taxonomy.py) serializes owner edits, checks the current parent version and records editor, timestamp, action and previous snapshot. Publication is synchronous and transactional. A stale parent gets HTTP 409. Reload the latest full version before trying again.
- [Workspace views](../apps/web/app/w/workbench.tsx) use /w/{workspaceId}/overview, /feedback, /topics, /compare and /trends. Imports remain at /. Keep the numeric host. The proxy requires it. Structured filters are shareable. Text searches use a temporary browser-memory key and expire on reload or when shared. Use Reset or open the latest overview.
- [Database integration checks](../services/api/tests/test_import.py) compare SQL to the API, including permission revocation, historical counts and version edits. [Statistics tests](../services/api/tests/test_metrics.py) cover missing periods, zero denominators and alignment. [Browser test](../apps/web/tests/import.spec.ts) runs through import, analysis, explorer and publication.

## Limits to retain in the handoff

- One ready model run defines one analysis dataset. Comparison requires multiple products inside it. Cross-import pooling needs explicit duplicate and sampling rules. All eligible members in a ready snapshot have been processed, so coverage is 100% for nonempty selections. This excludes rejected rows and failed or incomplete runs.
- The snapshot selector lists the latest 100 entries. Older snapshots can be addressed by UUID. The API loads matching metadata to calculate rates and page boundaries, then loads redacted text for the requested page. Profile indexing, query plans, snapshot copy cost and concurrent edits before increasing scale.
- Calendar bounds align observed dates. Partial markers describe clipped calendar weeks, not proof of complete collection. No change alerts or causal rankings are implemented. Confidence remains uncalibrated. A human reviewer can change topic labels only.
- The M1 local identity, M2 synthetic quality limits and outstanding privacy gates remain in force. No production deployment, customer evidence, source rights or recruitment results are claimed. Verify hosted CI after push. Opportunity pins, RICE, export and deletion belong to M4. Do not begin them on this checkpoint.

## Prompt for the next coding agent

```text
Read docs/PRODUCTPULSE_MASTER_PLAN.md fully, AGENTS.md, docs/checkpoint.md,
docs/adr/README.md and docs/M3_HANDOFF.md. Inspect git status and the CI run
for the actual pushed SHA. Preserve local work and the plan's synthetic-only gate.
Reproduce make setup, migrate, seed-demo, test and smoke locally. Compare the
original snapshot, aligned product cells and local-week totals to the documented
SQL fixtures. Verify corrections, merges, stale edits and workspace isolation.
Resolve any M3 regressions and document measured results. Keep model targets
separate from evidence. Do not collect real data, incur costs, send invitations,
push or begin M4 without explicit authorization.
```
