# ProductPulse
A local development scaffold for turning feedback into traceable product decisions. **M0 · synthetic only**. The web shell explains the fixture. There is no import, authentication, inference, analytics or hosted demo.

[Master plan](docs/PRODUCTPULSE_MASTER_PLAN.md) · [Checkpoint](docs/checkpoint.md) · [PRD and wireflow](docs/prd.md) · [Architecture decisions](docs/adr/README.md) · [Permission register](docs/data_register.md) · [Label guide](docs/methodology.md)

## Local setup
Use Node 24.15.0 with npm, uv 0.12.18 (manages CPython 3.12.14), GNU Make and Docker Compose v2 with Linux containers. On Windows use **mingw32-make** in place of make and Copy-Item in place of cp. Run from the repository root. Copy only on first setup. Dependencies and the image require network access initially.

```sh
cp .env.example .env
make setup
make migrate
make seed-demo
make test
make dev
```

Open [the shell](http://127.0.0.1:3000), [API liveness](http://127.0.0.1:8000/health/live), [readiness](http://127.0.0.1:8000/health/ready), [OpenAPI](http://127.0.0.1:8000/docs) and [worker liveness](http://127.0.0.1:8001/health/live). Readiness executes a vector query and returns 503 on failure. Check docker compose ps and repeat make migrate if needed. Stop all foreground processes with Ctrl+C. Run docker compose down to stop Postgres and retain its named volume.

Compose runs only the database. POSTGRES_PASSWORD, DATABASE_URL and MIGRATION_DATABASE_URL must agree with the local pulse database on loopback port 55432. The example uses disposable local credentials. Never reuse them outside development. Other example keys document future defaults only. No provider token or weights required. No private inputs in this OneDrive checkout, including ignored paths.

## Reproduce the checkpoint
Setup installs uv.lock and apps/web/package-lock.json and waits for database health. Migration enables vector idempotently. Seeding rewrites the fictional CSV, separate labels and [manifest](data/manifests/quick_commerce_v1.json) on disk. It never loads the DB. Test runs lint, format, pytest including readiness, TypeScript and Vitest. For Chromium smoke tests stop dev first and run

```sh
cd apps/web
npx playwright install chromium
cd ../..
make smoke
git diff --exit-code -- data
```

Smoke builds production assets locally and checks two viewport sizes on port 3100. CI repeats the sequence on Ubuntu. The [demo walkthrough](docs/demo_script.md) and [evaluation status](docs/evaluation_report.md) cover only what M0 can demonstrate.
