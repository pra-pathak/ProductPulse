# M6 owner handoff · 18 December 2026

**Local engineering checks passed. Human validation is pending.** The coordinator will push the local commits. The owner is responsible for the five consented sessions and any later publication decisions.

[Captioned walkthrough · 3 min 37 s](media/ProductPulse.mp4) · [Case study and CV draft](portfolio.md) · [Example export](media/sample-brief.md) · [Load, security and restore report](release.md) · [Usability protocol](validation.md) · [Checkpoint](checkpoint.md)

## Run the container fallback

Use Docker Compose v2 with Linux containers. The first build needs access to the public package registries. Use a local clone with the supplied synthetic fixture. Stop any server already using port 3000. On a fresh checkout copy .env.example to .env once. On Windows PowerShell use Copy-Item. Preserve existing credentials. Use only disposable local settings matching the example database and role names.

```sh
docker compose -f compose.release.yaml build migrate
docker compose -f compose.release.yaml up -d --wait
docker compose -f compose.release.yaml ps -a
```

Open [127.0.0.1:3000](http://127.0.0.1:3000). Click Explore read-only demo for the sample. For the full flow create a new workspace, register the two fictional products with permission, download the fixture, preview and confirm it, then wait for Analysis ready. Follow the [decision workflow](M4_HANDOFF.md) and [question and roadmap walkthrough](M5_HANDOFF.md). The video uses cached MiniLM. Compose explicitly uses lexical mode and has no external runtime model requirement. Cluster IDs and search order may differ.

The release project uses its own database volume. The one-shot migration service exits successfully before app startup. Next.js, API and worker share the app container with separate processes. Only the web port is published to host loopback. Anyone with local access can operate the shared demo owner. Do not forward this port, import real data or deploy this configuration publicly. Stop the release stack with **docker compose -f compose.release.yaml down**. This retains the volume. Stop it before launching make dev.

## Recheck from source

Follow the [README](../README.md) prerequisites. On Windows substitute mingw32-make and npx.cmd. These checks require the local development database on port 55432, even if the separate release project is running.

```sh
make setup migrate test seed-demo
git diff --exit-code -- data
cd apps/web
npx playwright install chromium
cd ../..
make smoke
make audit
make ops
make release-probe
```

The probe builds two disposable synthetic databases. It expects the default Compose database and local pulse administrator. It overwrites evals/results/load_v1.json with new timings. Run the optional **make demo-video** with FFmpeg and Chromium installed to replace the screenshots, synthetic sample export and MP4. The recorder runs against a temporary database. Each recording has new IDs. Use a clean working tree and review generated changes. The [model evaluation](evaluation_report.md) and [M5 evaluation CLI](M5_HANDOFF.md) cover retrieval and detector results.

To exercise the running release stack from the repository root, set PULSE_COMPOSE_SMOKE=1 only for **npm --prefix apps/web run e2e**. The release test creates a synthetic workspace and deletes its test dataset. It leaves the empty workspace in the release volume. Use a disposable release project and clear the variable afterward.

## Prompt for the receiving agent

> Read AGENTS.md and docs/PRODUCTPULSE_MASTER_PLAN.md in full, then check Git status, docs/checkpoint.md and docs/adr. Stay in M6. Review docs/release.md, reproduce the local checks in docs/M6_HANDOFF.md and preserve measured failures. The owner must arrange five consented sessions using docs/validation.md. Do not send invitations, collect real data, spend money or publish anything without authorization. Work only from approved anonymized observations. Report actual paired results, failures, missing observations and iteration decisions. If sessions are unavailable, leave PP-027 open. Keep M0 discovery separate. Review the release checklist and licensing with the owner. Do not claim user impact, human model quality, public deployment or hosted CI without evidence.
