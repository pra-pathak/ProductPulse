"""Start all three loopback processes. Stop the group if one exits."""

import os
import subprocess
import sys
import time

processes = []
try:
    for command, directory in [
        ([sys.executable, "-m", "uvicorn", "app.main:app"], "services/api"),
        ([sys.executable, "-m", "worker.runner"], "services/worker"),
        (
            [
                "node",
                "node_modules/next/dist/bin/next",
                "dev",
                "--hostname",
                "127.0.0.1",
                "--port",
                "3000",
            ],
            "apps/web",
        ),
    ]:
        env = os.environ.copy()
        if directory == "apps/web":
            for key in (
                "DATABASE_URL",
                "MIGRATION_DATABASE_URL",
                "POSTGRES_PASSWORD",
                "LLM_API_KEY",
            ):
                env.pop(key, None)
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
