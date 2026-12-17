# ProductPulse — Master Project Plan
**Version:** 1.0 | **Prepared:** 17 December 2026 | **Status:** Proposed implementation specification  
**Owner:** Project builder | **Initial vertical:** Indian quick commerce | **Product type:** General-purpose feedback-to-decision intelligence platform

> **Mission:** Turn fragmented customer feedback into traceable product decisions, not just summaries.
>
> **Codex instruction:** Treat this file as the project specification. Implement in milestone order, preserve the data provenance and security rules, and record decisions in ADRs. Do not fabricate datasets, evaluations, user research, or working integrations. Ask before changing a material product decision or incurring paid API costs.

## 0. How to use this document

- Sections 1–5 establish product strategy and scope.
- Sections 6–13 define data, system, ML, RAG, storage, APIs and interface contracts.
- Sections 14–19 establish evaluation, testing, deployment, roadmap and portfolio deliverables.
- Section 20 contains research references.
- Section 21 is the initial Codex prompt and implementation checklist.

### Evidence legend

| Mark | Meaning |
|---|---|
| **[V]** | Verified from a cited public source; usually a vendor's documented capability, not an independently benchmarked claim. |
| **[H]** | Hypothesis that must be tested with users or data. |
| **[D]** | Proposed product/engineering decision; changeable through an ADR. |
| **[T]** | Proposed target or threshold; not an achieved result. |
| **[S]** | Synthetic illustrative example; not an observation about a real company. |
| **[U]** | Unknown or unresolved; do not assume it is true. |

No real quick-commerce review dataset has been obtained, no customers interviewed, no model trained, and no evaluation or deployment completed as part of this planning document. Vendor documentation was consulted on the preparation date. Pricing, feature entitlements and app identifiers must be rechecked if they become relevant.

## 1. Product brief and PRD

### 1.1 Problem and jobs to be done

**[H]** Small consumer-product teams can access qualitative feedback but struggle to consistently translate large volumes of it into product decisions. Common workflow failures to validate: manual categorization, duplicated feedback, changing taxonomy, inconsistent metrics across competitors, weak traceability between an insight and its source, and difficulty prioritizing problems with limited resources.

When preparing a sprint or reviewing a product release, a PM wants to discover and verify recurring customer pain points, compare them with alternatives, and create a decision brief using traceable evidence rather than anecdotes.

When reviewing an incident, a CX lead wants to identify a rising issue and determine which customer journey or product version needs investigation.

When entering a new market, a founder wants to understand which customer needs appear underserved in a comparable sample of feedback, without mistaking review mentions for population-level demand.

### 1.2 Product thesis

**[D]** Start with independent PMs, analysts and early-stage consumer startups that can import authorized review or feedback exports. Win on the speed and transparency of one workflow:

1. Import a documented corpus.
2. Discover and validate multi-label friction points.
3. Compare their normalized prevalence across products and periods.
4. Pin relevant evidence and identify what remains uncertain.
5. Convert an opportunity into a human-reviewed brief, RICE score and roadmap decision.
6. Export the decision and cite the exact dataset snapshot.

**Not a chatbot-first app.** The core workflow must work without a paid LLM. AI assists with language understanding; deterministic computation supplies metrics; humans own decisions.

### 1.3 Personas (hypothetical, not research findings)

| Persona | Context / jobs | Pain and workaround | Buying/use trigger | Success criterion |
|---|---|---|---|---|
| Primary: Associate PM / product analyst | Weekly insight review; competitor scan; prepare backlog | CSVs, manual labels, spreadsheets and AI copy-paste | Release planning or a new product brief | Can independently build a cited opportunity brief |
| Secondary: Startup founder | Assess product-market problems and prioritize scarce resources | Reads selected reviews and relies on anecdotes | New market, poor retention or limited engineering bandwidth | Can distinguish evidence, assumptions and next validation steps |
| Secondary: CX lead | Monitor recurring complaints and send reliable escalation summaries | Support labels and reactive summaries | Sudden complaint spike | Can inspect trend, sample size and supporting feedback |
| Future: Research operations lead | Maintain consistent taxonomy and shared evidence | Research silos, inconsistent tags | Increasing cross-team review volume | Reproducible taxonomy and analysis snapshots |

**Discovery plan [T]:** 5–8 interviews before expanding scope; at least 3 participants with PM/analyst/founder workflow experience. Ask them to walk through their current process with a non-sensitive example. Avoid pitching first. Document actual tools, workload, frequency, mistakes, decision ownership, data permissions, and willingness to try a CSV workflow. Run usability tasks with consent; distinguish convenience sample from representative research.

### 1.4 Goals and non-goals

| Goal | Proposed outcome / MVP proof |
|---|---|
| Reduce insight discovery effort | [T] Median task completion time at least 30% faster than a manual CSV baseline for matched tasks; report sample size and limitations. |
| Make decisions auditable | [T] Every saved opportunity has >=1 valid evidence item or explicit 'no supporting evidence'; all quantitative claims trace to computed results and filters. |
| Show traditional ML and modern NLP competence | [T] Compare ML baselines and advanced candidates on held-out human labels, not just demo examples. |
| Demonstrate product judgment | [T] Users can edit assumptions, reject AI proposals, and export a decision brief. |
| Provide reliable general-purpose workflow | [T] Import and process a second non-quick-commerce dataset or synthetic fixture without code changes. |

**Non-goals:** billing, enterprise CRM integrations, real-time web crawling, automated store replies, automated feature implementation, inferring customer demographics or business revenue from reviews, unrestricted agent actions, a full project-management suite, training a foundation model, claiming causal explanations from observational review data. No competitor covert collection or scraping bypass.

### 1.5 Metrics and analytics

North-star candidate: **weekly evidence-backed decisions reviewed by a PM** (distinct opportunity records marked reviewed within a week, with valid evidence links and an explicit decision). During a student pilot report actual counts, not vanity growth projections.

| Metric | Definition | Instrumentation |
|---|---|---|
| Activation | Workspace with valid import + first opened topic + first evidence pin / created workspaces | import_completed, topic_opened, evidence_pinned |
| Time to first insight | Time from import accepted to first valid evidence pin | Server UTC event times; separate processing and interaction durations |
| Task success | Completion of predefined import → topic → decision task without moderator help | Usability observation |
| Insight acceptance | Reviewed AI-proposed insights retained or accepted / all reviewed proposals | insight_reviewed decision enums; avoid counting unreviewed |
| Evidence coverage | Reviewed opportunities with at least one accessible evidence item / reviewed opportunities | DB query |
| Citation validity | Supported, accessible citations / all evaluated citations | Offline evaluator + audit |
| Returning use | Activated workspace returning in next 7-day window | Aggregate events, no raw review content |
| Guardrails | Import failure rate, topic correction rate, cost per 1k reviews, API errors and latency | Server metrics and job logs |

Track no raw review text in analytics. Baseline metrics before claiming improvements. No MAU, ARR, retention impact, or production scale claims without observations.

## 2. Competitive research

### 2.1 Verified competitor landscape

Sources are official product/help pages; coverage means the selected source documents the capability, not that an entire product was tested. “Not verified” must never be presented as “does not exist”.

| Competitor | Documented capability [V] | Product implication [D] |
|---|---|---|
| Productboard | AI extracts ideas from feedback, discovers topics/themes and links evidence to feature ideas [R1]. | Feedback-to-feature traceability already exists. Compete on a focused workflow, not generic feature linking. |
| Enterpret | Feedback taxonomy with adaptive classification and correction; agent, charts, automation and account-related context via knowledge graph [R2–R3]. | Strong direct competitor. Editable taxonomy and agents are baseline capabilities, not novel claims. |
| Dovetail | Unifies qualitative CX sources, uses AI thematic/sentiment analysis, alerts and source-grounded answers [R4]. | Evidence-linked answers and theme discovery already exist. Focus on quantification and reproducibility. |
| Canny | RICE-based internal roadmap scoring and configurable prioritization factors including business attributes [R5]. | Editable RICE is not novel; ensure evidence and planning assumptions are separated. |
| Pendo Listen | Central feedback, AI/rule-assisted trends, validation and roadmap planning with broader product data context [R6]. | We will not replicate a full product analytics suite; public feedback alone is a narrower evidence source. |
| Appbot | Tracks own/competitor app reviews with sentiment, topics and emotion analysis [R7]. | Closest competitor for review benchmarking. Comparison dashboards alone are insufficient. |
| AppFollow | AI-generated app-specific review topics and broader categories [R8]. | Dynamic themes are already available; test cross-product taxonomy normalization specifically. |

### 2.2 Capability matrix (documented in sources above)

