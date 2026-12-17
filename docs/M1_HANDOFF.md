# ProductPulse owner handoff · M1

**Status on 17 December 2026** — Local synthetic import passed the milestone's fixture, permission, duplicate, progress and demo checks. M0 recruitment was explicitly deferred by the person coordinating this handoff. No participant is confirmed. No data rights, cloud identity tenant, hosted build or deployment are implied. The master plan remains authoritative.

## Run from a fresh checkout

Clone the owner's repository after the M1 commit is pushed. If you already have a checkout, inspect git status and synchronize without discarding local changes. Check that this file exists on your branch. Install Git, Docker Compose v2 with a running Linux engine, GNU Make, Node 24.15.0 with npm and uv 0.12.18. uv installs Python 3.12.14. Use a local directory outside cloud sync.

```sh
git clone https://github.com/pra-pathak/ProductPulse.git
cd ProductPulse
cp .env.example .env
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

On Windows PowerShell use Copy-Item instead of cp, mingw32-make instead of make and npx.cmd if script execution is restricted. On Linux CI, install the browser using npx playwright install --with-deps chromium. Free ports 3000, 3100, 8000, 8001 and 55432. Stop development with Ctrl+C before smoke tests. Docker Compose runs Postgres only. The host launcher starts the web, API and worker together.

Open **http://127.0.0.1:3000**. Use the numeric host because the development proxy validates it. Follow the [demo walkthrough](demo_script.md). The fixture is [quick_commerce_v1.csv](../data/synthetic/quick_commerce_v1.csv). Seeding regenerates files, so a blank workspace on first launch is expected. Never upload the labels sidecar.

## Upgrade from M0

Keep your existing ignored .env. Compare against [.env.example](../.env.example) privately. Keep the migration owner URL and POSTGRES_PASSWORD consistent. Change DATABASE_URL to the pulse_api login and add WORKER_DATABASE_URL with the pulse_worker login. The local defaults use the same pulse database and port 55432. Run setup, migrate and seed-demo again. The migration creates missing roles, leaves existing passwords unchanged and applies Alembic revision m1. Only use these defaults on a disposable local instance. Never commit .env.

## What runs and where

| Area | Starting files | Behavior |
|---|---|---|
| PP-005 | [Migration](../services/api/migrations/versions/m1.py), [auth](../services/api/app/security.py) | API and worker roles, tenant policies, memberships and same-workspace foreign keys. Local owner or separately configured RS256 API validation. |
| PP-006 | [CSV parser](../services/api/app/domain/csv_input.py), [routes](../services/api/app/routers/imports.py) | UTF-8, 20 MB, 50,000 rows, 10,000 text characters. Exact product names. Optional dates and ratings. Date-only values use UTC midnight. Redacted preview shows up to 20 valid rows. |
| PP-007 | [Queue](../services/worker/worker/job_store.py) | Explicit commit queues staged redacted rows. A worker claims with SKIP LOCKED, renews a 60-second lease and atomically commits up to 200 rows plus counts per batch. Three automatic attempts before failure. Owner retry resumes remaining rows. |
| PP-008 | [Web page](../apps/web/app/page.tsx), [browser test](../apps/web/tests/import.spec.ts) | Isolated read-only sample, registration, mapping, confirmation, polling, CSV error download and retry. Last job ID is stored per workspace in the browser. |
| Verification | [CI](../.github/workflows/verify.yml), [tests](../services/api/tests), [checkpoint](checkpoint.md) | Import and browser tests create random local test databases using the migration role, migrate them and drop them on normal completion. |

A preview expires after 20 minutes. Worker polling purges expired previews. Commit checks actor, workspace, expiry and current permissions. Workspace plus file SHA-256 identifies a dataset. Same file and mapping return the original job. A changed mapping for that file returns 409. A source-scoped external ID is hashed. Changed bodies create revisions. Without an ID, a contextual fingerprint includes a repeat counter so two identical short reviews in one file can coexist. Overlapping exports without IDs remain ambiguous.

## Verification record

On Windows with a local PostgreSQL 17 / pgvector 0.8.1 container, the final command mingw32-make migrate test seed-demo smoke passed. Ruff, Biome, TypeScript and the Next.js production build passed. Ten pytest tests, one Vitest test and three Chromium tests passed. The two viewport checks use 360 and 1280 pixels. The full browser test submits the fixture through the UI and waits for the real worker. The fixture files regenerated without a diff.

Expected fresh import totals are **1,131 seen = 1,120 inserted + 0 updated + 11 duplicates + 0 rejected**. The integration test checks 1,120 dataset links, repeat commit, same-file replay and simulated lease expiry after a committed batch. It also covers revised IDs, role denial, foreign sources, revoked permissions, expired previews and a partial job with a safe error report. Lease expiry was simulated in SQL. A real process-kill recovery exercise is still outstanding. Hosted M1 CI must be checked after the push.

## Remaining work in priority order

1. **Owner decisions.** Confirm the intended identity provider and hosting boundary. Arrange discovery interviews with consent. Five earlier calendar holds belong to the coordinator's calendar and do not transfer with the repository. No interviews or findings were recorded. Keep participant details outside Git.
2. **Check the remote and validate locally.** Verify the exact pushed SHA in Actions. Reproduce this document's commands. Run the failure example from the demo. Add a worker kill/restart test and concurrent duplicate-commit test. Check that the final counts and revision membership match a clean import. Test downgrade and restore only on disposable databases.
3. **Finish authentication before any shared deployment.** The launcher uses one shared local identity and a per-launch credential between the web server and FastAPI. This does not authenticate individual browser users. Standalone API mode accepts AUTH_ISSUER, AUTH_AUDIENCE and AUTH_PUBLIC_KEY together for an RS256 public PEM. It disables local fallback when any are set. The key verification tests use generated keys. No managed sign-in, browser session lifecycle, live JWKS rotation, invitation flow or production authorization review has occurred. Add these only after the owner selects a provider. Never expose the local proxy publicly.
4. **Tighten ingestion and schema parity.** Add full source register fields and source lifecycle controls, product edit/archive, cursor pagination and typed API responses per §12. Add near-duplicate flags, source-specific deduplication rules for overlapping exports, language detection at its planned stage and support for multiple sources per product in the UI. Persist structured feedback metadata in typed columns where §8 requires it. Add a versioned migration instead of editing an applied revision. Verify constraints, row policies and safe error reporting.
5. **Preserve the synthetic boundary.** Only internal fictional data is authorized. Attestation is a declaration, not a detector of real data. Automated redaction can miss identifiers. The 90-day retention field is metadata only. Add retention enforcement, purge, backup recovery, end-to-end privacy checks, rate limits and production secret management before processing private data. Follow the [register](data_register.md) and §6. Do not scrape or use paid APIs.
6. **Stop at the milestone boundary.** Report remaining limitations and receive the owner's decision before M2. No annotation split, ML training, embeddings, topic discovery, analytics, opportunity builder or copilot is implemented. Do not interpret the sample as observations about real companies.

## Recovery

- Docker unavailable or migration connection refused — start Docker Desktop, check docker compose ps and run docker compose up -d --wait db. Check 55432 and verify the three database URLs refer to the same local database. Avoid deleting volumes.
- API 401 or proxy 403 — use make dev and the exact numeric host. Starting only npm does not start the local session. Leave AUTH_* settings unset in local demo mode.
- Preview 404 — preview again in the same workspace. A 403 requires the correct role, source and permission. A 422 usually indicates invalid columns, encoding or no valid rows.
- Stuck progress — check http://127.0.0.1:8000/health/ready and http://127.0.0.1:8001/health/live. Restart make dev, reopen the workspace and allow the lease to expire. A live worker probe alone cannot prove queue connectivity. Retry failed jobs only after resolving the cause.

## Paste this prompt into the owner's coding agent

```text
Read docs/PRODUCTPULSE_MASTER_PLAN.md fully as the source of truth. Read AGENTS.md,
docs/M1_HANDOFF.md, docs/checkpoint.md, docs/adr/README.md and docs/data_register.md.
Inspect git status, the current SHA and CI before editing. Preserve existing work.
Reproduce the M1 setup, migration, test, seed and browser checks on disposable local
PostgreSQL with pgvector. Confirm 1131 seen, 1120 inserted, 11 duplicates and no
additional rows on replay. Work through the remaining M1 engineering items in the
handoff, starting with failed checks, isolation, recovery and contract gaps. Add tests
for each change. Keep recruitment deferred until the owner supplies participants.
Use synthetic inputs only. Never commit secrets, contact participants, scrape data,
spend money or configure a live provider without explicit owner approval.
Report blocked decisions separately. Update the checkpoint with commands, observed
results, deviations and remaining risks. Stop before M2 and before pushing changes.
```
