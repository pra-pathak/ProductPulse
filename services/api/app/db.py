import os

import psycopg


def ready() -> bool:
    try:
        with psycopg.connect(
            os.environ["DATABASE_URL"],
            connect_timeout=3,
            options="-c statement_timeout=3000",
        ) as db:
            return db.execute(
                "SELECT '[1,2]'::vector <-> '[1,2]'::vector"
            ).fetchone() == (0.0,)
    except (KeyError, psycopg.Error):
        return False