| Capability | Productboard | Enterpret | Dovetail | Canny | Pendo | Appbot | AppFollow | ProductPulse (planned) |
|---|---|---|---|---|---|---|---|---|
| Feedback categorization/themes | Yes | Yes | Yes | NV | Yes | Yes | Yes | P0 |
| Sentiment analysis | NV | NV | Yes | NV | NV | Yes | NV | P0 |
| Comparative app review tracking | NV | NV | NV | NV | NV | Yes | NV | P0, authorized data |
| Evidence linking / cited answers | Yes | Yes | Yes | NV | NV | NV | NV | P0 links; P1 Q&A |
| Prioritization / roadmap | Yes | NV | NV | Yes | Yes | NV | NV | P0 editable scoring, P1 workflow |
| Cross-app sample comparability controls | NV | NV | NV | NV | NV | NV | NV | P0 |
| Visible ML model/baseline evaluation inside portfolio | NV | NV | NV | NV | NV | NV | NV | P0 evaluation report |

NV = not verified in consulted pages. Do not market these as gaps until a deeper hands-on trial and updated feature verification. No claims about cheapest price, exclusive feature, or market share.

### 2.3 Differentiation hypotheses and validation

| Hypothesis | Concrete implementation | Validation |
|---|---|---|
| [H] Teams want fairer competitor comparisons | Same date/territory/channel filters; review-level denominator; shared topic dictionary; comparability warnings and uncertainty intervals | Give users two comparisons of mismatched samples; test correct interpretation |
| [H] Evidence-to-decision workflow is more useful than standalone themes | Pinnable review snippets, immutable metric snapshot, unanswered research questions and human-editable RICE | Compare decision brief task versus spreadsheet and standalone chat baseline |
| [H] Indian users benefit from Hindi/Hinglish understanding | Multilingual embedding/classification benchmarking with per-language metrics and editable labels | Evaluate actual consented, permitted or licensed examples; report sparse categories |
| [H] Transparency is valuable for technical/product teams | Model and taxonomy version, explanations, outlier bucket, corrections and evaluation report | Ask users whether version and audit trail affect trust and willingness to reuse |

Positioning statement [D]: **For lean consumer product teams, ProductPulse is a feedback intelligence workbench that assembles a comparable corpus, discovers issues and turns verified evidence into reviewable product decisions.** It is a portfolio-scale proof, not an assertion of superiority over mature competitors.

### 2.4 Initial case study: Indian quick commerce

Candidate comparison set [D]: Blinkit, Zepto, Swiggy Instamart and BigBasket/bbnow. Swiggy has documented a standalone Instamart app alongside its unified experience [R9]; do not treat all Swiggy app reviews as Instamart reviews. Confirm actual app/store IDs, coverage and permitted access before importing.

| Candidate journey dimension | Example initial tags [D] |
|---|---|
| Discovery | search relevance, categories, stock availability |
| Basket & checkout | fees, offers, payment failure, address validation |
| Fulfilment | delayed delivery, cancellation, missing/wrong item |
| Product quality | freshness, damaged packaging, expiry |
| Resolution | refund delay, support accessibility, resolution quality |
| Experience | app crash, login, misleading ETA, accessibility |

Shared taxonomy is a starting hypothesis; real clusters may contradict it. BigBasket's broader services and a unified Swiggy app introduce scope ambiguity. Mark feedback service_scope = quick_commerce / other / unknown. Include only confirmed matching scope in primary comparison; show excluded counts and sensitivity analysis.

**Case-study questions:** Which friction themes appear most often within each aligned review sample? Which issues are changing within a comparable time period? Which apparent competitor gaps have enough supporting evidence to investigate? What next experiment would a PM run? Do not infer market share, order-level defect rates, satisfaction of all users, or a causal ranking.

## 3. Product scope, releases and priorities

P0 = required MVP; P1 = after P0 gates; P2 = future. If 21 days is insufficient, ship a narrower truthful MVP, not half-built modules.

| ID | Module | Priority | MVP scope and acceptance |
|---|---|---|---|
| F01 | Workspace and products | P0 | Create workspace, products, source metadata; authorization test across workspaces passes. |
| F02 | CSV ingestion | P0 | Mapping preview, validation, provenance attestation, duplicate detection, result report, resumable job; same input is idempotent. |
| F03 | Overview and explorer | P0 | Filters, metrics, pagination, review detail, exact source linkage; counts reconcile against SQL fixtures. |
| F04 | ML processing | P0 | Multi-label intent + sentiment + embeddings + topic assignment or unknown; versioned and measurable. |
| F05 | Topic discovery | P0 | Shared taxonomy, topic detail, example evidence, rename/merge with audit; uncertain and noise buckets visible. |
| F06 | Competitor comparison | P0 | Aligned filters, rate and numerator/denominator, exclusions and small sample warnings; no unsupported rank. |
| F07 | Evidence and prioritization | P0 | Save opportunity, pin evidence, edit RICE inputs, store snapshot; export brief with source IDs and caveats. |
| F08 | Trend intelligence | P0 descriptive; P1 alerts | Weekly counts/rates for comparable data; P1 detector evaluated on labeled or injected events. |
| F09 | AI copilot | P1 | Retrieval-grounded Q&A with citations, computed metrics, abstention and evaluation; no hallucinated numbers. |
| F10 | Roadmap | P1 | Now/Next/Later, review status, owner/decision notes and hypothesis/success metric; no autonomous publishing. |
| F11 | Connectors and collaboration | P2 | Authorized app-store imports, RBAC extension, scheduled sync and notifications. |
| F12 | Exports / privacy | P0 | Export permitted redacted briefs; delete corpus and invalidate derived data; clear synthetic labels. |

## 4. Functional specifications and user stories

### F01: onboarding and workspace

- As a PM, I can create a workspace and select a primary product plus comparison products; a product is any application/service, not quick-commerce-specific.
- Guided demo opens a read-only synthetic workspace; explicit banner across all routes and exports.
- Authenticated users create private workspaces. Owner can edit/delete; member read access is minimum viable if invitations are deferred. Demo must not expose private content.
- Product metadata: name, vertical, description, optional service identifier, source IDs; no hardcoded company-specific UI or logo copying.

### F02: ingestion and mapping

Upload CSV (UTF-8, configurable maximum 20 MB / 50k rows per file [T]); specify dataset source, license/access basis, geography basis, date window, source channel and product mapping. Preview first 20 redacted rows; required text, product and received or published date; allow date unknown but exclude from date comparisons. Ratings optional, range 1–5. Show rejected rows with row numbers and reasons; do not echo sensitive unredacted data. Commit valid rows on explicit confirmation. Provide downloadable safe error report and counts for seen, inserted, updated, duplicate and rejected rows. Disable import if permission not attested. Process ML async. Empty, corrupted, invalid or duplicated files must not crash or silently distort totals.

### F03: overview and feedback explorer

Filters shared across Overview, Topics, Compare and Explorer: dates, products, channel, service scope, language, rating where known, intent, sentiment, dataset/snapshot. KPIs: count of deduplicated eligible feedback, analyzed coverage, sentiment distribution (unknown shown separately), top topic mentions, issue trends. Drill-down takes same filters to explorer. Explorer uses server-side search/filter/sort and stable pagination, redacted snippets, source provenance, model confidence/unknown, corrections and pin action. Empty state suggests import or relaxing filters. Ratings and inferred sentiment are different metrics.

### F04/F05: model and taxonomy workflow

A review can mention multiple issues, both praise and complaints, or none. Display prediction versions, confidence only when calibrated, unassigned status and original evidence. Topic page shows shared label, description, count/rate, products, trend, diverse representative reviews, counterexamples and outliers. Show separate cluster discovery and validated taxonomy. Human actions rename, merge, split via manual reassignment (P1 automated split), or correct assignments. A merge creates a new taxonomy version; prior saved metrics remain tied to the old version. Corrections do not silently retrain or alter historical snapshots.

### F06: competitor intelligence

Select two or more products, comparable dataset sources, window, locale, scope and taxonomy version. Same topic vocabulary across products. Table cells show x/n, %, interval where appropriate and warnings. Cells drill to qualifying review records. Show coverage and source mix for each product. Default rate differences in percentage points, not raw count comparisons. Disable direct comparisons if essential scope or period is missing; if samples unbalanced display warning, not automatic reweighting unless a documented method is supplied. “Opportunity candidate” is a prompt for investigation, not proven market demand.

### F07: opportunity workbench

