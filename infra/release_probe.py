"""Loopback release exercise. Only runs on freshly created synthetic databases."""

import csv
import io
import json
import math
import os
import platform
import secrets
import socket
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack
from pathlib import Path
from urllib.parse import urlsplit
from uuid import uuid4

import httpx2
import psutil
import psycopg
from psycopg import sql
from test_database import isolated


def sample(n):
    with Path("data/synthetic/quick_commerce_v1.csv").open(encoding="utf8") as file:
        header, *rows = csv.reader(file)
    buf = io.StringIO()
    out = csv.writer(buf)
    out.writerow(header)
    for i in range(n):
        out.writerow([f"trial-{i}", *rows[i % len(rows)][1:]])
    return buf.getvalue().encode()


def restore():
    admin = os.environ["MIGRATION_DATABASE_URL"]
    db = urlsplit(admin).path[1:]
    assert db.startswith("pulse_test_")
    dest = "pulse_restore_" + uuid4().hex
    cmd = ["docker", "compose", "exec", "-T", "db"]
    with psycopg.connect(admin, autocommit=True) as conn:
        conn.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(dest)))
        try:
            start = time.perf_counter()
            dump = subprocess.run(
                [*cmd, "pg_dump", "-U", "pulse", "-Fc", db],
                stdout=subprocess.PIPE,
                check=True,
            ).stdout
            ready = time.perf_counter()
            subprocess.run(
                [*cmd, "pg_restore", "-U", "pulse", "--exit-on-error", "-d", dest],
                input=dump,
                check=True,
            )
            elapsed = time.perf_counter() - ready
            checks = {}
            with psycopg.connect(
                urlsplit(admin)._replace(path="/" + dest).geturl()
            ) as restored:
                for table in (
                    "datasets",
                    "feedback_revisions",
                    "embeddings",
                    "predictions",
                    "snapshot_members",
                    "metric_results",
                ):
                    query = sql.SQL("select count(*) from {}").format(
                        sql.Identifier(table)
                    )
                    checks[table] = restored.execute(query).fetchone()[0]
                    assert (
                        checks[table] > 0
                        and checks[table] == conn.execute(query).fetchone()[0]
                    )
                assert restored.execute(
                    "select relrowsecurity from pg_class where oid='snapshot_members'::regclass"
                ).fetchone()[0]
                assert (
                    restored.execute(
                        "select vector_dims(embedding) from embeddings limit 1"
                    ).fetchone()[0]
                    == 384
                )
            return {
                "dump_seconds": round(ready - start, 3),
                "restore_seconds": round(elapsed, 3),
                "bytes": len(dump),
                "verified_counts": checks,
            }
        finally:
            conn.execute(sql.SQL("DROP DATABASE {}").format(sql.Identifier(dest)))


def stats(samples):
    values = sorted(samples)
    return {
        "n": len(values),
        "p50_ms": round(values[math.ceil(len(values) * 0.5) - 1], 2),
        "p95_ms": round(values[math.ceil(len(values) * 0.95) - 1], 2),
    }


