# M4 handoff · 18 December 2026

The local decision workflow uses fictional imports only. See the [master plan](PRODUCTPULSE_MASTER_PLAN.md), [checkpoint and changelog](checkpoint.md), [decisions](adr/README.md) and [setup](../README.md). The coordinator will push the commits.

## Reproduce

Start Docker Desktop with Linux containers. Set up .env from .env.example once on a fresh clone. Keep existing settings on upgrades. Stop any running dev stack. Use local test credentials and a disposable PostgreSQL environment only.

```sh
make setup
make migrate
make seed-demo
git diff --exit-code -- data
make test
cd apps/web
npx playwright install chromium
cd ../..
make smoke
make dev
```

Use mingw32-make and npx.cmd on Windows. The test and smoke targets provision temporary databases. Migrations m4 and m4_scope upgrade m3_counts. Back up before upgrades. Downgrading m4 drops decision data and audit receipts. A downgrade cannot undo a purge.

## Exercise the feature

1. At http://127.0.0.1:3000 create a disposable workspace. Register both fictional products with permission to analyze, display and export internally. Follow the [import walkthrough](demo_script.md). Old manifests lack explicit rights. Use a fresh workspace and import again. Never backfill approval.
2. After analysis, open Compare, choose a refund count, open a review and select **Use in opportunity**. Or choose a topic under Topics and start a brief from its label. These links offer a candidate. Pinning requires an explicit action after saving.
3. Describe the problem, journey, proposed action and open questions. Save a draft with unknown reach. Confirm it stays unscored. For an arithmetic check use 200 fictional users over Q1, impact 2, confidence 50% and effort 2 person-months. The score is 100. Record why you chose the assumptions. Save a decision independently. Change a second brief to another period to check the ranking warning.
4. Choose **Pin evidence** to attach the selected revision. Add a saved metric and a note. Use Overview to save a filtered snapshot before creating a narrower brief. Transient drilldown filters never change a pinned metric. Export Markdown and CSV. Check the revision, source, metric numerator and denominator against the snapshot. Review decision history and unpin a citation.
5. In Settings verify the target ID. Only confirm deletion for the disposable dataset. Wait for the worker receipt, then reload the former snapshot URL. Check the removed state. Repeat for the disposable workspace if desired.

## Operational limits

- Owner writes and exports use the existing local session. Viewers can read briefs. The local web proxy has a single development identity. Tenant and viewer tests also exercise the API directly. Production authentication and public hosting remain unresolved.
- Decision state and history use validated JSONB. History records evidence target IDs and notes without copying review snippets. Snapshot membership is enforced by composite foreign keys. Lists load all briefs and history per snapshot. Profile and paginate before scaling.
- The worker processes a purge atomically. A queued deletion is pending until the receipt reads removed. Check GET /api/v1/purges/{job_id} with the requesting identity. For a failed receipt inspect local constraints and worker health before submitting again. Failure rolls back the data changes. Prior downloads, already open tabs, original CSV files and external backups need independent handling.
- Local retention is manual. The 90-day target has no scheduler. There are no managed backups or guaranteed backup expiry. The owner must track expiry and destroy any copies separately. Audit events and receipts keep IDs, actions and timestamps. User identities can belong to other workspaces. Shared revisions survive while referenced. A shared legacy M1 import without revision pins makes a partial purge ambiguous. The API rejects it with 409. Review the older dataset separately. Only purge the whole workspace if explicitly intended.
- No new human study, real data approval, hosted CI result, model quality claim or deployment is included. Carry forward the [M3 handoff](M3_HANDOFF.md) and deferred discovery interviews.

## Prompt for the receiving agent

> Read AGENTS.md and docs/PRODUCTPULSE_MASTER_PLAN.md in full. Check Git status, docs/checkpoint.md and docs/adr first. Reproduce M4 using docs/M4_HANDOFF.md on a disposable local database. Verify seed parity, snapshot scope, tenant denial, revocation, RICE validation, actual download contents and deletion receipts. Record any failures and correct M4 regressions before advancing. Review unresolved discovery, rights, retention and authentication with the owner. Never invent confirmations or use real feedback. Ask before material changes, invitations, spending or external processing. Stop at the M4 gate until explicitly authorized to proceed.
