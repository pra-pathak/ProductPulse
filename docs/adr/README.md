# Architecture decisions · 17 December 2026
Accepted as design constraints under §§7 and 18. The diagram covers the local M1 path.

```mermaid
flowchart LR
    Browser --> Web[Next.js local import UI]
    Probe --> API[FastAPI v1]
    API --> DB[(PostgreSQL 17 + pgvector)]
    Probe --> Worker[Import worker]
    Generator --> CSV[Fixture + labels + manifest]
    Web --> API
    Worker --> DB
```

| ADR | Context | Alternative | Decision | Consequence |
|---|---|---|---|---|
| 001 | Store access depends on permissions | Direct connectors | Start with attested CSV | Mapping and source review precede ingestion. Connector work waits for P2. |
| 002 | Filtered evidence and embeddings need common access controls | External vector service | Keep vectors in Postgres with scoped queries and RLS | Begin with exact search. Benchmark recall and workload before indexing. |
| 003 | One review can contain several issues across brands | Independent product clusters or one label | Pool comparable records and publish a shared multi-label taxonomy | Keep noise visible. Version merges and count each eligible review once per topic. |
| 004 | Claims must reconcile to source counts | Generated arithmetic | Compute aggregates from distinct eligible revisions | Store denominator, method and filters. Undefined rates stay null. |
| 005 | Rights remain unresolved | Wait for access or combine corpora | Use fictional brands and isolate synthetic runs | Reproducible edge cases, no real competitor conclusions. |
| 006 | Jobs must survive restarts | Broker or in-process callbacks | Transactional Postgres queue with SKIP LOCKED, leases and heartbeat | Require idempotency, bounded retries and stale lease recovery. Monitor DB contention. |
| 007 | Cost and disclosure require control | Mandatory hosted model | Disable providers by default. Gate future adapters on permissions and budget | Keep evidence search usable offline. No provider keys in browser code. |
| 008 | Historical decisions must be reproducible while honoring deletion | Mutable live joins or permanent copies | Freeze revision membership, filters, taxonomy and run IDs | Publish only ready snapshots. Invalidate affected results and purge derived content on deletion. |

## ADR-009 · M1 local access and queue

The owner has no configured managed identity tenant. A fabricated login or public test account would obscure the boundary. For loopback development the launcher generates a fresh server-to-server bearer credential and maps it to one stable local owner. The local browser proxy requires the expected host, request header and POST origin. Everyone using this local browser surface shares the owner. Standalone API validation can use a pinned RS256 public key with required issuer, audience, subject and expiry. Production sign-in and rotation remain blocked on provider selection.

Migration authority provisions separate API and worker logins. Transaction-local actor and workspace settings scope API queries and database policies. The worker uses a restricted claim function to obtain one tenant and job, then runs scoped batches. The database trusts the worker to set the claimed workspace. This limits accidental cross-workspace queries but does not isolate a compromised worker. API and worker roles have no reason to receive migration credentials. See [handoff](../M1_HANDOFF.md) for limitations.

## ADR-010 · M1 multi-product imports

The bundled CSV contains two products. A strict one-source dataset would require splitting the file and complicate the required single-file reconciliation. M1 binds one registered source to each selected product, freezes the bindings in a workspace dataset and stores each feedback source separately. The same checksum in one workspace reuses the prior job or conflicts on changed mapping. M1 uses redacted JSONB bodies for bounded fictional rows while relationships use relational keys. Before later analytics, migrate searchable fields into typed columns and review the dataset-source relationship against §8.

## ADR-011 · M2 CPU inference and abstention

The M0 import fixture repeats seven templates and would overstate performance under row-level splitting. Use 50 separately authored synthetic examples for the engineering baseline. No human quality gate can be evaluated. The pinned quantized ONNX export of multilingual MiniLM supports local CPU inference without a training stack. A verified cache is optional. The alternative full PyTorch stack, UMAP/HDBSCAN and transformer tuning add cost without a credible comparison corpus. Retain K-means candidates and a distinct shared keyword/linear taxonomy. Surface character TF-IDF as a different encoder. Do not compare vector coordinates across versions.

## ADR-012 · Immutable analysis inputs

Reading current feedback after an import could select a later revision. Pin the revision on new dataset memberships. Queue a separate model run with the final import commit and publish all outputs in one transaction. Old M1 memberships remain unpinned. Failed runs retain their state and retries use new IDs. Results are normalized by revision and run. The initial topic dictionary is code-versioned and cluster members use run-scoped integer IDs. Editable taxonomy and snapshot lifecycle remain outside M2.

## ADR-013 / Atomic snapshot publication

Cross-product joins over raw multi-label rows can multiply denominators. Use a PostgreSQL trigger when a model run becomes ready to freeze exactly one member per feedback ID. Aggregate predictions and topic labels separately before joining. Preserve the revision link, source row, typed local date and cluster. Materialize topic counts, coverage and negative share at publication. Filters are computed on demand without a shared cache. Saving a selection freezes the matching membership. A transaction fails if member counts disagree or the same identity appears twice. Publication adds database work and storage. Revisit after profiling larger imports.

## ADR-014 / Versioning and comparison boundaries

A version is scoped to a model run over one imported dataset. Mixing independently sampled imports could silently change provenance and duplicate identities. Require a shared run for comparison. A workspace owner may publish a new immutable version from its latest unfiltered parent. Serialize edits and preserve the editor, timestamp and action on the snapshot. Label dictionaries live with the snapshot. A merge deduplicates topic keys per member. A manual correction can introduce a new topic and leaves discovery clusters unchanged. Copying membership makes historical SQL simple at the cost of write amplification. Only metadata and links are copied, never raw review text.