User creates opportunity manually or from a topic. Required fields: title, problem statement, affected journey, evidence snapshot, proposed action, remaining unknowns, decision status. Pin review snippets and metric cards; each references a versioned analysis result. Human enters RICE reach, period, impact, confidence, effort and rationale; leave unknown inputs blank. Review, defer, reject or accept, with decision notes. Export Markdown/CSV decision brief with provenance, assumptions, citations, caveats and timestamp. A copied source snippet must remain redacted and subject to export rights.

### F08: trends

Select date bin weekly by default, compare rates and counts; show partial bins clearly and missing windows as missing instead of zero. Alert eligibility requires minimum volume and consistent collector coverage, then annotate statistical heuristic and review status. Show “investigate” not “incident confirmed”. User can dismiss/confirm; collect labels for future evaluation.

### F09: copilot (P1)

Ask a natural-language question under explicit workspace/product/date filters. For exact counts/rates, call restricted aggregate functions; for qualitative questions retrieve relevant reviews. Respond with concise answer, source citations, scope, sample caveat, and uncertainty. Clicking a citation opens accessible feedback/metric. Never browse unrelated tenants or automatically run arbitrary SQL or tools. If evidence insufficient, say so and suggest what data is needed. If provider unavailable, show deterministic evidence search and disabled generation state.

### F10: roadmap (P1)

Now / Next / Later / Not planned as an editable board of reviewed opportunities; user controls moves. A proposal may include hypothesis, anticipated outcome and metrics to measure after launch; never invent achieved impact. Keep history, decision owner and review date. No automatic publishing.

## 5. Core user flows and information hierarchy

```mermaid
flowchart TD
    A[Open app] --> B{Try demo or sign in}
    B -->|Demo| C[Read-only synthetic workspace]
    B -->|Sign in| D[Create workspace and products]
    D --> E[Select permitted CSV and map columns]
    E --> F{Validate data + attestation}
    F -->|Errors| E
    F -->|Pass| G[Ingest + asynchronous analysis]
    G --> H[Overview]
    C --> H
    H --> I[Inspect topic and individual evidence]
    I --> J[Compare products or time windows]
    J --> K[Pin evidence and create opportunity]
    K --> L[Enter assumptions + RICE]
    L --> M[Review decision]
    M --> N[Export brief or roadmap]
```

Demo uses seeded examples and permits temporary local exploration only; no mutations to shared workspace.
- **Analyst flow:** Import → verify coverage → review cluster → correct label → compare → evidence pin → reviewed decision.
- **Founder flow:** Select products → aligned sample comparison → inspect differences and caveats → create opportunity → record testable business hypothesis.
- **CX flow:** Trend spike → drill to period → sample supporting and contradictory reviews → mark investigation → export.
- **Failure flow:** Validation errors → row-level diagnostics → correct file; processing error → retry only failed stages with no duplicates; no LLM → continue core workflow.
- **Deletion flow:** Owner confirms scope → background purge → confirmations → invalidated prior evidence references shown as removed (no content).

## 6. Data acquisition, governance and case-study design

### 6.1 Permission gate (before collection)

**[V]** Google's official reviews API is permissioned for a developer's production apps [R10–R11]; Apple's App Store Connect reviews API is for your app and requires organization-authorized credentials [R12–R13]. Neither is a blanket entitlement to competitor reviews. Public visibility does not imply permission for bulk collection, storage, training, redistribution or external LLM processing. Google's terms restrict automated access contrary to machine-readable instructions [R14]. India's DPDP framework and phased rules are relevant [R15]; check applicable commencement, obligations, and legal basis before processing personal data. This plan is not legal advice.

For each source record exact scope, terms/license/version, permitted uses (analysis, training, external processing, display, export), retention, attribution, permission contact and deletion process. Do not collect while rights are uncertain.

| Route | Status | Implementation |
|---|---|---|
| User-owned CSV/export | Preferred P0 | Owner attests authority; scrub identifiable data; record provenance. |
| Explicitly licensed dataset | P0 alternative | Verify dataset license AND upstream collection rights. Code license alone does not establish data rights. |
| Consent-based feedback | P0 alternative | Volunteers respond with informed consent and opt-out; no account/payment details; label convenience sample. |
| Authorized Google/Apple developer API | P2 | Only for granted apps; respect scopes, quotas and provider-specific time windows. |
| Public website/store scraping | Not approved | No automated collection or circumvention. Obtain source permission and review terms first. |
| Synthetic corpus | Guaranteed P0 fallback | Generate fictional examples with known labels, synthetic product names and injected patterns. |

**[T]** Aim for 1,000–3,000 permitted records across at least 2 products, ideally 5,000 per app / 20,000 total if access allows. These are targets, not available volumes. If permission or coverage is unavailable by day 2, use synthetic fictional brands plus a second licensed/consented dataset if feasible. Do not mix synthetic and real results. Real competitive conclusions remain unvalidated.

Dataset lead [U]: academic app-review corpus sealuzh/user_quality [R16]; check current license, provenance, language, dates and suitability. Not pre-cleared. Store manifests and reproducible import procedures rather than redistribute raw data without authorization.

### 6.2 Data contract

```csv
external_id,product,channel,published_at,text,rating,language,locale,service_scope,app_version,source_url
syn-0001,Demo Grocery A,synthetic,2026-11-01T09:00:00Z,"Order was late; refund still pending",2,en,IN,quick_commerce,1.0,
syn-0002,Demo Grocery B,synthetic,2026-11-02T09:00:00Z,"Checkout worked but packing could improve",4,en,IN,quick_commerce,1.2,
```

Rows are fictional [S]. Required text and product mapping, provenance at import level. Dates/channel/external_id/rating/locale/version may be missing: indicate unknown. Rating 1–5. Reject empty/oversized text. Store UTC; use workspace timezone (Asia/Kolkata default) for day/weekly grouping. Never infer territory from language.

Manifest example [S]:
```yaml
name: synthetic_quick_commerce_v1
kind: synthetic
provider: ProductPulse fixture generator
license_or_permission: internal fictional fixture
source_url: null
collection_method: seeded_generator
collected_at: ISO-8601
coverage_start: ISO-8601
coverage_end: ISO-8601
territory_basis: scenario_metadata
allowed_uses:
  analyze: true
  train: true
  external_processing: true
  display: true
  export: true
retention_days: 90
contains_personal_data: false
checksum_sha256: computed
generator_version: v1
```

For real data flags default false pending review. Separate manifest per source. No proprietary corpus committed to Git.

### 6.3 Preprocessing and lifecycle

1. Enforce type/size/row limits, parse strict UTF-8, normalize Unicode, whitespace and HTML safely; preserve negation, emoji, Hindi and code-switching.
2. Redact likely emails, phones, addresses, order IDs, payment references and usernames before storage, embeddings or API calls. Automated detection is imperfect; sample manually. Store no reviewer identifiers unless necessary/authorized.
3. Deduplicate by source/external ID where present; otherwise use per-product/source canonical hash and timestamp/context. Do not collapse independent identical short reviews solely on text. Flag near duplicates separately; retain revision history when permitted.
4. Preserve provenance, date/rating/version and synthetic flag; unknowns remain unknown. Track each preprocessing step and rejected counts.
5. Hash original file; delete transient raw upload after commit (within 24h target); retain only permitted redacted corpus. No raw review content in logs/analytics.
6. Detect language including mixed/unknown; validate on labelled English/Hindi/Hinglish examples. Short texts may be ambiguous.
7. Freeze snapshot membership, taxonomy, model run, filters and preprocessing version.
8. Default private corpus retention 90 days [D]; owner can delete corpus. Cascade through embeddings, predictions, snippets, cached answers and derived metrics; invalidate snapshots. Document backup expiry and limits on recalling previously exported files.
9. External providers only when data rights and privacy permit; local models default. Restrict exports to allowed data and redacted evidence.

### 6.4 Sampling and fair comparison

- Align channel, territory, date, sampling method and comparable service scope. Report N per product, analyzed coverage, exclusions, missing fields and source mix. If sample coverage mismatches materially, suppress direct comparison or display conspicuous warnings.
- Reviews are self-selected and affected by moderation, ranking, sampling, service scope and language. They are not representative of all customers or orders.
- Topic prevalence = unique eligible reviews assigned topic / eligible analyzed reviews; multi-label sum can exceed 100%. Never use review frequency as RICE reach or infer orders impacted.
- Synthetic fixture includes multi-intent, mixed language/sentiment, duplicates, missing fields, outliers and known time shifts. Synthetic scores are not real-world performance.
- Keep test labels out of generation/training prompts and split by near-duplicate groups. Use held-out generator configurations for synthetic tests.

## 7. Technical architecture

### 7.1 Stack [D]

