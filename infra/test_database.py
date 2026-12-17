"""Run import tests in a newly migrated, disposable PostgreSQL database."""

import os
import subprocess
import sys
from contextlib import contextmanager
from pathlib import Path
from urllib.parse import urlsplit
from uuid import uuid4

import psycopg
import pytest
from psycopg import sql


@contextmanager
def isolated():
    name = "pulse_test_" + uuid4().hex
    admin = os.environ["MIGRATION_DATABASE_URL"]
    if urlsplit(admin).hostname not in ("127.0.0.1", "localhost"):
        pytest.fail("Local DB required")
    with (
        psycopg.connect(admin, autocommit=True) as conn,
        pytest.MonkeyPatch.context() as patch,
    ):
        conn.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(name)))
        try:
            for key in (
                "MIGRATION_DATABASE_URL",
                "DATABASE_URL",
                "WORKER_DATABASE_URL",
            ):
                patch.setenv(
                    key, urlsplit(os.environ[key])._replace(path="/" + name).geturl()
                )
            subprocess.run(
                [sys.executable, "infra/migrate.py"],
                cwd=Path(__file__).resolve().parents[1],
                check=True,
            )
            yield
        finally:
            conn.execute(sql.SQL("DROP DATABASE {}").format(sql.Identifier(name)))
