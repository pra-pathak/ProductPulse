# Architecture decisions · 17 December 2026
Accepted as design constraints under §§7 and 18. Only the M0 paths below run today.

```mermaid
flowchart LR
    Browser --> Web[Next.js shell]
    Probe --> API[FastAPI health]
    API --> DB[(PostgreSQL 17 + pgvector)]
    Probe --> Worker[Worker liveness]
    Generator --> CSV[Fixture + labels + manifest]
    Web -. future .-> API
    Worker -. future leases .-> DB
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

## Local boundary
Use host tools for fast reload and Compose for the loopback DB. M0 uses one disposable bootstrap owner. Before private data, replace with scoped API and worker roles and separate migration authority. No tenant routes or upload surface exist. Untrusted text, cross-tenant ID reuse, provider leakage and stale derived copies require the controls and tests in §§8, 11 and 15 before their respective features ship.
