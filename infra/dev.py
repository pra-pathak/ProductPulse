"""Start all three loopback processes. Stop the group if one exits."""

import os
import secrets
import subprocess
import sys
import time
from contextlib import ExitStack

release = "--release" in sys.argv
if release:
    from urllib.parse import urlsplit

    for key in ("DATABASE_URL", "WORKER_DATABASE_URL"):
        connection = urlsplit(os.environ[key])
        if connection.hostname not in ("localhost", "127.0.0.1"):
            raise SystemExit("Release requires local database settings")
        os.environ[key] = connection._replace(
            netloc=connection.netloc.rsplit("@", 1)[0] + "@127.0.0.1:5432"
        ).geturl()
record = "--record" in sys.argv
smoke = "--smoke" in sys.argv or record
stack = ExitStack()
token = secrets.token_urlsafe(48)
processes = []
try:
    if smoke:
        from test_database import isolated

        stack.enter_context(isolated())
    for command, directory in [
        (
            [sys.executable, "-m", "uvicorn", "app.main:app", "--no-access-log"],
            "services/api",
        ),
        ([sys.executable, "-m", "worker.runner"], "services/worker"),
        (
            [
                "node",
                "node_modules/next/dist/bin/next",
                "start" if release else "dev",
                "--hostname",
                "0.0.0.0" if release else "127.0.0.1",
                "--port",
                "3000",
            ],
            "apps/web",
        ),
    ]:
        env = os.environ.copy()
        for key in (
            "MIGRATION_DATABASE_URL",
            "POSTGRES_PASSWORD",
            "LLM_API_KEY",
            "PULSE_DEV_TOKEN",
        ):
            env.pop(key, None)
        if directory != "services/worker":
            env["PULSE_DEV_TOKEN"] = token
            env.pop("WORKER_DATABASE_URL", None)
        if directory != "services/api":
            env.pop("DATABASE_URL", None)
        env.pop("PULSE_COMPOSE_SMOKE", None)
        env["PULSE_RECORD"] = "1" if record else "0"
        if smoke and directory == "apps/web":
            for _ in range(100):
                import socket

                with socket.socket() as sock:
                    if not sock.connect_ex(("127.0.0.1", 8000)):
                        break
                time.sleep(0.1)
            if any(p.poll() is not None for p in processes):
                raise RuntimeError("API or worker exited")
            subprocess.run(
                ["node", "node_modules/@playwright/test/cli.js", "test"],
                cwd=directory,
                env=env,
                check=True,
            )
            sys.exit(0)
        processes.append(subprocess.Popen(command, cwd=directory, env=env))
    while all(p.poll() is None for p in processes):
        time.sleep(0.5)
    raise SystemExit("Development process exited")
except KeyboardInterrupt:
    pass
finally:
    for process in processes:
        if process.poll() is None:
            process.terminate()
        process.wait()

    stack.close()