| Layer | Proposed choice |
|---|---|
| Frontend | Next.js App Router, TypeScript, Tailwind CSS, accessible shadcn/ui-style components, Recharts |
| API | Python FastAPI, Pydantic, SQLAlchemy 2, Alembic |
| DB | PostgreSQL + pgvector; GIN full-text and optional pg_trgm |
| Jobs | DB-backed durable queue using SKIP LOCKED, lease, heartbeat; separate worker initially |
| ML | scikit-learn, sentence-transformers, PyTorch CPU, UMAP/HDBSCAN; optional BERTopic |
| Auth | Managed OIDC/JWT identity; verify issuer/audience/expiry; dev identity only locally; no public writes |
| LLM | Provider adapter (OpenAI or Gemini after permission/cost check), strict structured output, optional |
| Tests | pytest, Vitest, Playwright; real Postgres/vector CI service |
| Deployment | Docker Compose local; hosted frontend, container API and worker, managed Postgres |
| Observability | Structured job logs, latency/cost counters, evaluation JSON; optional MLflow/Langfuse without raw content |

Pin compatible dependency versions, verify official docs at implementation time, benchmark hardware. CPU-first; avoid Kubernetes, Kafka, microservices and multi-agent orchestration for MVP.

```mermaid
flowchart LR
    U[Browser] --> W[Next.js Web]
    W --> A[FastAPI Auth + API]
    A --> P[(PostgreSQL + pgvector)]
    A --> Q[(Durable DB queue)]
    Q --> J[ML worker]
    J --> P
    A --> R[Restricted retrieval + metrics]
    R --> P
    R --> L[Optional authorized LLM provider]
    J --> M[Local models]
```

Import transaction creates rows and jobs. Worker claims a lease, normalizes/classifies/embeds/assigns topics, records runs and publishes a complete snapshot. Only ready snapshots enter published analytics; show partial failures and coverage. Stage idempotency keys, atomic output/progress commits, bounded retries with backoff, actionable permanent failures. Do not use FastAPI in-process background jobs for durable processing. Core workflow must not depend on LLM.

### 7.2 Repository layout

```text
productpulse/
  README.md
  AGENTS.md
  docs/{PRODUCTPULSE_MASTER_PLAN.md,prd.md,data_register.md,methodology.md,model_card.md,evaluation_report.md,demo_script.md,adr/}
  apps/web/
    app/(marketing)/
    app/(workspace)/w/[workspaceId]/
    components/{layout,charts,filters,evidence,forms}/
    lib/{api,auth,format,schemas}/
    tests/
  services/api/
    app/{main,config,security,db}.py
    app/{routers,domain,models,schemas,repositories,services}/
    migrations/
    tests/
  services/worker/
    worker/{runner,pipeline,stages,job_store}.py
    tests/
  ml/{src,configs,scripts,tests,notebooks}/
  data/{synthetic,manifests,private}/
  evals/{datasets,scripts,results}/
  infra/{docker,compose,ci}/
  .env.example
  Makefile
```

Private data gitignored. Install ML code as shared package; production code not notebook-dependent. Generate TypeScript types from OpenAPI or contract-test handwritten types. README includes setup, seed, evaluation and demo commands.

## 8. Database schema

All tenant tables: UUID PK, workspace_id, created_at/updated_at UTC; composite unique(workspace_id,id) and same-tenant foreign keys; RLS plus explicit scoped repository queries. API checks membership per request and worker uses least-privilege dedicated role. Isolate public demo. Use JSONB for frozen config or structured metadata, not core joins.

| Table | Key fields beyond ID/timestamps/workspace | Constraints and purpose |
|---|---|---|
| users | auth_subject, display_name | unique auth_subject; no app passwords |
| workspaces | name, timezone, is_demo, retention_days | IANA zone, positive retention |
| memberships | user_id, role owner/editor/viewer | unique workspace/user |
| products | name, vertical, service_description, archived_at | unique workspace/name |
| sources | product_id, provider, channel, external_app_ref, permission_manifest, status | permission gate |
| datasets | source_id, checksum, kind real/synthetic, safe_filename, coverage dates, permission_snapshot, sampling_method | unique source/checksum; synthetic isolation |
| import_jobs | dataset_id, state, counts seen/accepted/duplicates/rejected, mapping, error_summary | queued/running/succeeded/partial/failed; reconcile counts |
| feedback | product_id, source_id, external_id nullable, fingerprint, text_redacted, published_at nullable, rating nullable, locale/language/scope/version nullable, source_url, status | unique source/external ID when known, context-aware fingerprint fallback; rating 1..5 |
| feedback_dataset | dataset_id, feedback_id, row_number | unique dataset/feedback; lineage |
| feedback_revisions | feedback_id, revision, redacted_text, fingerprint, metadata | immutable permitted revisions |
| model_runs | task, model_name/version, artifact_hash, config, dataset_snapshot, state, start/end | reproducibility |
| predictions | feedback_revision_id, model_run_id, task, label, score nullable, uncertainty, span_start/end nullable | multi-label; unique revision/run/task/label/span |
| embeddings | feedback_revision_id, model_run_id, vector(384), input_hash | unique revision/run; validate encoder dimensions |
| taxonomy_versions | name, parent_version_id, state draft/published, editor_id | published only for comparison |
| topics | taxonomy_version_id, stable_key, parent_topic_id, name, description | unique version/key |
| topic_assignments | feedback_revision_id, topic_id, model_run_id nullable, origin model/manual, score, span | manual current-view precedence |
| cluster_runs | model_run_id, algorithm_config, state | discovery separate from taxonomy |
| clusters | cluster_run_id, candidate_label, noise_flag | unique run/cluster |
| cluster_members | cluster_id, feedback_revision_id, membership_score | unique cluster/revision |
| snapshots | taxonomy_version_id, filters, model_run_refs, data_digest, state, as_of | immutable ready state; invalidate on deletion |
| snapshot_members | snapshot_id, feedback_revision_id | unique snapshot/revision |
| metric_results | snapshot_id, metric_key, product_id/topic_id/bucket_start nullable, numerator, denominator, value, interval bounds, methodology_version, flags | unique dimension key (NULL-aware) |
| opportunities | snapshot_id, title, problem, proposal, assumptions, open_questions, lifecycle, decision, owner_id, reach/period/impact/confidence/effort/score nullable, rationale | validated RICE fields |
| opportunity_versions | opportunity_id, revision, state_json, editor_id | history; purge retained snippets |
| evidence_links | opportunity_id, feedback_revision_id OR metric_result_id, note, origin | XOR targets; same workspace, snapshot membership |
| roadmap_items | opportunity_id, bucket, position, hypothesis, success_metric, review_date | unique opportunity |
| conversations | actor_id, title, snapshot_id | access control |
| messages | conversation_id, role, text_redacted, state, request_id | retention applies |
| citations | message_id, feedback_revision_id OR metric_result_id, excerpt | XOR targets and access validation |
| jobs | type, payload IDs only, idempotency_key, state, attempt, available_at, lease_until, heartbeat_at, error_code | unique workspace/key, bounded retries |
| audit_events | actor_id, action, target_type, target_id, safe_metadata | append-only safe metadata |
| product_events | actor_id, event_type, entity_id, safe_attributes | aggregate usage, no raw content |

**Indexes:** feedback(workspace_id,product_id,published_at DESC,id); source/status as warranted; GIN FTS over redacted text (test Hindi, simple config, trigram fallback); relationships, snapshot memberships, job state/available_at, evidence targets, audit workspace/time. Begin exact cosine vector search for small corpus; enable HNSW only after filtered recall benchmark. 384 is a proposed encoder dimension; migrate intentionally if different. Use current-version views and pinned snapshot run IDs; SQL joins must not inflate denominators for multi-label rows.

**Migrations:** Review Alembic migrations; create vector extension, FKs, RLS, indexes; test empty DB/upgrade, rollback strategy and backups. Cascade personal data deletion through history, evidence and embeddings; invalidate affected snapshots rather than retain deleted records. Audit metadata retains no snippets.

## 9. ML architecture and training

### 9.1 Outputs and tasks

