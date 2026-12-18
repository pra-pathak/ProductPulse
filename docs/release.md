# Local release report · 18 December 2026

**Scope** · A loopback-only, shared development identity with fictional data. The [container handoff](M6_HANDOFF.md) is the runnable fallback allowed by §16. No public endpoint, private production sign-in, staging promotion, hosting account, uptime guarantee or paid inference was tested. [Product validation](validation.md) remains with the owner.

## Measured performance

[Machine-readable run](../evals/results/load_v1.json) · [Probe](../infra/release_probe.py)

Windows, AMD Ryzen 7 7840HS, 16 logical processors, 15.3 GiB visible memory. Uvicorn and a separate worker ran on the host with cached CPU MiniLM. PostgreSQL 17 with pgvector ran in Docker Desktop. These numbers describe the host stack. The release image uses the offline lexical fallback.

Each size used a newly migrated disposable database, new workspace and distinct external IDs. The probe cycles the permitted CSV's seven repeated texts. It includes preview, commit, cold worker startup, import, analysis and snapshot publication. It checks the inserted and processed counts. The API is already running. Unique-language workloads may cost much more because the pipeline reuses computations for repeated text.

| Measure | 1,000 records | 10,000 records |
|---|---:|---:|
| Preview to ready | 9.69 s | 70.63 s |
| End-to-end throughput | 103.17/s | 141.59/s |
| Sampled worker tree RSS | 543.2 MiB | 564.2 MiB |
| First read p50 / p95 | 51.64 / 76.88 ms | 233.38 / 289.75 ms |
| Warm overview p50 / p95 | 50.07 / 108.57 ms | 258.60 / 283.17 ms |
| Warm feedback p50 / p95 | 56.06 / 106.89 ms | 198.05 / 275.38 ms |
| Warm comparison p50 / p95 | 65.63 / 93.85 ms | 246.46 / 293.93 ms |
| Warm trends p50 / p95 | 58.55 / 123.77 ms | 214.30 / 279.13 ms |
| Warm empty opportunity list p50 / p95 | 33.36 / 40.30 ms | 33.90 / 72.81 ms |
| Four concurrent reads p50 / p95 | 68.95 / 134.47 ms | 525.40 / 709.73 ms |
| Concurrent throughput | 50.56/s | 7.90/s |

One trial per size. First reads pool the first call to each route. Database pages may already be warm. Twelve sequential reads per route follow, then 40 mixed reads from four threads sharing one owner identity. The nearest-rank p95 for twelve observations is the maximum. Times include local HTTP transfer but exclude browser rendering. RSS samples include child processes and can count shared pages twice or miss brief peaks. The original launcher-only measurement was discarded. All timed requests succeeded. Zero provider calls, tokens and provider charges. Machine and hosting costs were not measured.

Both technical targets were met in this run. Concurrent throughput fell as cohorts grew. Analysis retrieves scoped rows and computes in memory. Profile larger, more varied corpora and populated briefs before increasing capacity. No extrapolation to concurrent tenants, cold restarts or production traffic is justified.

## Recovery and operations

The probe made an in-memory custom-format pg_dump of the disposable 1,000-row database. It restored 1,527,946 bytes to a separate fresh database with pg_restore and error checking. Dump took 0.591 s and restore 0.954 s. The checks matched one dataset, 1,000 revisions, 1,000 embeddings, 2,140 predictions, 1,000 snapshot members and 11 metrics. Snapshot membership RLS and 384-dimensional vectors survived. The temporary databases were dropped. This checks count parity and selected properties, not every field, role bootstrap or post-disaster service recovery.

- Run **make ops** against the local development database as an operator. It prints aggregate queue states, retained processed totals and retries. It exits nonzero for a queued item older than ten minutes, expired running lease or at least two retained failures of one kind. Inspect individual jobs through their authorized workspaces. No hosted paging service is configured.
- Release container health probes check the web root, API readiness and worker liveness. Use **docker compose -f compose.release.yaml ps -a** and **docker compose -f compose.release.yaml logs --tail 50 app**. A migration container exiting zero is expected. API telemetry emits route templates, HTTP status and elapsed milliseconds. The load probe measures complete response latency. Query text and review bodies do not belong in logs.
- Preserve the previous image tag and an owner-approved snapshot before any upgrade. Stop writes during backup. Restart the previous compatible build for rollback. For incompatible schema changes restore into a separate database, reconcile deletion requests, reapply roles, verify counts and tenant access, then switch only after approval. Do not overwrite the original database. This release adds no migration beyond M5.
- Recovery is best effort. RPO is the time since the last permitted backup and is unbounded without one. RTO is uncommitted. No scheduled backup or retention automation exists. The drill persists no archive. Track the existing 90-day corpus target manually and remove obsolete exports and backups separately. Reimport only authorized synthetic sources.

## Threat model and checks

| Risk | Control exercised or inspected | Remaining risk |
|---|---|---|
| Tenant crossover | Scoped IDs, RLS, composite FKs, foreign workspace and viewer denial, source revocation and purge tests | Browser uses one local owner. Production identity and invitation flows are unverified. |
| Request forgery and embedding | Exact host and local header checks, origin checks on writes, cross-origin denial test, framing and referrer headers | Local processes can act as the demo owner. The stack lacks production TLS and full browser security policy. |
| Untrusted content and private data | Synthetic-only policy, bounded uploads, redaction, typed queries, parameterized SQL, React escaping, CSV formula guards, no URL fetching | Pattern matching can miss PII. Source attestation is a human assertion. Poisoned labels or samples can bias results. |
| Prompt injection and spending | Fixed metric functions, quote and ID validation, per-process copilot cap, no external generator | Retrieval can be irrelevant. No general public API quota or distributed abuse control. |
| Data loss and deletion | Disposable restore, reviewed audit metadata, owner-confirmed asynchronous purge, shared-revision and deletion tests | Earlier exports, external backups and already open tabs cannot be recalled. |
| Dependencies and credentials | npm production dependency audit, pip-audit on platform-applicable locked packages, detect-secrets on tracked files | Point-in-time checks omit image OS packages, untracked files and Git history. Public registries receive package metadata only. |

**Audit result.** No known vulnerabilities reported by the two package audits in the local run. The scanner exceptions are exact per-file fingerprints of disposable example URLs, manifest digests, model checksums and evaluation identifiers. Review a new match before adding any exception. Local checks cannot certify production security.

## Components and rights

The fictional fixture and authored examples are governed by the [permission register](data_register.md) and manifests. Keep demonstration exports internal. The optional encoder's license, attribution and pin are in the [model card](model_card.md). The release image includes no MiniLM weights. [Python lock](../uv.lock) and [web lock](../apps/web/package-lock.json) identify third-party versions. Preserve package notices in installations and images, including PostgreSQL, pgvector, Node, Python and bundled dependencies. No project-wide redistribution license or public data grant is assumed. Obtain owner clearance before public distribution.
