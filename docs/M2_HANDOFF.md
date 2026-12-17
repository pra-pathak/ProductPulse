# M2 owner handoff

Use the [master plan](PRODUCTPULSE_MASTER_PLAN.md), [checkpoint](checkpoint.md), [model card](model_card.md) and [evaluation report](evaluation_report.md). [M1 handoff](M1_HANDOFF.md) remains the source for local authentication, setup troubleshooting and open ingestion work. Its M1 milestone boundary is historical. The coordinator authorized M2 and retained responsibility for pushing.

## Start here

On a new machine follow the [README](../README.md) prerequisites and copy .env.example to .env once. On an M1 checkout keep the existing .env and stop make dev before upgrading. Run from the repository root. Replace make with mingw32-make in Windows PowerShell.

```sh
make setup
make migrate
make seed-demo
make test
make evaluate
cd apps/web
npx playwright install chromium
cd ../..
make smoke
make dev
```

Use http://127.0.0.1:3000 and the [import walkthrough](demo_script.md). Use a fresh workspace. Older M1 imports lack revision pins and are deliberately excluded from automatic analysis. Replaying an old checksum in its original workspace returns the previous import. No history is silently reconstructed or retrained.

The default PULSE_ENCODER=auto works without model downloads. A fresh machine uses the lexical fallback. To use MiniLM, stop the launcher and run **make model-cache** followed by **make dev**. The explicit download is about 128 MB and verifies SHA-256 for both files. It sends no feedback. Set MODEL_CACHE_DIR to an absolute local directory if required. The default is ~/.cache/productpulse. Use PULSE_ENCODER=minilm for strict mode or lexical to force TF-IDF. Only the optional cached-encoder test skips without the files. No provider key is required.

## Interpret the result

Wait for **Import succeeded** and then **Analysis ready**. The sample should show 1,120 processed and an unknown-topic count. The encoder name is shown beside the count. The latest run ID, encoder, state, error code and counts are in the existing job status response. There is no analytics explorer in M2.

Each import transaction pins revisions. Final import completion queues a separate model run. A five-minute lease, periodic heartbeat, attempt fence and row lock protect publication. A crashed worker can reclaim an expired run up to three claims. Output rows and ready state commit together. If a required weight is missing, fix the cache or choose lexical mode, restart the stack, reopen the workspace and choose **Retry analysis**. The failed run remains visible in storage. Retry creates a new run without importing again. Resolve permission failures before retrying.

## Reproducibility and remaining checks

- The committed numeric classifier is sufficient for inference. Run make train-baseline only for an explicit reviewed training change. It rewrites the NPZ and annotation manifest. Verify the source split before accepting a new manifest. Compare trained arrays numerically across platforms.
- make evaluate writes the development report. make evaluate-test rewrites the published test report. Do not tune on the ten test examples. The output includes new run metadata, so compare measures and input hashes rather than whole files.
- Confirm hosted Actions after push. Review the M1 open items, particularly real sign-in, source lifecycle, private data safeguards and restore tests. No customer data is authorized.
- Before claiming quality, obtain permitted independent labels, group source IDs and near duplicates, assess annotator agreement, and evaluate across languages. Examine the intent errors and multilingual confusion first. Add cross-seed cluster review, memory profiling and large unique-corpus testing. Analysis currently holds one import in memory and caches identical text within a run only. No cross-tenant or cross-run cache exists.
- Cluster IDs are provisional. Never use raw cluster numbers across different runs as a shared taxonomy. Topic rules and K-means are separate. There are no M3 endpoints or snapshots yet.

## Prompt for the next agent

```text
Read docs/PRODUCTPULSE_MASTER_PLAN.md fully, AGENTS.md, docs/checkpoint.md,
docs/adr/README.md, docs/M1_HANDOFF.md and docs/M2_HANDOFF.md. Inspect git
status and CI. Reproduce M2 locally on disposable PostgreSQL with pgvector.
Verify synthetic import, analysis, unknowns, missing model recovery and tenant
isolation. Review docs/evaluation_report.md, docs/model_card.md and the JSON
reports. Preserve the frozen test split. Resolve outstanding authorized M2
issues, record measured results and list owner decisions. Do not collect real
data, spend money, publish, push or begin M3 without owner authorization.
```