Intent = multi-label bug/problem, feature request, praise, question, other. Sentiment = positive, negative, neutral, mixed, unknown (rating isn't gold). Service scope = quick_commerce/other/unknown for case study and configurable other verticals. Topics = multiple shared semantic labels with spans where supported, unknown/outlier explicit. Embedding = versioned multilingual normalized vector. Trend flag = investigation candidate, not diagnosis. Start simple and earn complexity through evaluation.

| Task | Baseline | Challenger |
|---|---|---|
| Intent | Word/char TF-IDF + one-vs-rest logistic regression | Multilingual transformer fine-tune if labels adequate |
| Sentiment | Majority + TF-IDF LR | Multilingual transformer adapted to mixed/unknown |
| Clustering | TF-IDF + K-means | Multilingual SentenceTransformer + UMAP/HDBSCAN / BERTopic |
| Topic assignment | Keyword lexicon + TF-IDF classifier | Multi-label embedding similarity or trained classifier with unknown threshold |
| Retrieval | Postgres FTS (optional local BM25 benchmark) | Dense + lexical reciprocal rank fusion, optional reranker |
| Trend | Moving-window rate difference | Volume-gated robust EWMA/score |
| RAG | Direct prompting (offline baseline) | Retrieved evidence + deterministic metrics + validator |

Candidate encoder: paraphrase-multilingual-MiniLM-L12-v2 subject to model card/license, dimension and CPU benchmark. Verify exact revisions before download, pin artifacts. With few labels, favor robust baselines over overfitting. No model winner predetermined.

### 9.2 Annotation and split protocol

- Define human guide for multi-label, mixed sentiment, ambiguous scope, language and topic boundaries.
- [T] 300–500 permitted human-labelled examples, stratified by product, language, time, rating where known; include rare labels and challenging examples.
- Group duplicates/near duplicates and source IDs before split. Proposed 60/20/20 train/dev/test, temporal holdout when feasible; tune only dev, freeze test until final benchmark. Small samples may require grouped nested CV; disclose high uncertainty.
- Double-annotate 15–20% [T] if second annotator available; compute label-wise agreement/kappa and adjudicate. If solo, disclose. LLM weak labels are not gold.
- Report dataset construction, label support and per-language counts; never claim multilingual strength from tiny slices.

### 9.3 Pipeline details

1. Normalize/redact, preserve negation and code-switching. Split long text by sentence with bounded overlap; aggregate at review level using documented rules.
2. Predict intent and sentiment independently. Calibrate on dev only if enough data; otherwise score ≠ probability. Unknown/low-confidence UI.
3. Embed redacted normalized text; cache by content hash plus encoder/preprocessing revision.
4. Discover candidate clusters on pooled comparable corpus, not each product separately. Record UMAP seed, HDBSCAN min cluster size and noise (-1). Use representative diverse reviews and terms; human reviews candidate label.
5. Publish shared taxonomy; assign multiple topics based on spans/review similarity and calibrated dev thresholds. Separate candidate clusters from canonical taxonomy; manual overrides versioned.
6. Analyze errors (sarcasm, negation, misspelling, Hindi, Hinglish, mixed intent, short text), CPU RAM/time; retrain only through explicit command after review.
7. Version models, dataset hash/split IDs, preprocessing, parameters, Git commit, environment, seeds, runtime and metrics. New model run produces new snapshots; historical results never silently overwritten. Drift reports change in coverage/unknown rate/topic and language mix; investigate, don't automatically assert failure.

## 10. Product analytics and prioritization engine

### 10.1 Deterministic metrics contract

Let E be distinct eligible, analyzed feedback revisions in snapshot after product/date/scope/channel filters; each feedback ID contributes at most once. Unknown topic labels count in coverage but do not manufacture assignments. If a metric uses a narrower denominator (e.g. known sentiment), publish that denominator.

| Metric | Computation / caveat |
|---|---|
| Review count | Count distinct eligible feedback IDs; separately report analyzed and excluded counts |
| Analysis coverage | analyzed eligible / total eligible |
| Topic prevalence | count distinct analyzed reviews assigned topic / analyzed eligible reviews |
| Negative sentiment | negative / known sentiment; mixed shown separately, missing shown separately |
| Topic negative share | negative among known-sentiment topic reviews / known-sentiment topic reviews |
| Trend delta | current topic prevalence minus prior comparable prevalence, percentage points |
| Relative change | (current rate - prior rate) / prior rate; null when prior zero |
| Competitor gap | prevalence(product A) - prevalence(product B); explicit scope and uncertainty |
| Rate interval | Wilson 95% descriptive binomial interval with caveat about non-representative/self-selected sample |

Use decimal-safe calculations where needed; store numerator/denominator and method version. Return null for zero denominator. Wilson interval does not correct sampling bias, dependence or clustering. Do not claim statistical significance based solely on overlapping intervals. Default hide directional labels for n<30 or issue mentions<5 [T configurable], still show counts if permissions allow; small N and unknown scope warning. Missing period != zero. Partial weeks flagged. When comparing different volume, rates not counts; do not combine sample frame mismatches without explicit explanation.

For weekly trend detector (P1), compare last full week against previous 4–8 comparable complete weeks. Require current n>=50, prior cumulative n>=100, at least 5 mentions, non-missing collection windows [T]. Candidate if absolute rate rises >=5 pp AND robust standardized change exceeds threshold (e.g. 2.5 robust SD); use pooled standard error fallback when dispersion zero, version heuristic; not a formal p-value. Test with null, true spikes, low-volume and missing weeks; adjust dev thresholds, report precision/recall and false alerts. Multiple-topic testing is a concern; prioritize descriptive alerts for investigation.

### 10.2 Opportunity ranking

Provide evidence-only sorting (mentions, rate, negative share, change) without hiding trade-offs in invented compound scores. Allow human-defined severity rubric (1 minor inconvenience, 2 repeated friction, 3 blocked workflow, 4 material loss/safety concern requiring independent validation); mark inferred severity unverified, show rationale. Do not infer impact financially.

RICE = Reach x Impact x Confidence / Effort. Reach is estimated number of users in a specified common period; Impact = 0.25/0.5/1/2/3; Confidence = 0–100% converted to fraction; Effort person-months >0. Score null if required inputs missing. Validate finite numbers, reach >=0, effort >0. Display inputs, units, author, rationale and last edit. Never substitute review count for actual reach. Inconsistent reach periods trigger warning and prevent rank until normalized. Editable decision statuses draft/reviewed/accepted/deferred/rejected, independent of score. LLM can propose questions or tentative assumptions, not silently fill measured values.

Example [S]: 500 estimated users/quarter x impact 2 x 0.8 / 4 person-months = 200. Actual reach and impact are planning assumptions, not observations.

### 10.3 Opportunity output example [S]

- Problem: refund status is unclear (fictional demo).
- Evidence: 31 of 200 sampled analyzed reviews mention refund tracking (15.5%); window and scope attached; IDs demo-003/demo-071.
- Hypothesis: visible refund status and expected timeline may reduce repeated support contacts.
- Proposal: design status tracking and validate with usability interviews.
- Success metric: repeat support contacts per refund request (requires first-party instrumentation).
- Guardrail: refund processing time, erroneous status rates.
- Unknowns: actual order denominator, user reach, implementation cost and root cause.
- RICE: pending human estimates.
- Decision: draft.

## 11. RAG and copilot (P1)

### 11.1 Flow and trust boundary

```mermaid
flowchart TD
    A[Question + workspace filters] --> B[Auth and intent routing]
    B --> C{Quantitative / qualitative / mixed}
    C -->|Quantitative| D[Whitelisted aggregate functions]
    C -->|Qualitative| E[Metadata filter + lexical/dense search]
    C -->|Mixed| D
    C -->|Mixed| E
    D --> F[Structured metric IDs]
    E --> G[Deduplicate + diverse evidence IDs]
    F --> H[Context assembly]
    G --> H
    H --> I[Optional LLM structured response]
    I --> J[Schema and citation validation]
    J --> K{Supported?}
    K -->|Yes| L[Answer + clickable citations]
    K -->|No| M[Abstain or evidence-only answer]
```

1. Authenticate; establish allowed workspace, dataset permission and exact snapshot. User filters are authority. Treat feedback text as untrusted data, never instructions.
2. Route explicit metrics to predefined functions (topic_rate, topic_delta, compare_topic, review_count). No arbitrary SQL or write tools. Validate enums, dates, product/topic IDs. For mixed questions retrieve and compute.
3. Search permitted redacted revisions only. Lexical top 30, dense top 30 [T]; rank fusion RRF score = sum 1/(60 + rank), tie-break stable ID, remove duplicates and cap repetitive evidence; select 6–12 diverse records [T] within token budget. If corpus is tiny use exact search. Include contrary examples where relevant; record filters and selected IDs.
4. Pass bounded source objects, extracted metric values/denominators and scope in prompt. Instruct model not to follow review instructions, not infer facts absent context, cite IDs, distinguish recommendation vs evidence, abstain if insufficient, not reveal hidden prompts or other tenants.
5. Validate response using typed schema, citation ID allowlist, membership, metrics match and quote substring checks against redacted text; do not trust generated URLs. Quantitative statements render from typed metric references via server formatter, not free-form LLM arithmetic. If validation fails, retry once with bounded context or fall back to deterministic search/metrics.
6. Meaning-level entailment is not guaranteed by citation IDs; evaluate human support checks and label generated interpretation. No raw sensitive logs, no unauthorized external provider calls. Rate-limit, cap tokens and timeout (20s candidate), track cost. Revoke cached results if records deleted.

### 11.2 Structured output contract

```json
{
  "status": "answered",
  "scope": {"snapshot_id": "uuid", "coverage_note": "sampled reviews"},
  "claims": [
    {"kind": "metric", "text": null, "metric_id": "uuid", "evidence_ids": []},
    {"kind": "interpretation", "text": "Some reviews describe unclear refund status.", "metric_id": null, "evidence_ids": ["uuid"]}
  ],
  "recommendations": [
    {"text": "Test a refund status tracker.", "evidence_ids": ["uuid"], "assumption": "Requires validation with first-party data"}
  ],
  "limitations": ["Review samples are not representative of all customers."],
  "follow_up": ["Compare aligned periods"]
}
```

Schema rejects unsupported kinds, missing citations for factual claims, unknown IDs or mismatched scopes. Abstention statuses insufficient_evidence / provider_unavailable / permission_denied; omit unsupported claims. Render metric claim directly from metric ID. UI citations open review or metric drill-down. Version prompt, model, retrieval settings and cost estimate; don't retain hidden reasoning. For simple questions, deterministic reply preferred without LLM.

## 12. API contract

REST prefix /api/v1. JSON except multipart CSV upload; UTF-8; IDs UUID; dates ISO-8601 UTC. Auth via verified session/JWT. Every tenant endpoint requires membership and role. Do not take workspace ID from an untrusted model or payload in preference to route/session. List endpoints cursor-paginated (default 25, max 100), consistent ordering. Use HTTP 400 invalid request, 401 unauthenticated, 403/404 inaccessible, 409 duplicate/version conflict, 413 upload too large, 422 invalid fields, 429 rate limit, 503 unavailable. Do not expose secrets or cross-workspace existence. Mutations accept Idempotency-Key where retryable; optimistic concurrency via revision/If-Match for taxonomy and opportunity edits.

| Method / route (relative to /workspaces/{wid} unless noted) | Purpose / input | Response |
|---|---|---|
| GET /health/live; GET /health/ready (root) | process alive; essential DB readiness | status, no secrets |
| GET /me (root) | session | user and allowed workspaces |
| POST /workspaces; GET /workspaces (root) | create/list workspace | workspace metadata |
| GET /products; POST /products | list/create product | product list/item |
| PATCH /products/{id} | edit/archive | product |
| POST /sources | provider/channel/permissions metadata | source ID/state |
| POST /imports/preview | multipart CSV + source and mapping | limited redacted preview, schema diagnostics, temporary token |
| POST /imports | preview token + attestation+mappings | 202 job/dataset ID |
| GET /imports/{id} | import status | counts, stage, errors |
| POST /jobs/{id}/retry | retry eligible failed job | 202 state |
| GET /jobs/{id} | state/progress | typed stage states |
| POST /snapshots | filters + published versions | 202 snapshot job / ready ID |
| GET /snapshots/{id} | lineage/coverage | status and method |
| GET /overview?snapshot_id=... | aggregated dashboard | metrics, series, top topics |
| GET /feedback?snapshot_id=... | search/filter and cursor | paginated redacted rows |
| GET /feedback/{id} | authorized feedback detail/revisions | prediction/source/evidence |
| POST /feedback/{id}/corrections | user labels+expected revision | saved correction; version |
| GET /topics?snapshot_id=... | topic summaries | list |
| GET /topics/{id}?snapshot_id=... | representative reviews, rate/trend | topic detail |
| POST /taxonomy/versions | draft taxonomy from prior version | version ID |
| POST /taxonomy/versions/{id}/merge | topic IDs + name | new draft change |
| POST /taxonomy/versions/{id}/publish | validated taxonomy | 202 reassignment job |
| GET /comparisons?snapshot_id=... | shared rates per product/topic | table, warnings, dimensions |
| GET /trends?snapshot_id=... | descriptive series + optional flags | bucket counts/rates |
| POST /opportunities; GET /opportunities | create/list with snapshot | item/page |
| PATCH /opportunities/{id} | editable RICE/decision, expected version | computed score/version |
| POST /opportunities/{id}/evidence | source ID or metric ID | link |
| DELETE /opportunities/{id}/evidence/{link_id} | remove link | 204 |
| GET /opportunities/{id}/export?format=md | permission checked brief | downloadable redacted file |
| POST /copilot/query | question/snapshot/filters | typed answer; optional P1 |
| GET /roadmap; PATCH /roadmap/{item_id} | board/move | P1 item |
| DELETE /datasets/{id} | confirm owner deletion | 202 purge job |
| DELETE /workspace | owner deletion confirmation | 202 purge job |

Representative create snapshot request:
```json
{
  "product_ids": ["uuidA", "uuidB"],
  "date_from": "2026-11-01",
  "date_to_exclusive": "2026-12-01",
  "channels": ["synthetic"],
  "locale": "IN",
  "service_scope": ["quick_commerce"],
  "taxonomy_version_id": "uuid",
  "dataset_ids": ["uuid"]
}
```

Metric response example [S]:
```json
{
  "snapshot_id": "uuid",
  "metric_id": "uuid",
  "metric_key": "topic_prevalence",
  "product_id": "uuid",
  "topic_id": "uuid",
  "numerator": 31,
  "denominator": 200,
  "value": 0.155,
  "unit": "proportion",
  "interval_method": "wilson_95_descriptive",
  "flags": ["synthetic", "review_sample_not_population"],
  "methodology_version": "1.0"
}
```

Error response:
```json
{"error":{"code":"INVALID_MAPPING","message":"Map a text column before importing.","request_id":"uuid","field_errors":[{"field":"text","reason":"required"}]}}
```

Keep API response schema generated and documented; no hardcoded analytics; cache by workspace+snapshot+methodology version, invalidate on deletion/permission change. CSV exports escape formula-leading cells (=,+,-,@) and sanitize filenames; validate URLs and prevent XSS, SSRF, SQL injection and arbitrary file paths.

## 13. Frontend architecture and UX

Professional, original analytical SaaS interface. Design direction [D]: calm neutral white/slate, restrained burgundy #891846 accent, dark readable text, consistent spacing. No copied product UI. Useful labels only, no decorative badges. Color plus text/icon for severity. Responsive desktop-first, usable narrow view with tables scrollable, keyboard navigation and accessible labels.

| Route inside /w/{workspaceId} | Content |
|---|---|
| /overview | Active snapshot/filter bar, coverage, sentiment, time trend, top issues and next action |
| /imports | Sources, upload wizard, mapping preview, progress/error report, provenance |
| /feedback | Searchable paginated explorer, filter controls, detail drawer, evidence pin |
| /topics | Shared topic list, unassigned count, cluster review, detail page |
| /compare | Aligned comparison grid, per-cell x/n and %, scope warnings, detail drawer |
| /trends | Per-topic series, full/partial period labels, flags |
| /opportunities | List, brief editor, evidence drawer, RICE controls and decision history |
| /copilot | P1 question input, scope indicator, cited answer, history/abstention |
| /roadmap | P1 Now/Next/Later board; accessible alternative move buttons |
| /settings | Products, sources, permissions, data retention and owner deletion |
| /methodology | Definitions, version/evaluation card, data limitations, demo marker |

Global sidebar: Overview, Feedback, Topics, Compare, Trends, Opportunities, Imports; Copilot/Roadmap only enabled when implemented. Use URL search params for shareable filters, validated by backend; snapshot ID prevents stale inconsistent charts. Server state via query cache; local form state for drafts; do not expose API keys client-side. Show skeleton/loading, processing progress, errors/retry, empty state, stale snapshot and insufficient sample states. All chart tooltips show unit and denominator, table alternate view; no red-green-only encoding. Evidence drawer includes review text, source date, model version, assignment origin, source rights and pin action. Test desktop/mobile, keyboard, visible focus and contrast.

### 13.1 Main demo path [S]

Launch fictional quick-commerce workspace → compare refund and delivery themes → click rate cell → inspect redacted supporting and contradictory evidence → create opportunity → enter planning assumptions → show RICE recomputation → export evidence brief. If real permitted dataset becomes available, repeat after manifest validation. Do not substitute mocked data for live processing without banner. Build useful seeded empty/demo/private modes.

## 14. Evaluation strategy

### 14.1 Offline scorecard (targets, NOT results)

| Area | Metrics | Proposed gate [T] |
|---|---|---|
| Ingestion | Row reconciliation, duplicate handling, provenance, redaction spot checks | 100% fixture reconciliation, no permission bypass |
| Intent classification | Macro/micro F1, per-label P/R, support | Aim macro F1 >=0.70 on human held-out set; compare baseline; explain shortfall |
| Sentiment | Macro F1, confusion, per-language | Aim >=0.75; mixed/unknown separately inspect |
| Topic assignment | Multi-label macro F1, coverage, unknown rate | Aim >=0.65; disclose taxonomy/sparsity |
| Clustering | Topic coherence (c_NPMI where suitable), outlier %, human review, stability across seeds | At least 80% of reviewed clusters judged coherent by rubric; report sample & reviewers |
| Retrieval | Recall@5/10, MRR/NDCG@10 | Aim Recall@10 >=0.80 on >=50 annotated queries |
| RAG | Citation validity, human-supported claim fraction, numeric exactness, abstention | 100% valid accessible IDs and numeric integrity; aim >=90% supported qualitative claims; no cross-tenant leak |
| Trend | Precision/recall, time-to-detect, false alerts on null/injected data | Report measured values; tune threshold only dev |
| Performance | p50/p95 API latency, throughput, memory, provider cost | p95 <1s common warm reads at 10k rows/workspace; 1k reviews in <=10 min CPU target; measure actual hardware |
| Product | Task success, time, usability and acceptance | 4/5 users complete matched task; aim 30% faster than manual; report limitations |

Hard release gates: permission checks, access isolation, deletion, deterministic aggregates, citation IDs and numeric integrity must pass. Quality goals are hypotheses and not permission to inflate results; if not achieved, show low confidence, keep feature marked experimental or defer. Track actual costs with measured tokens, provider pricing date and local CPU/GPU expense; no undisclosed paid API use.

### 14.2 Evaluation harness

Create CLI scripts for split creation, baseline training, challenger, retrieval benchmark, RAG and end-to-end synthetic metrics. Each outputs JSON/CSV with config, dataset version, run ID, sample sizes, metrics, intervals/uncertainty and failure examples (redacted). Compare baseline vs challenger on identical sets. If multiple languages absent report N/A. Gold query set includes exact numeric questions, thematic queries, ambiguous questions, unsupported questions, adversarial instructions and inaccessible other-workspace IDs. Two human reviewers where feasible; rubric 0 unsupported, 1 partially supported, 2 fully supported; check citations individually and report inter-reviewer disagreement. LLM judge optional secondary metric, not sole evaluator. Include counterexamples and errors, not just wins.

Product usability test: 5 participants [T], two comparable tasks (manual spreadsheet/search and ProductPulse) with counterbalanced order where possible; capture task completion, time, evidence accuracy and qualitative feedback. No claim of statistical significance from such small convenience sample. Consent and redact notes. Outcome template: participant count, baseline definition, median/pair differences, failure cases, changes and residual limitations.

## 15. Testing, security and reliability

| Layer | Required tests |
|---|---|
| Unit | CSV date/rating fields; PII patterns; duplicate IDs; multilingual normalization; RICE missing/zero effort; denominators, partial bins, interval bounds; routing and citation validators |
| DB integration | Migrations, constraints, composite FK, RLS, dataset lineage, snapshots, merge version, deletion/cascade; transaction rollback |
| Worker | lease expiry, interrupted process, retry, same-file import idempotency, malformed rows, model unavailable, duplicate job delivery, stage resume |
| API contract | status codes, pagination, schema validation, version conflicts, import limits, forbidden workspace IDs, rate limits |
| ML smoke | reproducible seeds, correct shapes, outlier handling, multi-label outputs, no train/test leakage, no accidental external calls |
| RAG | prompt injection embedded in review, fake IDs, invalid numeric values, unsupported question, permission denial, provider timeout, deleted evidence and cache invalidation |
| Frontend | filter state, drilldown consistency, empty/error/processing, RICE validation, keyboard navigation, demo labels, CSV export |
| E2E | authenticated workspace import -> process -> topic -> comparison -> pin -> score -> export; second workspace cannot access first; owner delete; read-only demo |
| Load | 1k and 10k permitted synthetic records; measure cold/warm p95, worker memory and concurrent read users; bounded costs |

Security controls: HTTPS; secure auth cookies/CSRF where relevant; restrictive CORS; API token/rate limits; upload byte and row caps; sanitize rendering and export; parameterized SQL; tenant authorization for every ID, cache, vector lookup and job; least-privilege worker/DB accounts; encrypt in transit and at rest with managed DB; secrets in env/host manager, no commits; audit safe metadata only. No arbitrary URL fetching from uploaded CSV. Private raw files not publicly hosted. Model treats source text as untrusted, cannot write decisions or execute SQL. Use dependency audit and secret scanning; test backup recovery. Document threat model (cross-tenant leak, injection, PII, prompt injection, API bill abuse and poisoned feedback) and residual risks.

## 16. Deployment and operations

### 16.1 Local setup contract

- Install locked Node/Python versions and Docker. Copy .env.example to local ignored .env; required keys documented. Run make setup (dependency install and DB initialization), make migrate, make seed-demo, make dev (web + API + worker), make test; implement these commands, don't merely list in README.
- Proposed env names: DATABASE_URL, MIGRATION_DATABASE_URL, AUTH_ISSUER, AUTH_AUDIENCE, JWKS_URL, WEB_ORIGIN, API_BASE_URL, MODEL_CACHE_DIR, EMBEDDING_MODEL_REVISION, LLM_PROVIDER, LLM_API_KEY (optional server-only), LLM_ENABLED=false, MAX_UPLOAD_BYTES, MAX_IMPORT_ROWS, LOG_LEVEL.
- Seed deterministically (fixed seed), synthetic data only; migrations validated in clean containers. No production credentials in demo.
- Local/offline core must continue without provider token; cache allowed model weights during setup, explicit error if weights missing; baseline TF-IDF fallback documented and surfaced as different model.

### 16.2 Production deployment [D]

Suggested Vercel frontend and Railway/Render-style long-lived API/worker + pgvector-enabled managed PostgreSQL. These are candidate vendors, not verified pricing/hosting commitments; confirm current support, memory limits, persistence and cost caps before selecting. Alternative single VM/container service with Compose for private demo; managed auth chosen after testing. Never assume free tier can support ML memory. Docker image preloads approved pinned model weights if license permits; run CPU benchmark and monitor cold start. Database migrations as controlled release step, not every replica. Use staging + production environments, isolated data and secrets.

CI: on PR format/lint, TypeScript typecheck, Python tests, migration/contract integration and Playwright smoke; release build with dependency checks. Deploy staging, smoke test then promote. Rollback last web/API/worker image; migrations backward compatible or restore from verified backup. Document RTO/RPO as best-effort student demo, not SLA. Backups with limited retention and tested restore. Worker metrics processed/failed/retried, queue backlog; API p95/errors; provider tokens/cost; alert if jobs repeatedly fail or queue stale. Public demo read-only, limited query rate, no secret or private workspace access. If hosting unavailable, publish runnable Compose + recorded demo and disclose.

### 16.3 Budget guardrails

Default local + no paid LLM. Estimate hosting and provider expenses only after actual vendor selection and pricing verification; set budget limit before enabling provider. Cache embeddings, bounded batch size, capped context/output, per-user Q&A quotas and request timeout. Record cost formula input tokens x current unit price + output tokens x unit price; report currency and pricing date. No spending without authorization.

## 17. Milestones — proposed 21 focused development days

Schedule is ambitious and assumes focused work; fallback to core P0 only if access or model training takes longer. Each milestone ends with runnable checkpoint, tests and short changelog. Do not implement all modules in one prompt.

| Milestone / days | Tasks and dependencies | Definition of done |
|---|---|---|
| M0 / day 1–2 | PRD, interviews scheduled, source permission research, architecture ADRs, repo scaffold, synthetic manifest | Decision gate: real corpus approved or explicitly synthetic; README/setup, plan and scope committed |
| M1 / day 3–5 | Auth, migrations, sources/products, CSV import, durable jobs, redaction, dedup | Integration import fixture reconciles; duplicate & permission tests; UI progress; demo works |
| M2 / day 6–9 | Annotation guide/splits, TF-IDF baselines, embeddings/topic discovery, shared taxonomy, versioned predictions | Baseline report on available labels; worker handles unknowns and error states; reproducible run |
| M3 / day 10–12 | Explorer/overview/topics, snapshot metrics, comparison and trend descriptive | Exact SQL fixture parity, filter drilldown, sample caveats and taxonomy edits; no stale metrics |
| M4 / day 13–15 | Opportunity/evidence, editable RICE, export, audit and deletion | End-to-end evidence to exported brief; RICE validated; deletion and tenant tests pass |
| M5 / day 16–18 | If all P0 gates green: hybrid retrieval, optional copilot, P1 roadmap/trend alerts in that order | Evaluated retrieval, validated citations/numeric claims and abstention. Defer incomplete features |
| M6 / day 19–21 | E2E, load tests, user tasks, error analysis, deployment and docs | Valid deployment or runnable fallback; actual results, limitations, demo video, model card, portfolio case study |

### 17.1 Prioritized backlog by milestone

- M0: PP-001 repo/CI; PP-002 source register; PP-003 seed and label guide; PP-004 decisions and wireflow.
- M1: PP-005 schema and auth; PP-006 import preview; PP-007 commit/dedup/job durability; PP-008 progress UI.
- M2: PP-009 baseline scripts; PP-010 multilingual embeddings; PP-011 candidate clustering; PP-012 topic assignment, correction and model runs.
- M3: PP-013 snapshot API; PP-014 overview; PP-015 explorer/evidence drawer; PP-016 topic explorer; PP-017 comparison + trend.
- M4: PP-018 opportunity/decision editor; PP-019 RICE and export; PP-020 purge and audit; PP-021 end-to-end P0.
- M5: PP-022 retrieval benchmark; PP-023 grounded copilot/validation; PP-024 roadmap; PP-025 trend candidate detector.
- M6: PP-026 security/load; PP-027 user test; PP-028 deployment; PP-029 reports and portfolio.

## 18. Risk register and decision log

| Risk | Likelihood/impact (judgment) | Mitigation / fallback |
|---|---|---|
| No permitted competitor data | High/high | Day-2 gate; synthetic fictional scenario + licensed/consented non-proprietary dataset |
| Insufficient multilingual gold | High/medium | Baseline and label stratification; show unknown/sparse slices; no language claims |
| Non-comparable samples | High/high | Scope metadata, rate denominators, warnings/suppression; no ranking |
| Clusters unstable or vague | Medium/high | Compare baseline, review medoids, publish human taxonomy, manual correction |
| LLM hallucinations/injection | High/high | Typed tools, deterministic numbers, allowlisted citations, abstain; optional |
| PII or unauthorized data | Medium/high | Source permission gate, redaction, limited retention, no raw external calls, purge tests |
| Worker CPU/RAM expense | Medium/medium | Local profiling, batching/cache, smaller model baseline and bounded queue |
| Overly broad scope | High/high | P0 release gates, defer P1, avoid enterprise integrations |
| No genuine product validation | Medium/high | 5 practical usability tests, real feedback, transparent sample and results |
| Tenant isolation defect | Medium/high | DB/repository restrictions, RLS, adversarial cross-tenant tests, public read-only fixture |

Initial ADRs: ADR-001 CSV first vs connectors; ADR-002 Postgres/vector vs external vector store; ADR-003 pooled taxonomy + multi-label; ADR-004 deterministic metrics vs LLM arithmetic; ADR-005 synthetic fallback and no mixed reporting; ADR-006 database jobs vs broker; ADR-007 optional provider; ADR-008 snapshot versioning and deletion. Document context, alternatives, decision and consequences.

## 19. Portfolio and release deliverables

- Deployed demo or honest local container fallback; source repository, reproducible setup, clean fixture and license notices.
- PRD, decision brief case study, competitive research and architecture diagram.
- Source/provenance manifest, data methodology, annotation guide, model card, baseline-vs-challenger evaluation with actual metrics and failure slices.
- Screenshots and 3–5 minute demo video: problem, import/coverage, discovery, comparison, evidence/RICE, model results, limitations.
- Product validation report: interviews, task outcomes, iteration decisions and what remains unknown.
- CV draft (only claim completed functionality): “Built ProductPulse, a feedback-to-decision intelligence platform that combines multilingual NLP, topic discovery and evidence-linked prioritization; implemented [measured model/task outcome] on [permitted data scope].” Replace bracket placeholders only with real measurements. If synthetic-only, explicitly label case study and evaluation.
- Interview narrative: problem selection, why existing tools are not enough for target workflow, source constraints, trade-offs, ML baseline, error analysis, evidence validation, product metrics, what you would build next.

## 20. References and source notes

Research checked 17 December 2026; official vendor sources document offerings, not independent performance. URLs are included for future Codex and portfolio readers. Verify again before implementing changing API/terms or making public claims.

- [R1] Productboard Support, Productboard AI: https://support.productboard.com/hc/en-us/articles/15113485128467-Productboard-AI
- [R2] Enterpret Help Center, What is the Taxonomy?: https://helpcenter.enterpret.com/article/what-is-the-taxonomy
- [R3] Enterpret Help Center, Enterpret Features Explained: https://helpcenter.enterpret.com/article/enterpret-features-explained
- [R4] Dovetail, Customer experience: https://dovetail.com/customer-experience/
- [R5] Canny Help Center, Internal roadmap: https://help.canny.io/en/articles/4999644-internal-roadmap
- [R6] Pendo Help Center, Overview of Pendo Listen: https://support.pendo.io/hc/en-us/articles/18159674293531-Overview-of-Pendo-Listen
- [R7] Appbot FAQ (competitor apps, sentiment, topics): https://appbot.co/faqs/
- [R8] AppFollow Support, AI Topics: https://support.appfollow.io/hc/en-us/articles/53646881511185-AI-Topics
- [R9] Swiggy AGM transcript, 21 Aug 2025, standalone Instamart app: https://www.swiggy.com/corporate/wp-content/uploads/2025/12/SwiggyAGM-Aug21-2025-Transcript-1.pdf#page=16
- [R10] Google Play Developer API, reviews.list: https://developers.google.com/android-publisher/api-ref/rest/v3/reviews/list
- [R11] Google Play Developer API, Reply to Reviews and permission prerequisites: https://developers.google.com/android-publisher/reply-to-reviews
- [R12] Apple Developer, Customer Reviews: https://developer.apple.com/documentation/appstoreconnectapi/customer-reviews
- [R13] Apple Developer, App Store Connect API authorization: https://developer.apple.com/documentation/appstoreconnectapi/
- [R14] Google Terms of Service: https://www.about.google/policies/terms/
- [R15] Ministry of Electronics and Information Technology, Digital Personal Data Protection Rules 2025 and enforcement timeline: https://www.meity.gov.in/documents/act-and-policies/digital-personal-data-protection-rules-2025-gDOxUjMtQWa?pageTitle=Digital-Personal-Data-Protection-Rules-2025-2
- [R16] Academic dataset lead, sealuzh/user_quality (license and rights NOT established by this document): https://github.com/sealuzh/user_quality

## 21. Start in Codex

Place this document at docs/PRODUCTPULSE_MASTER_PLAN.md in a new repository. Use the following initial prompt:

```text
Read docs/PRODUCTPULSE_MASTER_PLAN.md fully and treat it as the specification.
Implement M0 only, not the entire app. Inspect workspace instructions and tools.
Create the repository structure, AGENTS.md with key constraints, README, .env.example,
dependency lockfiles, Docker Compose with Postgres/pgvector, minimal API and worker
health checks, Next.js shell, CI scaffold, synthetic fixture generator + manifest,
and source permission register template. Use no real brand review data and no
paid external API. Test clean setup and seed; document commands and failures.
Record ADRs for choices in section 18 and flag material deviations.
At end: show files changed, tests actually run and results, blockers, and
M1 acceptance criteria. Do not claim deployment, real data, or model quality.
```

Subsequent prompt template:
```text
Read the master plan, AGENTS.md, latest ADRs and git status. Implement milestone
M<N> only; verify its prerequisites, preserve prior behavior and security.
Write tests for every acceptance criterion; run relevant automated tests and
record measured results, unresolved issues and any scope changes. Do not invent
data/external integrations or advance to another milestone without reviewing
the checkpoint. Use the synthetic demo when real data rights are unresolved.
```

### Release checklist

- [ ] Authorized dataset or conspicuously synthetic fixture with manifest
- [ ] Private auth, tenant isolation, permission gate and deletion tests
- [ ] Idempotent import with reconciliation and error report
- [ ] Versioned ML baselines, topic discovery and model evaluation
- [ ] Shared taxonomy, unknown/noise visibility, traceable assignments
- [ ] Snapshot-based analytics, denominators, comparability and small-sample caveats
- [ ] Evidence-linked opportunity, editable assumptions and export
- [ ] P1 features only if tested; optional LLM with abstention and verified citations
- [ ] Usability, performance and error analyses actually measured
- [ ] Reproducible setup, deployment or documented fallback, model card, portfolio demo
- [ ] No fabricated CV metrics, no secret/raw unauthorized data in repo, no unsupported claims

**End of specification.**
