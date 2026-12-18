# ProductPulse

**M6 / Local synthetic release.** Create workspaces, register fictional products and sources, preview redacted rows, confirm an import and track the worker. The read-only demo samples the bundled fictional CSV. New imports receive versioned intent, sentiment, embedding, topic and discovery outputs. Explore versioned snapshots, review redacted feedback, compare aligned samples and investigate weekly trends. Create decision briefs from a snapshot, pin reviews and metrics, score human estimates, export permitted briefs and delete data from Settings. Ask scoped questions in Copilot, place reviewed briefs on the Roadmap and review experimental weekly signals in Trends. Generation is disabled. Production sign-in and hosting remain outside this build.

**New owner or coding agent? Start with [M6 handoff](docs/M6_HANDOFF.md)** for remaining work, a copyable prompt and verification steps.

[Master plan](docs/PRODUCTPULSE_MASTER_PLAN.md) · [Checkpoint](docs/checkpoint.md) · [Product scope](docs/prd.md) · [Architecture](docs/adr/README.md) · [Permissions](docs/data_register.md) · [Label guide](docs/methodology.md) · [Demo](docs/demo_script.md)

## Container demo

[Watch the captioned walkthrough](docs/media/ProductPulse.mp4) · [Portfolio case study](docs/portfolio.md) · [Technical checks](docs/release.md) · [Pending usability study](docs/validation.md)

Use Docker Desktop with Linux containers. Copy .env.example to .env once on a fresh checkout. Keep the existing file on upgrades.

```sh
docker compose -f compose.release.yaml build migrate
docker compose -f compose.release.yaml up -d --wait
```

Open [the local demo](http://127.0.0.1:3000). This separate project uses the offline lexical fallback. Use fictional feedback only. Stop it with **docker compose -f compose.release.yaml down** before using the development server.

## Development quick start

Use Node 24.15.0 with npm, uv 0.12.18 (manages CPython 3.12.14), GNU Make and Docker Compose v2 with Linux containers. Use the repository root. On Windows replace make with mingw32-make and cp with Copy-Item. Copy the environment file **only on first setup**. For an existing M0 checkout follow the [upgrade instructions](docs/M1_HANDOFF.md#upgrade-from-m0).

```sh
cp .env.example .env
make setup
make migrate
make seed-demo
make dev
```

Open [ProductPulse](http://127.0.0.1:3000) using this exact host. The API exposes [liveness](http://127.0.0.1:8000/health/live), [database readiness](http://127.0.0.1:8000/health/ready) and [OpenAPI](http://127.0.0.1:8000/docs). The [worker](http://127.0.0.1:8001/health/live) reports process liveness. Use Ctrl+C to stop foreground processes. Run docker compose down to stop Postgres while retaining its volume.

## Explore the fixture

Follow the [demo](docs/demo_script.md) to import the sample into a fresh workspace. Once analysis is ready, select **Open overview**. The five analysis views share the selected snapshot. Review counts drill down to source rows. Owners can publish new versions through a topic rename, merge or per-review correction. Older versions remain readable.

## Local ML

The included synthetic baseline runs offline. Optionally run **make model-cache** before make dev to download and verify the pinned multilingual encoder. Without cached files the default uses character TF-IDF. **make evaluate** scores the development examples. Read the [model card](docs/model_card.md) and [measured limitations](docs/evaluation_report.md). Neither the fixture nor the classifier is validated on customer data.

## Verify

Stop the dev processes first. Keep Docker running. Tests create and drop randomly named local test databases. Smoke builds Next.js and starts the API, worker and web server on loopback ports 8000, 8001 and 3100.

```sh
make test
cd apps/web
npx playwright install chromium
cd ../..
make smoke
git diff --exit-code -- data
```

The local launcher creates an ephemeral credential for one shared development identity. Anyone with access to this local UI can use that identity. Never expose these ports or use real feedback. The example DB passwords are disposable local defaults. Keep secrets, raw files and participant information outside Git. No paid API or provider key is needed.
