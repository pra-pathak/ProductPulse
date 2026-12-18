"""Local operator report. No user, workspace, job or feedback fields are printed."""

import json
import os
from urllib.parse import urlsplit

import psycopg
from psycopg.rows import dict_row


def report():
    url = os.environ["MIGRATION_DATABASE_URL"]
    if urlsplit(url).hostname not in ("localhost", "127.0.0.1"):
        raise SystemExit("Local operator database required")
    with psycopg.connect(url, row_factory=dict_row) as db:
        db.execute("set transaction read only")
        queues = db.execute("""
            with queue as (
                select 'import' as kind,state,attempt,created_at,lease_until from jobs
                union all select 'analysis',state,attempt,created_at,lease_until from model_runs
                union all select 'purge',state,1,created_at,null from purge_jobs)
            select kind,state,count(*) as jobs,sum(greatest(attempt-1,0)) as retries,
            count(*) filter(where (state='running' and lease_until<now())
              or (state='queued' and created_at<now()-interval '10 minutes')) as stale
            from queue group by kind,state order by kind,state""").fetchall()
        rows = db.execute(
            "select coalesce(sum(processed),0) as processed from model_runs where state='ready'"
        ).fetchone()
        alert = any(
            q["stale"] or (q["state"] == "failed" and q["jobs"] >= 2) for q in queues
        )
        print(
            json.dumps(
                {
                    "queues": queues,
                    **rows,
                    "operator_review": alert,
                    "provider_calls": 0,
                }
            )
        )
        return int(alert)


if __name__ == "__main__":
    raise SystemExit(report())
