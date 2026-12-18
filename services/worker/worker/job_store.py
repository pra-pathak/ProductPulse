"""Lease a job, then commit progress and feedback together, one batch at a time."""

import logging
import os
import time

import psycopg
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb


def connect():
    return psycopg.connect(
        os.environ["WORKER_DATABASE_URL"], row_factory=dict_row, connect_timeout=5
    )


def claim():
    with connect() as db:
        if (
            db.execute("select current_user").fetchone()["current_user"]
            != "pulse_worker"
        ):
            raise RuntimeError("Invalid worker role")
        return db.execute("select * from claim_import()").fetchone()


def scope(db, lease):
    db.execute("select set_config('pulse.workspace',%s,true)", (str(lease["wid"]),))
    return db.execute(
        """select dataset_id from jobs where workspace_id=%(wid)s and id=%(jid)s
        and state='running' and attempt=%(fence)s and lease_until>now() for update""",
        lease,
    ).fetchone()


def store(db, wid, dataset, row):
    sid = row["source"]
    body = row["body"]
    key = (wid, sid, row["fingerprint"])
    existing = db.execute(
        """select id,body,revision from feedback where workspace_id=%s
        and source_id=%s and fingerprint=%s for update""",
        key,
    ).fetchone()
    if not existing:
        record = db.execute(
            """insert into feedback(workspace_id,source_id,fingerprint,external_id,revision,body)
            values(%s,%s,%s,%s,1,%s) returning id,revision""",
            (*key, row["external_id"], Jsonb(body)),
        ).fetchone()
        outcome = "inserted"
    elif existing["body"] != body:
        record = db.execute(
            """update feedback set body=%s,revision=revision+1,updated_at=now()
            where workspace_id=%s and id=%s returning id,revision""",
            (Jsonb(body), wid, existing["id"]),
        ).fetchone()
        outcome = "updated"
    else:
        record = existing
        outcome = "duplicates"
    if outcome != "duplicates":
        db.execute(
            """insert into feedback_revisions(workspace_id,feedback_id,revision,body)
            values(%s,%s,%s,%s)""",
            (wid, record["id"], record["revision"], Jsonb(body)),
        )
    db.execute(
        """insert into feedback_dataset(workspace_id,dataset_id,feedback_id,row_number,revision_id)
            select %s,%s,%s,%s,id from feedback_revisions where workspace_id=%s and feedback_id=%s and revision=%s
            on conflict(dataset_id,feedback_id) do update set revision_id=excluded.revision_id""",
        (wid, dataset, record["id"], row["row"], wid, record["id"], record["revision"]),
    )
    return outcome


def batch(lease, size=200):
    with connect() as db:
        job = scope(db, lease)
        if not job:
            return False
        wid, jid = lease["wid"], lease["jid"]
        # Serialize writes to the same tenant to avoid competing upserts.
        db.execute("select pg_advisory_xact_lock(hashtextextended(%s,0))", (str(wid),))
        rows = db.execute(
            """select payload from staging where workspace_id=%s and job_id=%s
            order by row_number limit %s""",
            (wid, jid, size),
        ).fetchall()
        permitted = {
            str(r["id"])
            for r in db.execute(
                """select id from sources where workspace_id=%s
            and permission_manifest @> '{"analyze":true,"attested":true}'""",
                (wid,),
            )
        }
        counts = {"inserted": 0, "updated": 0, "duplicates": 0}
        for r in rows:
            row = r["payload"]
            if row["source"] not in permitted:
                raise PermissionError
            counts[store(db, wid, job["dataset_id"], row)] += 1
        if rows:
            db.execute(
                "delete from staging where workspace_id=%s and job_id=%s and row_number<=%s",
                (wid, jid, rows[-1]["payload"]["row"]),
            )
        result = db.execute(
            """update import_jobs set inserted=inserted+%s,updated=updated+%s,duplicates=duplicates+%s,
            updated_at=now() where workspace_id=%s and job_id=%s returning rejected,seen=inserted+updated+duplicates+rejected as done""",
            (counts["inserted"], counts["updated"], counts["duplicates"], wid, jid),
        ).fetchone()
        state = (
            ("partial" if result["rejected"] else "succeeded")
            if result["done"]
            else "running"
        )
        db.execute(
            """update jobs set state=%s,heartbeat_at=clock_timestamp(),updated_at=now(),
            lease_until=clock_timestamp()+interval '60 seconds' where workspace_id=%s and id=%s""",
            (state, wid, jid),
        )
        if result["done"]:
            db.execute(
                "insert into model_runs(workspace_id,dataset_id) values(%s,%s)",
                (wid, job["dataset_id"]),
            )
        return not result["done"]


def fail(lease, permanent=False):
    with connect() as db:
        if scope(db, lease):
            db.execute(
                """update jobs set state=%s,error_code=%s,available_at=now()+attempt*interval '5 seconds'
                where workspace_id=%s and id=%s""",
                (
                    "failed" if permanent or lease["fence"] >= 3 else "queued",
                    "permission_denied" if permanent else "processing_failed",
                    lease["wid"],
                    lease["jid"],
                ),
            )


def purge():
    with connect() as db:
        return db.execute("select purge_next() as done").fetchone()["done"]


def consume():
    from worker.analysis import run_next

    while True:
        try:
            if purge():
                continue
            analyzed = run_next()
            lease = claim()
            if not lease:
                if not analyzed:
                    time.sleep(1)
                continue
            try:
                while batch(lease):
                    pass
            except Exception as exc:  # noqa: BLE001 - rollback and bound retries at the job boundary
                logging.getLogger(__name__).error(
                    "Import interrupted (%s)", type(exc).__name__
                )
                fail(lease, isinstance(exc, PermissionError))
        except psycopg.Error:
            logging.getLogger(__name__).warning("Queue unavailable")
            time.sleep(3)
