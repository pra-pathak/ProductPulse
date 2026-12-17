# M0 checkpoint · 17 December 2026
**Technical checks passed locally. Participant bookings remain open. M1 has not started.**

## Changelog
- PP-001 initialized main against the empty supplied remote. Added the original plan, scope, locked development environment, loopback services, web shell and CI workflow.
- PP-002 chose synthetic-only development. See [source register](data_register.md).
- PP-003 generated 1,131 rows for 1,120 IDs with 11 exact repeats, separate template labels and checksummed manifest. See [label guide](methodology.md).
- PP-004 recorded [eight decisions](adr/README.md) and [wireflow](prd.md). Five private holds reserved. No participants confirmed or interviewed. No research findings.

## Verification and failures
Windows, Node 24.15.0, Python 3.12.14 and uv 0.12.18. Docker initially offline. Automatic review blocked a command including Desktop startup. After user startup Compose created a fresh healthy database and vector 0.8.1. Repeated extension bootstrap succeeded.

A clean export of staged source with fresh dependency directories and the running local Compose DB passed **mingw32-make setup migrate test seed-demo smoke** after copying .env.example and installing Playwright Chromium. Ruff lint and format, Biome, TypeScript, four pytest tests including actual vector readiness, one Vitest test, production build and two Chromium tests at 360 and 1280 px passed. The fixture test regenerates to a temporary directory and compares bytes, metadata, checksums and injected counts. Hosted Actions has not run.

Initial browser startup lacked build output, then lacked the matching browser revision. Rebuilt and installed Chromium. Fixed Windows wildcard linting with explicit paths and resolved Python lint findings. Switched deprecated TestClient dependency to httpx2. The first dev launch lacked the ASGI attribute. Corrected to app.main:app and probed the launcher on loopback. Web, ready and worker live each returned HTTP 200.

## Scope resolutions and deviations
- §16 asks for migrate and seed-demo now. §17 assigns schemas and import to M1. M0 enables the vector extension only and writes fixture files only. No Alembic application migrations, database seed rows or mock analytics. The shared ML package is empty. Deferred dependencies, configuration and modules enter with their milestones.
- Compose and workflow files live at root and .github/workflows for tool discovery. The API and worker run on the host. Local DB owner credentials are for empty development only. Health paths are unprefixed root probes under §12. Worker liveness is a separate loopback server.
- JSON carries the §6.2 manifest fields with a fixed scenario clock for reproducibility. External processing is disabled, stricter than the illustrative example. No second authorized corpus available.
- The original workspace input is ignored locally once copied to the canonical docs path. Preserve the plan's Markdown hard break. No public deployment, hosted CI result, real data or demonstrated quality.

## Next gate · M1 acceptance only
Confirm discovery participants before closing M0. Review the checkpoint before authorizing M1. M1 must verify schema upgrades and tenant isolation, authenticated workspace/product/source access, attested CSV mapping and redacted preview, explicit commit with reconciled counts and safe errors, duplicate and permission tests, retryable durable jobs, progress UI and working synthetic demo. Reimport must be idempotent.
