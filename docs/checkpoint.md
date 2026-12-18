# M0 checkpoint · 17 December 2026
**M0 technical checks passed. Recruitment deferred by the coordinator.**

## Changelog
- PP-001 initialized main against the empty supplied remote. Added the original plan, scope, locked development environment, loopback services, web shell and CI workflow.
- PP-002 chose synthetic-only development. See [source register](data_register.md).
- PP-003 generated 1,131 rows for 1,120 IDs with 11 exact repeats, separate template labels and checksummed manifest. See [label guide](methodology.md).
- PP-004 recorded [eight decisions](adr/README.md) and [wireflow](prd.md). Five private holds reserved. No participants confirmed or interviewed. No research findings.

## Verification and failures
Windows, Node 24.15.0, Python 3.12.14 and uv 0.12.18. Docker initially offline. Automatic review blocked a command including Desktop startup. After user startup Compose created a fresh healthy database and vector 0.8.1. Repeated extension bootstrap succeeded.

A clean export of staged source with fresh dependency directories and the running local Compose DB passed **mingw32-make setup migrate test seed-demo smoke** after copying .env.example and installing Playwright Chromium. Ruff lint and format, Biome, TypeScript, four pytest tests including actual vector readiness, one Vitest test, production build and two Chromium tests at 360 and 1280 px passed. The fixture test regenerates to a temporary directory and compares bytes, metadata, checksums and injected counts. [Hosted Ubuntu CI](https://github.com/pra-pathak/ProductPulse/actions/runs/50048535460) passed for c628bcd, including the clean Compose setup, seed comparison and browser smoke tests.

Initial browser startup lacked build output, then lacked the matching browser revision. Rebuilt and installed Chromium. Fixed Windows wildcard linting with explicit paths and resolved Python lint findings. Switched deprecated TestClient dependency to httpx2. The first dev launch lacked the ASGI attribute. Corrected to app.main:app and probed the launcher on loopback. Web, ready and worker live each returned HTTP 200.

## Scope resolutions and deviations
- §16 asks for migrate and seed-demo now. §17 assigns schemas and import to M1. M0 enables the vector extension only and writes fixture files only. No Alembic application migrations, database seed rows or mock analytics. The shared ML package is empty. Deferred dependencies, configuration and modules enter with their milestones.
- Compose and workflow files live at root and .github/workflows for tool discovery. The API and worker run on the host. Local DB owner credentials are for empty development only. Health paths are unprefixed root probes under §12. Worker liveness is a separate loopback server.
- JSON carries the §6.2 manifest fields with a fixed scenario clock for reproducibility. External processing is disabled, stricter than the illustrative example. No second authorized corpus available.
- The original workspace input is ignored locally once copied to the canonical docs path. Preserve the plan's Markdown hard break. No public deployment, hosted CI result, real data or demonstrated quality.

## M1 checkpoint · 17 December 2026

**Local synthetic acceptance path verified.** See the [owner handoff](M1_HANDOFF.md) for the reproducible workflow, open decisions and continuation prompt. Recruitment remains deferred. No M2 work was started.

### Changelog
- PP-005 added versioned migrations, role separation, membership checks, RLS, local development auth and standalone signed token validation.
- PP-006 added fictional source attestation, configurable CSV mapping, redaction and temporary scoped preview.
- PP-007 added explicit commit, source-aware identities, revisions, dataset membership, queued work, partial results, retries and safe error CSV.
- PP-008 added a sample reader, workspace setup, preview and confirmation UI, job progress and an end-to-end browser test.

### Verification and failures
The initial workspace insert exposed a recursive membership policy. Separate read and insert policies fixed it. An empty tuple from a role existence query caused duplicate role creation on a second database. Selecting a scalar fixed it. The original shell test called a React component directly. Rendering a React element fixed the hook failure. Reformatted the updated test and reran the full suite.

The final local mingw32-make migrate test seed-demo smoke passed with 10 Python tests, one Vitest test and three Chromium tests, lint, format, type checking and production build. Fresh test database migration, an idempotent migration rerun and unchanged seed output were verified. The browser completed 1,131 rows with 1,120 inserted and 11 duplicates. GitHub Actions for M1 remains unverified until push.

### Deviations
The local demo uses a fixture reader and a single local owner. The signed API option uses a pinned public key. No managed browser login or live provider is configured. The import job ID is also the status handle. Mapping covers multiple products in a single workspace dataset with a source snapshot per product. Feedback bodies use JSONB with validation in Python. Preview and dataset metadata record the inferred date range. The root web page combines workspace selection and imports. This build lacks full REST pagination, product editing, near-duplicate flags, private-data controls and production operations. The handoff lists remaining checks and prerequisites.

## M2 checkpoint · 17 December 2026

**Local synthetic engineering gate verified.** Code 5ae9e64. See [M2 handoff](M2_HANDOFF.md) and [evaluation](evaluation_report.md). The owner retains the push. No hosted M2 result is claimed.

- PP-009 added an annotation protocol, frozen synthetic splits, explicit word and character TF-IDF training, a numeric model artifact and offline scoring.
- PP-010 added pinned MiniLM CPU inference and a separately identified lexical fallback.
- PP-011 added pooled candidate clustering with fixed seed, duplicate-text reuse and a noise bucket.
- PP-012 added revision pins, separate leased model runs, role-scoped predictions, vectors, assignments and cluster membership, plus analysis status and retry.

The initial tokenizer 1.0 API lacked enable_truncation. Pinning 0.22.2 restored chunked encoding. The local migration upgraded M1 to m2_retry. Fresh test databases also migrated. The final mingw32-make migrate test seed-demo smoke passed with 14 pytest tests, one Vitest test, three Chromium tests, formatting, lint, type checking and a production build. A separate run with an empty cache passed fixture integration and all three browser checks. The original CSV, sidecar and manifest were unchanged. Model cache checksums passed. Explicit training, dev scoring and test scoring ran locally.

The separate authored corpus substitutes for unavailable human data and held-out generator configurations. Metrics are experimental. No quality target or deployment is claimed. See ADR-011 and ADR-012. No M3 work was started.

## M3 checkpoint / 18 December 2026

**Local synthetic acceptance checks passed.** See [M3 handoff](M3_HANDOFF.md) for setup, exact fixture expectations and remaining work. No M4 development or remote push.

### Changelog

- PP-013 added immutable, tenant-scoped snapshots, stored counts, filtered selections, lineage and current permission checks.
- PP-014 added overview coverage, sentiment, weekly context and multi-label topic prevalence with evidence links.
- PP-015 added search, sorting, cursor pagination, shared filters, source and revision evidence and owner corrections.
- PP-016 added topic examples, cluster neighbors, unknowns, manual topic splits, rename, merge and conflict detection.
- PP-017 added aligned comparisons, sample exclusions and warnings, Wilson intervals, conservative percentage-point changes, and local-calendar trends with partial and missing weeks.

### Verification and deviations

Docker Desktop was offline at resume. Starting it and waiting for Compose restored the local database. Applied m3 and m3_counts over M2 and tested fresh disposable databases. An interval test exposed floating-point drift at the boundary. Explicit endpoints at zero and full counts resolved it. Fixed React dependency linting, CSS ordering and formatting issues before the final run.

On Windows, mingw32-make migrate test seed-demo smoke passed. Ruff, Biome, TypeScript and production build passed. Results were 17 pytest tests, one Vitest and three Chromium tests. The dedicated parity test passed again with independent weekly PostgreSQL grouping and exact comparison totals. The test verifies original counts after publishing a merge, stale-edit rejection, manual reassignment, renaming, cross-workspace denial and revocation. Browser tests exercise search, reset, comparison to reviews, keyboard dismissal, pagination, trends, topic detail, merge and history at narrow width. Git diff for data was empty after regeneration.

ADR-013 and ADR-014 document the scoped implementation. Publication is synchronous. Query-time rates use the filtered population. Full snapshot counts are persisted. The selector lists up to 100 snapshots. No human data, hosted M3 CI result, load test, deployment or production readiness claim is implied.

## M4 checkpoint / 18 December 2026

### Changelog

- PP-018 added snapshot-scoped opportunities, manual decisions, review and metric pins, optimistic edit checks and history.
- PP-019 added nullable RICE estimates, period-aware ranking and redacted owner downloads in Markdown and CSV.
- PP-020 added explicit source permissions for decisions, owner-confirmed dataset and workspace purge jobs, dependency cleanup, safe audit records and requester receipts.
- PP-021 extended the disposable PostgreSQL and Chromium checks through export and deletion. The [M4 handoff](M4_HANDOFF.md) includes setup, a walkthrough, operational limits and an agent prompt.

### Verification and deviations

Applied m4 and m4_scope over the local M3 database and ran fresh database tests. Fixed a TypeScript empty response error, lint findings and two ambiguous browser selectors. The first browser run could not find Impact by label. Another run returned Job unavailable immediately after a successful import submission. Changed FastAPI session cleanup to function scope so the transaction commits before the response goes out. The next run reached both downloads and deletion but matched the Next route announcer alongside the application alert. Scoped the assertion to main.

ADR-015 and ADR-016 cover JSONB decision fields, snapshot-only citations, owner-only export, the manual retention target and purge boundaries. M1 legacy datasets without pinned revisions can block partial deletion. Pre-M4 manifests without explicit display and export require a fresh authorized fictional import for the entire workflow. Deferred discovery interviews, production auth and deployment remain open. No M5 changes or remote push.

**Local M4 synthetic gate passed.** The final mingw32-make migrate test seed-demo smoke run passed Ruff, formatting, 19 pytest cases, Biome, TypeScript, one Vitest case, the production build and three Chromium tests. Verified unchanged data and master plan with git diff --exit-code -- data docs/PRODUCTPULSE_MASTER_PLAN.md. Tests include stale versions, invalid numbers, viewer restrictions, cross-workspace denial, source revocation, overlapping imports, audit receipts, workspace removal, two downloaded file contents and a removed snapshot. Hosted CI remains unverified.

## M5 checkpoint / 18 December 2026

**Local synthetic gate passed.** Started after the M4 local technical gate. The [M5 handoff](M5_HANDOFF.md) contains commands, a walkthrough and a prompt for the next agent. Hosted CI and human evaluation are outstanding. No M6 work or push.

### Changelog

- PP-022 added scoped BM25 and exact MiniLM vector search, reciprocal rank fusion, duplicate removal and a 50-query known-item benchmark.
- PP-023 added a deterministic evidence copilot with product and date scope, typed metric references, redacted quote validation, drilldowns and abstention. External generation is disabled.
- PP-024 added explicit owner placement of reviewed opportunities, review dates, hypotheses, outcomes, success metrics, stale-write protection and history.
- PP-025 added a four-week baseline, weekly candidate screening, owner confirmations and dismissals, and synthetic simulations.

### Verification and deviations

On Windows, mingw32-make migrate test seed-demo smoke passed with 23 Python tests, one Vitest case and three Chromium tests. Ruff, Biome, TypeScript and the production build passed. Checked fresh databases and the upgrade from m4_scope. A second smoke run verified that unsupported URL filters cannot silently broaden the answer scope. The targeted test_copilot_and_alerts also passed with PULSE_ENCODER=lexical. Seed regeneration and git diff --exit-code -- data docs/PRODUCTPULSE_MASTER_PLAN.md showed no changes.

Ran mingw32-make evaluate-retrieval evaluate-signals with identical result hashes on rerun. Hybrid Recall@10 was 50/50 versus 49/50 for BM25, with lower reciprocal rank. Citation, numeric and unsupported-route checks passed 15 fixed cases. The detector missed 14 spikes and flagged 12 null windows among 200 of each. See [evaluation details](evaluation_report.md). Resolved an initial encoder file path lookup and Ruff findings during implementation.

ADR-017 and ADR-018 describe the local-only design, ephemeral question history, derived metric IDs, event-based board, collector proxy and lack of an external provider. Independent annotations, human review, hosted testing, large-scale performance and previous operational limitations remain open.

## M6 checkpoint / 18 December 2026

**Engineering verification passed locally. PP-027 remains open with the owner.** See the [M6 handoff](M6_HANDOFF.md), [release report](release.md), [case study](portfolio.md) and [validation protocol](validation.md). This is the final planned milestone. No public deployment, push or hosted CI claim.

### Changelog

- PP-026 added a local load and restore probe, queue checks, safe route telemetry, response headers, browser origin tests, dependency audit and tracked-file secret scan.
- PP-027 prepared two matched tasks, consent guidance, scoring key and counterbalanced order. The coordinator explicitly assigned five human sessions to the owner. No confirmed discovery interviews, human times, task success rates or research claims.
- PP-028 added an isolated local Compose release with a production web build, API, worker, migration and pgvector. ADR-019 records the loopback design and offline lexical fallback.
- PP-029 added seven screenshots, a real captioned 216.75-second browser recording, exported synthetic brief, model card update, technical and product reports, interview narrative, CV draft and agent handoff.

### Verification, failures and decisions

On Windows, mingw32-make migrate test seed-demo smoke passed. Ruff, Biome, TypeScript, 23 pytest cases, one Vitest case, the production build and three Chromium cases passed. The regenerated data and master plan have no Git diff. Docker Compose build migrate and up -d --wait with compose.release.yaml succeeded. The independent release browser run with PULSE_COMPOSE_SMOKE=1 passed all three cases. It used a synthetic test workspace. Local make ops reported no stale queues. The development and release volumes are separate.

The first RSS reading captured the Windows launcher alone. Corrected the probe to sum the process tree and reran both sizes. The corrected 1,000-row run took 9.69 seconds, and the 10,000-row run took 70.63 seconds. The largest warm route p95 at 10,000 rows was 293.93 ms. Four concurrent readers reached 709.73 ms p95. A separate database restore verified six table counts, RLS and vector dimensions. See evals/results/load_v1.json. These results use repeated texts and one local identity.

The initial recording stalled on a hidden product label. Stopped the capture worker, scoped the locator to visible elements, rehearsed all 20 scenes and recorded again. FFmpeg encoded the MP4 and ffprobe verified duration. The first pip-audit invocation required an explicit requirements file. The final make audit uses an export of the locked packages. npm production and Python audits reported no known vulnerabilities. The initial broad scan included ignored build artifacts. The release check scans tracked files against reviewed fingerprints for example credentials and digests. No unreviewed matches remained. No public credentials, production database, real feedback, participant records or paid provider were used.