The plan's asynchronous taxonomy reassignment is implemented as a single synchronous transaction at the current synthetic scale. Dates and gaps are descriptive only. Structured filters appear in URLs. Free-text search uses a bounded, in-memory browser key and the launcher suppresses access logs. Shared deployment, cross-dataset pooling, trend alerts and decision workflows remain outside this checkpoint.

## ADR-015 / Decision and export boundaries

The opportunity references one immutable snapshot. Store validated brief fields and server-computed RICE together as JSONB, with revision, author and timestamps in typed columns. Serialize edits under row locks and reject stale versions. Evidence links reference only snapshot members or saved metrics through composite foreign keys. Copy IDs and notes into version history. Resolve snippets at read time. This avoids retaining a second review body after deletion. The owner explicitly selects evidence. Human planning assumptions and observed counts remain separate.

Existing analysis permission does not establish export rights. Require affirmative display rights on both frozen and current records for decisions, and export rights on both for owner downloads. Existing sources are never silently upgraded. CSV cells are neutralized and Markdown punctuation escaped. The synthetic-only boundary remains essential because pattern redaction is imperfect.

## ADR-016 / Purge and receipts

A confirmed target UUID queues a single pending purge per workspace. The worker can execute a fixed security-definer function that claims its own job, rechecks ownership, obtains a workspace lock, locks job and run rows and deletes in dependency order. API transactions take the corresponding shared lock. Requests can continue until the worker acquires the lock. No removal is confirmed before commit. A database error rolls back dependent changes and records failure. Retain only ID-based audit events and requester-scoped receipts outside the workspace lifecycle. The worker removes dependent briefs and versions completely because user notes may repeat evidence. Shared feedback returns to its latest surviving revision. See the M4 handoff for unpinned M1 data and backup limits.

## ADR-017 / Local evidence and quantitative routing

Respect source rights and filter before ranking. Search only revisions from the selected workspace, model run and snapshot. Use exact pgvector cosine distance for pinned MiniLM runs and local BM25 over normalized unique texts. Combine the top 30 from each list by reciprocal rank fusion with constant 60 and stable ID ties. Lexical runs or missing local weights use BM25 alone. For display require lexical overlap or cosine similarity of at least 0.55 and cap results at eight excerpts of 320 characters. This threshold is experimental. No query or answer cache. Limit requests per actor and workspace per process, 30 per minute. SQL statements have a 15-second timeout. There is no hard timeout on local inference.

Only predefined questions produce numeric claims. Render typed metric values, validate persisted counts against membership and use the same comparison and weekly functions as analysis. Saved metrics retain their database IDs. Transient metrics derive UUIDs from the snapshot, scope, method, topic and product or week. Their links rerun the relevant view. Save a snapshot before pinning filtered metrics. The API rejects unauthorized access. A valid but unsupported numeric request abstains. Other searches offer redacted substrings with revision IDs. No provider, prompt, generated claim or automated recommendation is involved. The UI remembers up to six questions within the mounted component.

## ADR-018 / Human roadmap and weekly investigations

A board card uses the opportunity ID. Drafts stay off the board. A reviewed or decided brief starts unplaced and the owner explicitly chooses a bucket and review date. Append versioned placement events under the opportunity lock. Display the latest event per card, with full history. Planning hypotheses are prospective. A placement never changes the decision. There is no autonomous publishing, drag ordering or position field.

Derive weekly candidates on demand from immutable snapshot membership. Compare the last full observed week with four preceding full weeks. Daily product, provider, channel, locale and scope combinations must be identical throughout. Observed activity is a proxy for collector coverage. Use the median and scaled median absolute deviation, with a pooled standard error fallback. Require a rise of at least five percentage points and a standardized increase above 2.5. Require at least 50 current reviews, 100 prior reviews and five current mentions. Append manual reviews against snapshot, topic, week and detector version. A confirmation means investigate. Both new tables enforce workspace RLS and cascade from existing purge targets.

## ADR-019 / Local release boundary

No public host, budget or production identity configuration was supplied. Use the plan's runnable local fallback. The release Compose project has its own database volume. The application and one-shot migration containers use the database network namespace so API and database traffic can stay on loopback. Publish only the web port on host 127.0.0.1. The image build allowlists application code, locked dependencies and the required synthetic files. Migration credentials stay out of the application container. The launcher supplies an ephemeral development token to web and API processes. This arrangement assumes a trusted machine and trusted local processes. Never expose the local owner to a network.

```mermaid
flowchart LR
  Client[Local browser] -->|127.0.0.1 port 3000| Web[Next.js]
  Web -->|Ephemeral development token| API[FastAPI]
  API -->|Tenant scope and RLS| DB[(Postgres and pgvector)]
  Migration[One-shot migration] --> DB
  Worker[Import, analysis and purge worker] -->|Leased jobs| DB
  Worker --> Baseline[Bundled offline baseline]
  API -->|Scoped retrieval| Search[BM25 and deterministic metrics]
  API -->|Redacted exports| Web
```

The release image uses lexical mode. The host development setup can optionally use verified cached MiniLM weights. No new schema migration, paid service or model download is required for this release. See the [release report](../release.md) for rollback, recovery scope and measurement limitations.
