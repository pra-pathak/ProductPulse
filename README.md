<div align="center">

<img src="docs/media/hero-banner.jpg" alt="ProductPulse — From fragmented customer feedback to traceable product decisions" width="100%" />

# ProductPulse

**Turn fragmented customer feedback into traceable product decisions — not just AI summaries.**

[![Milestone](https://img.shields.io/badge/Milestone-M6%20Local%20Synthetic%20Release-9e1c47?style=flat-square)](docs/checkpoint.md)
[![Python](https://img.shields.io/badge/Python-3.12%20%7C%20FastAPI-16243a?style=flat-square)](pyproject.toml)
[![Web](https://img.shields.io/badge/Web-Next.js%2016.5%20%7C%20React%2019-16243a?style=flat-square)](apps/web/package.json)
[![Database](https://img.shields.io/badge/PostgreSQL-17%20%2B%20pgvector-16243a?style=flat-square)](compose.yaml)
[![ML](https://img.shields.io/badge/ML-Local%20CPU%20%7C%20Zero%20Paid%20APIs-334155?style=flat-square)](docs/model_card.md)

[Overview](#why-productpulse) · [Workflow](#end-to-end-workflow) · [Product Tour](#visual-product-tour) · [Architecture](#architecture--guardrails) · [Quick Start](#quick-start) · [Benchmarks](#ml-evaluations--measured-performance) · [Docs](#documentation-map)

</div>

> [!IMPORTANT]
> **M6 Local Synthetic Release.** ProductPulse currently runs on **loopback (`127.0.0.1`)** with **fictional quick-commerce feedback** (`Demo Grocery A` and `Demo Grocery B`), an ephemeral local owner credential, and **external LLM generation disabled**. Production sign-in, live store scraping, and public hosting are intentionally excluded from this build.
>
> **New owner or coding agent?** Start with the **[M6 Handoff](docs/M6_HANDOFF.md)** for open tasks (`PP-027` usability study), verification steps, and continuation context.

---

## Why ProductPulse?

Product teams drown in qualitative feedback yet struggle to defend prioritization decisions. Manual spreadsheets break down on duplicate entries, shifting topic tags, mismatched product time windows, and cherry-picked quotes. Generic AI summarizers often invent priority scores or obscure how many users actually mentioned an issue.

ProductPulse separates **language understanding**, **deterministic arithmetic**, and **human judgment**:

| Principle | How ProductPulse Enforces It |
|---|---|
| **Traceable to the Source** | Every prevalence rate, sentiment share, and opportunity brief links directly to immutable snapshot revisions and redacted CSV row provenance. |
| **Fair Comparisons Only** | Cross-product views align date ranges, locale, channel, and service scope; display `x / n` with 95% Wilson intervals; and surface excluded or small-sample cohorts. |
| **Zero Hallucinated Metrics** | Deterministic PostgreSQL and Python functions compute all counts and rates. The local Copilot validates every quote and metric ID, and **abstains** on unsupported queries. |
| **Humans Own Prioritization** | Reviewers edit topic taxonomies, enter independent RICE assumptions (never substituting review counts for reach), approve briefs, and place items on the roadmap. |
| **Offline-First & Private** | Runs completely offline on local CPU (`MiniLM-L12-v2` ONNX or lexical TF-IDF fallback). Redacts likely PII before storage and supports owner-confirmed cascade deletion. |

---

## End-to-End Workflow

<div align="center">
  <img src="docs/media/workflow-infographic.png" alt="ProductPulse 6-Stage End-to-End Intelligence Pipeline" width="100%" />
</div>

1. **Attested Ingestion & Redaction (`F01`–`F02`)** — Register workspaces and products, attest source permissions before upload, preview 20 redacted rows, map CSV columns, deduplicate by external ID or context fingerprint, and export safe row-level error reports.
2. **Local ML & Shared Taxonomy (`F04`–`F05`)** — A durable worker scores multi-label intent, 5-class sentiment, 384-dimensional embeddings, pooled K-means candidate clusters (preserving an explicit `-1` outlier bucket), and shared taxonomy assignments. Owners can rename, merge, or override labels.
3. **Immutable Versioned Snapshots (`ADR-013`–`014`)** — Ready model runs atomically freeze eligible review revisions, taxonomy dictionaries, and materialized counts so multi-label joins never inflate denominators and older versions stay auditable.
4. **Fair Comparison & Trend Signals (`F06`–`F08`)** — Compare aligned product cohorts with percentage-point gaps and 95% Wilson intervals, inspect weekly calendars with partial/missing weeks clearly flagged, and screen volume-gated weekly spikes (`MAD ≥ 2.5`).
5. **Decision Briefs & RICE (`F07`, `F12`)** — Convert insights into structured opportunity briefs, pin supporting review excerpts and saved metrics, record manual RICE estimates with optimistic locking, and export formula-safe CSV or escaped Markdown briefs.
6. **Scoped Copilot & Roadmap (`F09`–`F10`, `F12`)** — Ask scoped evidence questions backed by hybrid BM25 + pgvector cosine retrieval (Reciprocal Rank Fusion), place reviewed briefs onto a human-owned `Now / Next / Later / Not planned` board, or trigger an asynchronous workspace/dataset purge.

---

## Visual Product Tour

> **Watch it in action:** [Captioned 3m 37s walkthrough video (`ProductPulse.mp4`)](docs/media/ProductPulse.mp4) · [Portfolio Case Study](docs/portfolio.md) · [Sample Exported Brief (`sample-brief.md`)](docs/media/sample-brief.md)

### 1. Snapshot Overview & Aligned Product Comparison

All analytical views share a synchronized filter bar and immutable snapshot selector. The **Overview** tracks eligible reviews, analysis coverage, sentiment distribution (keeping `Unknown` explicit), and leading weekly topics. **Compare** aligns products over a common period and scope, exposing exclusions (`74 excluded`, `82 excluded`) alongside `x / n` rates, Wilson intervals, and percentage-point gaps.

| Overview Dashboard | Aligned Product Comparison |
| :---: | :---: |
| <img src="docs/media/overview.png" alt="Overview of a fictional feedback snapshot showing 1,120 eligible reviews, sentiment bar, and weekly trend cards" width="100%" /> | <img src="docs/media/comparison.png" alt="Aligned comparison between Demo Grocery A and Demo Grocery B showing x/n rates, Wilson intervals, and percentage-point gaps" width="100%" /> |

### 2. Multilingual Evidence Drawer & Human Taxonomy Corrections

The **Feedback** explorer supports server-side search, cursor pagination, and full source lineage (CSV row number, dataset manifest, revision UUID, and model run). Multilingual examples in English, Hindi, and Hinglish preserve negation and code-switching. Owners can publish topic corrections or merges as a new immutable version without altering historical snapshots.

<div align="center">
  <img src="docs/media/evidence.png" alt="Feedback explorer and evidence drawer showing Hinglish review text, source provenance, and topic correction controls" width="92%" />
</div>

### 3. Decision Briefs, Editable RICE & Exportable Artifacts

Inside **Opportunities**, PMs author problem statements, open questions, and rationales; pin specific reviews and snapshot metrics; and input manual RICE parameters (`Reach`, `Impact`, `Confidence`, `Effort`) in a unified period. Missing inputs keep the brief unscored rather than fabricating numbers. Reviewed briefs export cleanly to Markdown and formula-neutralized CSV.

| Editable RICE & Brief Form | Evidence Pins & Redacted Exports |
| :---: | :---: |
| <img src="docs/media/rice.png" alt="Opportunity brief form with human-entered RICE inputs and decision status" width="100%" /> | <img src="docs/media/brief.png" alt="Pinned review and metric evidence with Markdown and CSV export actions" width="100%" /> |

### 4. Scoped Copilot & Human-Controlled Roadmap

The **Copilot** answers predefined quantitative prompts using deterministic metric functions and retrieves redacted review snippets via hybrid BM25 + dense vector search—strictly scoped to the active workspace, product filter, and date window. The **Roadmap** tracks reviewed briefs across `Unplaced / Now / Next / Later / Not planned` with explicit hypotheses, review dates, and versioned placement history.

| Deterministic Evidence Copilot | Human-Owned Roadmap Board |
| :---: | :---: |
| <img src="docs/media/copilot.png" alt="Scoped Copilot returning deterministic refund rate metric and retrieved Hinglish review citation" width="100%" /> | <img src="docs/media/roadmap.png" alt="Roadmap board showing placed opportunity with review date and hypothesis" width="100%" /> |

---

## Architecture & Guardrails

<div align="center">
  <img src="docs/media/architecture-infographic.png" alt="ProductPulse M6 Multi-Process Loopback Architecture and Security Controls" width="100%" />
</div>

### Technology Stack

| Layer | Implementation | Notes |
|---|---|---|
| **Web Frontend** | Next.js `16.5.3` (App Router), React `19.3.1`, TypeScript `5.9`, Tailwind CSS `v4` | Loopback `/api/v1` proxy with host & origin enforcement (`127.0.0.1:3000`) |
| **API Service** | Python `3.12`, FastAPI `0.6.0`, Pydantic, SQLAlchemy `2`, Alembic | Least-privilege `pulse_api` DB role, OpenAPI `/docs`, `/health/ready` |
| **Database & Vector** | PostgreSQL `17` + `pgvector 0.8.1`, GIN full-text search | Workspace Row-Level Security (RLS) and composite `(workspace_id, id)` FKs |
| **Durable Queue & Worker** | PostgreSQL `SKIP LOCKED` queue + separate Python worker (`127.0.0.1:8001`) | Leased jobs with heartbeats, idempotent stages, bounded retries, cascade purge |
| **Local ML & Retrieval** | `productpulse-ml` (`baseline.npz` TF-IDF + OvR LR), optional quantized `MiniLM-L12-v2` ONNX | 384-d embeddings; BM25 + pgvector cosine RRF (`k=60`); `lexical` container fallback |
| **Quality & Security** | `pytest`, `ruff`, `biome`, `tsc`, `vitest`, Playwright, `pip-audit`, `npm audit`, `detect-secrets` | Ephemeral launcher bearer token; optional RS256 JWT validation for standalone API |

<details>
<summary><strong>Deep dive: Import → Analysis → Snapshot Publication flow (Mermaid)</strong></summary>

```mermaid
flowchart LR
    U["Browser (127.0.0.1:3000)"] --> W["Next.js Web + /api/v1 Proxy"]
    W -->|"Ephemeral Token + Origin Check"| A["FastAPI API (127.0.0.1:8000)"]
    A -->|"RLS + Scoped Queries"| DB[("PostgreSQL 17 + pgvector")]
    A -->|"Transactional Job Enqueue"| Q[("SKIP LOCKED Queue")]
    Q -->|"Lease + Heartbeat"| J["ML Worker (127.0.0.1:8001)"]
    J -->|"Intent / Sentiment / Vectors / Clusters"| M["Local ML (MiniLM ONNX or TF-IDF)"]
    J -->|"Atomic Snapshot Publication Trigger"| DB
    A -->|"Hybrid BM25 + Cosine RRF & Metrics"| R["Copilot / Analytics / Exports"]
```

</details>

---

## Quick Start

### Prerequisites

* **Container demo:** Docker Desktop (or Docker Engine + Compose v2) with Linux containers.
* **Source development:** Node `24.15.0` (with `npm`), `uv 0.12.18` (manages CPython `3.12.14`), GNU Make, and Docker Compose v2.
* **Windows users:** Replace `make` with `mingw32-make`, `cp` with `Copy-Item`, and `npx` with `npx.cmd` where needed.

> [!CAUTION]
> Copy `.env.example` to `.env` **only once on a fresh checkout** (keep your existing `.env` on upgrades). Never expose these loopback ports to a network or import real/sensitive customer data.

### Option A · Containerized Local Demo (Fastest)

Runs a self-contained production web build, API, worker, migration container, and isolated `pgvector` volume using the offline lexical encoder:

```sh
cp .env.example .env
docker compose -f compose.release.yaml build migrate
docker compose -f compose.release.yaml up -d --wait
```

Open **[http://127.0.0.1:3000](http://127.0.0.1:3000)** and choose **Explore read-only demo**, or create a fresh workspace and follow the [walkthrough script](docs/demo_script.md) to import the bundled synthetic CSV.

When finished, stop the release stack before starting the development servers:

```sh
docker compose -f compose.release.yaml down
```

### Option B · Local Development Stack

```sh
cp .env.example .env          # On Windows PowerShell: Copy-Item .env.example .env
make setup                    # Syncs uv Python deps, npm deps, and starts PostgreSQL (:55432)
make migrate                  # Runs Alembic migrations and configures roles + RLS
make seed-demo                # Generates the deterministic synthetic quick-commerce fixture
# Optional: make model-cache  # Downloads & verifies pinned multilingual MiniLM ONNX weights
make dev                      # Starts API (:8000), Worker (:8001), and Next.js (:3000)
```

* **Web App:** [http://127.0.0.1:3000](http://127.0.0.1:3000) *(use this exact loopback host)*
* **API Docs & Health:** [OpenAPI Docs](http://127.0.0.1:8000/docs) · [Liveness](http://127.0.0.1:8000/health/live) · [DB Readiness](http://127.0.0.1:8000/health/ready)
* **Worker Liveness:** [http://127.0.0.1:8001/health/live](http://127.0.0.1:8001/health/live)

Press `Ctrl+C` to stop foreground processes, and `docker compose down` to stop Postgres while keeping its volume.

---

## ML, Evaluations & Measured Performance

ProductPulse publishes its measured limitations alongside its benchmarks—nothing is validated on real customer data yet.

### Offline ML & Signal Evaluation

| Benchmark | Scope & Dataset | Measured Result | Reference |
|---|---|---|---|
| **Intent / Sentiment / Topics** | 50 authored English/Hindi/Hinglish examples (`30/10/10` split in `annotations_v1.csv`) | Test macro F1: `0.433` intent, `0.553` sentiment (`0.092` majority), `1.000` grocery-v1 rules | [`docs/evaluation_report.md`](docs/evaluation_report.md) · [`docs/model_card.md`](docs/model_card.md) |
| **Hybrid Retrieval** | 50 known-item queries (`retrieval_v1.tsv`) | BM25 Recall@10 `0.98` (MRR `0.960`); BM25 + MiniLM Recall@10 `1.00` (MRR `0.947`) | [`evals/results/retrieval_v1.json`](evals/results/retrieval_v1.json) |
| **Copilot Contract** | 15 fixed adversarial & scope checks | `7/7` citation, `2/2` numeric, and `6/6` unsupported-route abstention checks passed | [`evals/results/answers_v1.json`](evals/results/answers_v1.json) |
| **Weekly Spike Detector** | Seeded synthetic simulations (`+18 pp` over `10%` base) | `186/200` spikes caught (`93%` recall), `12/200` null false alarms (`6%`), `0` on low-vol/missing | [`evals/results/signals_v1.json`](evals/results/signals_v1.json) |

### Local Load & Recovery Probe

Measured on Windows (AMD Ryzen 7 7840HS, host API/worker with cached CPU MiniLM + Docker PostgreSQL 17), cycling the seven distinct templates of the synthetic fixture ([`docs/release.md`](docs/release.md), [`evals/results/load_v1.json`](evals/results/load_v1.json)):

| Workload | 1,000 Records | 10,000 Records |
|---|---:|---:|
| **Preview → Analysis Ready** | `9.69 s` (`103.17/s`) | `70.63 s` (`141.59/s`) |
| **Sampled Worker Tree RSS** | `543.2 MiB` | `564.2 MiB` |
| **Warm Route p95 (5 core views)** | `40.30 – 123.77 ms` | `72.81 – 293.93 ms` |
| **4 Concurrent Readers p95** | `134.47 ms` (`50.56/s`) | `709.73 ms` (`7.90/s`) |
| **Backup & Restore Parity** | `0.591 s` dump / `0.954 s` restore across 6 tables, RLS & 384-d vectors | — |

> [!WARNING]
> **Pending Human Validation (`PP-027`).** Because repeated synthetic templates reduce CPU variance and authored splits are small, these measurements do not establish real-world model accuracy or production scale. Five consented human usability sessions remain open in [`docs/validation.md`](docs/validation.md).

---

## Verification & Maintenance Commands

Stop foreground dev servers before running tests (keep the Postgres container running). Tests spin up and drop isolated disposable databases automatically.

```sh
# 1. Lint, format, typecheck, Python pytest (23 tests), and Vitest
make test

# 2. Install Playwright Chromium (once) and run production build + E2E smoke tests
cd apps/web && npx playwright install chromium && cd ../..
make smoke

# 3. Verify synthetic fixtures were not mutated
git diff --exit-code -- data

# 4. Run ML, retrieval, signal, security audit, queue health, and load checks
make evaluate
make evaluate-test
make evaluate-retrieval
make evaluate-signals
make audit
make ops
make release-probe
```

---

## Repository Layout

```text
productpulse/
├── apps/web/                 # Next.js 16.5 App Router UI, /api/v1 loopback proxy, Vitest & Playwright tests
├── services/api/             # FastAPI v0.6.0 service, domain metrics/retrieval/detector, Alembic migrations, pytest
├── services/worker/          # Durable SKIP LOCKED worker, ML stage runner, cascade purge jobs
├── ml/                       # Shared `productpulse_ml` package, portable baseline.npz, MiniLM cache script
├── data/                     # Deterministic synthetic CSV, annotations_v1.csv, and SHA-256 manifests
├── evals/                    # Retrieval/signal/load evaluation scripts and recorded JSON outputs
├── infra/                    # Dev/smoke launcher (`dev.py`), migrator, ops probe, release load/restore probe, secret audit
└── docs/                     # Master plan, ADRs, checkpoints, handoffs, model card, evaluations & media assets
```

---

## Documentation Map

| Document | Purpose |
|---|---|
| **[M6 Handoff](docs/M6_HANDOFF.md)** | Current status, container fallback guide, recheck commands, and agent handoff prompt |
| **[Master Project Plan](docs/PRODUCTPULSE_MASTER_PLAN.md)** | Full specification covering product thesis, data contracts, schema, ML, analytics, and milestones |
| **[Architecture Decisions (ADRs)](docs/adr/README.md)** | `ADR-001` through `ADR-019` documenting trade-offs across auth, RLS, snapshots, retrieval, and release |
| **[Portfolio Case Study](docs/portfolio.md)** | End-to-end walkthrough of a fictional refund-tracking decision with counterexamples |
| **[Release & Security Report](docs/release.md)** | Load timings, `pg_dump`/`pg_restore` drill, threat model, and rollback procedures |
| **[Model Card](docs/model_card.md)** & **[Evaluations](docs/evaluation_report.md)** | Training setup, lexical vs. MiniLM encoder pins, failure cases, and measured limits |
| **[Permission Register](docs/data_register.md)** & **[Methodology](docs/methodology.md)** | Synthetic-only governance gate, source manifest schema, and labeling protocol |
| **[Usability Protocol](docs/validation.md)** & **[Checkpoint Log](docs/checkpoint.md)** | Matched usability task design (`PP-027`) and milestone-by-milestone changelog (`M0`–`M6`) |