def run(n):
    with isolated(), ExitStack() as stack:
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = str(sock.getsockname()[1])
        token = secrets.token_hex(32)

        def launch(command, directory, role):
            env = os.environ.copy()
            for k in (
                "DATABASE_URL",
                "WORKER_DATABASE_URL",
                "MIGRATION_DATABASE_URL",
                "POSTGRES_PASSWORD",
                "LLM_API_KEY",
                "PULSE_DEV_TOKEN",
            ):
                env.pop(k, None)
            env[role] = os.environ[role]
            if role == "DATABASE_URL":
                env["PULSE_DEV_TOKEN"] = token
            p = subprocess.Popen(
                [sys.executable, "-m", *command], cwd=directory, env=env
            )
            stack.callback(p.wait)
            stack.callback(p.terminate)
            return p

        api = launch(
            [
                "uvicorn",
                "app.main:app",
                "--port",
                port,
                "--no-access-log",
                "--log-level",
                "warning",
            ],
            "services/api",
            "DATABASE_URL",
        )
        client = stack.enter_context(
            httpx2.Client(
                base_url="http://127.0.0.1:" + port,
                headers={"Authorization": "Bearer " + token},
                timeout=90,
                trust_env=False,
            )
        )
        for _ in range(300):
            if api.poll() is not None:
                raise RuntimeError("API failed")
            try:
                if client.get("/health/ready").is_success:
                    break
            except httpx2.ConnectError:
                pass
            time.sleep(0.1)
        root = "/api/v1/workspaces"

        def post(path, body):
            return client.post(root + path, json=body).raise_for_status().json()

        root += "/" + post("", {"name": "Synthetic load"})["id"]
        ids = []
        for name in ("Demo Grocery A", "Demo Grocery B"):
            pid = post("/products", {"name": name})["id"]
            ids.append(
                post(
                    "/sources",
                    {
                        "product_id": pid,
                        "provider": "fixture",
                        "channel": "synthetic",
                        "permission": "internal fictional fixture",
                        "display": True,
                        "export": True,
                        "attested": True,
                    },
                )["id"]
            )
        data = sample(n)
        start = time.perf_counter()
        preview = (
            client.post(
                root + "/imports/preview",
                files={"file": ("load.csv", data, "text/csv")},
                data={"source_ids": ids, "attested": "true"},
            )
            .raise_for_status()
            .json()
        )
        job = post(
            "/imports", {"preview_token": preview["preview_token"], "attested": True}
        )
        worker = launch(
            ["worker.runner", "--port", "0"], "services/worker", "WORKER_DATABASE_URL"
        )
        process = psutil.Process(worker.pid)
        rss = 0
        while time.perf_counter() - start < 1200:
            rss = max(
                rss,
                sum(
                    p.memory_info().rss
                    for p in [process, *process.children(recursive=True)]
                ),
            )
            state = (
                client.get(root + "/jobs/" + job["job_id"]).raise_for_status().json()
            )
            model = state.get("analysis") or {}
            if model.get("state") == "ready":
                break
            if state["state"] == "failed" or model.get("state") == "failed":
                raise RuntimeError("Pipeline failed")
            time.sleep(0.3)
        else:
            raise TimeoutError
        seconds = time.perf_counter() - start
        assert state["inserted"] == model["processed"] == n
        sid = client.get(root + "/snapshots").raise_for_status().json()[0]["id"]
        endpoints = ["overview", "feedback", "comparisons", "trends", "opportunities"]

        def read(path):
            then = time.perf_counter()
            response = client.get(
                root + "/" + path, params={"snapshot_id": sid}
            ).raise_for_status()
            elapsed = (time.perf_counter() - then) * 1000
            if path == "overview":
                assert response.json()["count"] == n
            return elapsed

        cold = [read(e) for e in endpoints]
        warm = {e: stats([read(e) for _ in range(12)]) for e in endpoints}
        with ThreadPoolExecutor(4) as pool:
            then = time.perf_counter()
            parallel = list(pool.map(read, endpoints * 8))
            rps = len(parallel) / (time.perf_counter() - then)
        result = {
            "rows": n,
            "encoder": model["encoder"],
            "preview_to_ready_s": round(seconds, 2),
            "reviews_per_second": round(n / seconds, 2),
            "sampled_worker_peak_MiB": round(rss / 2**20, 1),
            "first_read": stats(cold),
            "warm": warm,
            "four_clients": stats(parallel),
            "concurrent_rps": round(rps, 2),
        }
        if n == 1000:
            result["backup"] = restore()
        print(json.dumps(result), flush=True)
        return result


if __name__ == "__main__":
    report = {
        "run_id": uuid4().hex,
        "system": platform.system(),
        "cpu": platform.processor(),
        "threads": os.cpu_count(),
        "memory_GiB": round(psutil.virtual_memory().total / 2**30, 1),
        "dataset": "quick_commerce_v1 cycled with unique IDs",
        "provider_calls": 0,
        "uncertainty": "One run per size. First read per route, warm DB pages possible. Four concurrent requests with one identity. Repeated texts. Polling samples summed process-tree RSS (shared pages can be counted twice).",
        "runs": [run(n) for n in (1000, 10000)],
    }
    Path("evals/results/load_v1.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf8"
    )
