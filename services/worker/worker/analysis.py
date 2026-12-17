"""Process one fenced model run. Never publish partial outputs."""

import hashlib
import json
import logging
import os
import platform
import time
from pathlib import Path
from threading import Event, Thread

import psycopg
import sklearn
from productpulse_ml.encoder import CACHE, FILES, REVISION
from productpulse_ml.pipeline import ARTIFACT, SEED, analyze, digest, keyword
from psycopg.types.json import Jsonb
from worker.job_store import connect


def scoped(db, lease):
    db.execute("select set_config('pulse.workspace',%s,true)", (str(lease["wid"]),))
    return db.execute(
        """select dataset_id from model_runs where workspace_id=%(wid)s and id=%(rid)s
        and state='running' and attempt=%(fence)s and lease_until>clock_timestamp() for update""",
        lease,
    ).fetchone()


def inputs(db, wid, dataset):
    rows = db.execute(
        """select r.id,r.body->>'text' as text,s.permission_manifest as rights,d.checksum
       from feedback_dataset m join datasets d on (d.workspace_id,d.id)=(m.workspace_id,m.dataset_id)
       join feedback_revisions r on (r.workspace_id,r.id)=(m.workspace_id,m.revision_id)
       join feedback f on (f.workspace_id,f.id)=(m.workspace_id,m.feedback_id)
       join sources s on (s.workspace_id,s.id)=(f.workspace_id,f.source_id)
       where m.workspace_id=%s and m.dataset_id=%s order by r.id""",
        (wid, dataset),
    ).fetchall()
    if not rows or any(
        not (r["rights"].get("analyze") and r["rights"].get("attested")) for r in rows
    ):
        raise PermissionError
    return rows


def heartbeat(lease, stop):
    while not stop.wait(45):
        try:
            with connect() as db:
                if not scoped(db, lease):
                    return
                db.execute(
                    "update model_runs set lease_until=clock_timestamp()+interval '5 minutes',updated_at=now() where workspace_id=%s and id=%s",
                    (lease["wid"], lease["rid"]),
                )
        except psycopg.OperationalError:
            logging.getLogger(__name__).warning("Analysis heartbeat interrupted")


def process(lease):
    wid, rid = lease["wid"], lease["rid"]
    with connect() as db:
        run = scoped(db, lease)
        if not run:
            return
        dataset = run["dataset_id"]
        rows = inputs(db, wid, dataset)
    requested = os.getenv("PULSE_ENCODER", "auto")
    mode = requested
    if requested == "auto":
        mode = (
            "minilm" if all((CACHE / name).is_file() for name in FILES) else "lexical"
        )
    manifest = json.loads(
        (
            Path(__file__).resolve().parents[3] / "data/manifests/annotations_v1.json"
        ).read_text(encoding="utf8")
    )
    artifact = digest(ARTIFACT)
    if artifact != manifest["artifact_sha256"]:
        raise ValueError("Baseline mismatch")
    started = time.monotonic()
    stop = Event()
    thread = Thread(target=heartbeat, args=(lease, stop), daemon=True)
    thread.start()
    try:
        outputs = analyze([r["text"] for r in rows], mode)
    finally:
        stop.set()
        thread.join(6)
    config = {
        "encoder": mode,
        "revision": REVISION if mode == "minilm" else "char-tfidf-v1",
        "requested": requested,
        "seed": SEED,
        "taxonomy": "grocery-v1",
        "preprocessing": "synthetic-v1",
        "model": "tfidf-ovr-v1",
        "pipeline_sha256": digest(ARTIFACT.with_name("pipeline.py")),
        "encoder_sha256": digest(ARTIFACT.with_name("encoder.py")),
        "taxonomy_rule": "keyword_then_margin_0.15",
        "clusters": len({group for _, _, group in outputs if group >= 0}),
        "unique_inputs": len({row["text"] for row in rows}),
        "dataset_sha256": rows[0]["checksum"],
        "training_sha256": manifest["checksum_sha256"],
        "cluster": "kmeans-unique-v1",
        "sklearn": sklearn.__version__,
        "python": platform.python_version(),
        "runtime_seconds": round(time.monotonic() - started, 4),
    }
    with connect() as db:
        if not scoped(db, lease):
            return
        if rows != inputs(db, wid, dataset):
            raise PermissionError
        with db.cursor() as cur:
            for start in range(0, len(rows), 250):
                predictions, topics, vectors, clusters = [], [], [], []
                for row, (pred, vector, group) in zip(
                    rows[start : start + 250], outputs[start : start + 250], strict=True
                ):
                    key = (wid, rid, row["id"])
                    for label in pred["intents"]:
                        predictions.append((*key, "intent", label))
                    predictions.append((*key, "sentiment", pred["sentiment"]))
                    for topic in pred["topics"]:
                        origin = (
                            "abstained"
                            if topic == "unknown"
                            else ("keyword" if keyword(row["text"]) else "tfidf")
                        )
                        topics.append((*key, "grocery-v1", topic, origin))
                    clusters.append((*key, group))
                    vectors.append(
                        (
                            *key,
                            json.dumps(vector.tolist()),
                            hashlib.sha256(row["text"].encode()).hexdigest(),
                        )
                    )
                cur.executemany(
                    "insert into predictions(workspace_id,model_run_id,feedback_revision_id,task,label) values(%s,%s,%s,%s,%s)",
                    predictions,
                )
                cur.executemany(
                    "insert into topic_assignments(workspace_id,model_run_id,feedback_revision_id,taxonomy_version,topic,origin) values(%s,%s,%s,%s,%s,%s)",
                    topics,
                )
                cur.executemany(
                    "insert into embeddings(workspace_id,model_run_id,feedback_revision_id,embedding,input_hash) values(%s,%s,%s,%s::vector,%s)",
                    vectors,
                )
                cur.executemany(
                    "insert into cluster_members(workspace_id,model_run_id,feedback_revision_id,cluster_id) values(%s,%s,%s,%s)",
                    clusters,
                )
        db.execute(
            """update model_runs set state='ready',config=%s,artifact_hash=%s,processed=%s,unknown_count=%s,
            ended_at=now(),updated_at=now() where workspace_id=%s and id=%s""",
            (
                Jsonb(config),
                artifact,
                len(rows),
                sum(int(p["outlier"]) for p, _, _ in outputs),
                wid,
                rid,
            ),
        )


def run_next():
    with connect() as db:
        lease = db.execute("select * from claim_model()").fetchone()
    if not lease:
        return False
    try:
        process(lease)
    except psycopg.OperationalError:
        raise
    except Exception as exc:  # noqa: BLE001 - record safe error at job boundary
        code = "analysis_failed"
        if isinstance(exc, PermissionError):
            code = "permission_denied"
        elif isinstance(exc, (FileNotFoundError, ValueError, ImportError)):
            code = "model_unavailable"
        logging.getLogger(__name__).error(
            "Analysis interrupted (%s)", type(exc).__name__
        )
        with connect() as db:
            if scoped(db, lease):
                db.execute(
                    """update model_runs set state='failed',error_code=%s,ended_at=now(),updated_at=now()
                    where workspace_id=%s and id=%s""",
                    (code, lease["wid"], lease["rid"]),
                )
    return True
