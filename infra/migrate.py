"""Local bootstrap only. Tenant schema and Alembic belong to M1."""

import os

import psycopg

with psycopg.connect(os.environ["MIGRATION_DATABASE_URL"], connect_timeout=5) as db:
    db.execute("CREATE EXTENSION IF NOT EXISTS vector")
