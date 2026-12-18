"""Local-only role bootstrap and versioned Alembic migration."""

import os

from alembic import command
from alembic.config import Config
from psycopg import sql
from sqlalchemy import create_engine
from sqlalchemy.engine import make_url

url = make_url(os.environ["MIGRATION_DATABASE_URL"])
if url.host not in ("localhost", "127.0.0.1"):
    raise SystemExit("Local database required")
if os.getenv("PULSE_RELEASE") == "1":
    url = url.set(port=5432)
engine = create_engine(url.set(drivername="postgresql+psycopg"))
config = Config()
config.set_main_option("script_location", "services/api/migrations")
with engine.begin() as conn:
    for role, key in [
        ("pulse_api", "DATABASE_URL"),
        ("pulse_worker", "WORKER_DATABASE_URL"),
    ]:
        target = make_url(os.environ[key])
        if target.username != role or not target.password:
            raise SystemExit(f"Update {key} using .env.example")
        db = conn.connection.driver_connection
        if not db.execute(
            "SELECT 1 FROM pg_roles WHERE rolname=%s", (role,)
        ).fetchone():
            db.execute(
                sql.SQL("CREATE ROLE {} LOGIN PASSWORD {}").format(
                    sql.Identifier(role), sql.Literal(target.password)
                )
            )
    config.attributes["connection"] = conn
    command.upgrade(config, "head")
