import os
from pathlib import Path
from uuid import uuid4

import psycopg
import pytest
from app.main import app
from app.security import identity
from fastapi.testclient import TestClient
from worker.analysis import run_next
from worker.job_store import batch, claim, fail

FIXTURE = Path(__file__).resolve().parents[3] / "data/synthetic/quick_commerce_v1.csv"


@pytest.fixture
def owner(monkeypatch, isolated):
    token = uuid4().hex
    monkeypatch.setenv("PULSE_DEV_TOKEN", token)
    assert TestClient(app).get("/api/v1/me").status_code == 401
    client = TestClient(app, headers={"Authorization": "Bearer " + token})
    response = client.post("/api/v1/workspaces", json={"name": "Integration"})
    assert response.status_code == 201, response.text
    wid = response.json()["id"]
    root = "/api/v1/workspaces/" + wid
    ids = []
    for name in ["Demo Grocery A", "Demo Grocery B"]:
        pid = client.post(root + "/products", json={"name": name}).json()["id"]
        src = {
            "product_id": pid,
            "provider": "fixture",
            "permission": "internal fictional fixture",
            "channel": "synthetic",
            "attested": False,
        }
        assert client.post(root + "/sources", json=src).status_code == 403
        ids.append(
            client.post(root + "/sources", json=src | {"attested": True}).json()["id"]
        )
    yield client, root, ids
    app.dependency_overrides.clear()


def upload(owner, raw, attested=True, mapping="{}"):
    client, root, ids = owner
    return client.post(
        root + "/imports/preview",
        files={"file": ("sample.csv", raw, "text/csv")},
        data={"source_ids": ids, "attested": str(attested).lower(), "mapping": mapping},
    )


def submit(owner, raw):
    client, root, _ = owner
    r = upload(owner, raw)
    assert r.status_code == 200, r.text[:200]
    data = {"preview_token": r.json()["preview_token"], "attested": True}
    assert (
        client.post(root + "/imports", json=data | {"attested": False}).status_code
        == 403
    )
    job = client.post(root + "/imports", json=data)
    assert job.status_code == 202, job.text
    assert client.post(root + "/imports", json=data).json()["replayed"]
    return job.json()["job_id"]


def test_fixture_resume(owner):
    client, root, _ = owner
    raw = FIXTURE.read_bytes()
    jid = submit(owner, raw)
    assert submit(owner, raw) == jid
    first = claim()
    assert str(first["jid"]) == jid
    assert batch(first, 101)
    assert not claim()
    with psycopg.connect(os.environ["MIGRATION_DATABASE_URL"]) as admin:
        admin.execute(
            "update jobs set lease_until=now()-interval '1 second' where id=%s", (jid,)
        )
    second = claim()
    assert not batch(first)
    while batch(second):
        pass
    status = client.get(root + "/imports/" + jid).json()
    assert status["state"] == "succeeded"
    assert (status["seen"], status["inserted"], status["duplicates"]) == (
        1131,
        1120,
        11,
    )
    with psycopg.connect(os.environ["DATABASE_URL"]) as db:
        assert db.execute("select count(*) from products").fetchone() == (0,)
    with psycopg.connect(os.environ["MIGRATION_DATABASE_URL"]) as admin:
        assert admin.execute(
            "select count(*) from feedback_dataset where dataset_id=%s",
            (status["dataset_id"],),
        ).fetchone() == (1120,)
    assert status["analysis"]["state"] == "queued"
    assert run_next()
    result = client.get(root + "/jobs/" + jid).json()["analysis"]
    assert result["state"] == "ready", result
    assert result["processed"] == 1120 and 0 < result["unknown_count"] < 1120
    with psycopg.connect(os.environ["MIGRATION_DATABASE_URL"]) as admin:
        rid = result["id"]
        assert admin.execute(
            "select count(*) from embeddings where model_run_id=%s and vector_dims(embedding)=384",
            (rid,),
        ).fetchone() == (1120,)
        assert admin.execute(
            "select count(distinct feedback_revision_id) from predictions where model_run_id=%s and task='intent'",
            (rid,),
        ).fetchone() == (1120,)
        assert admin.execute(
            "select count(*) from cluster_members where model_run_id=%s and cluster_id=-1",
            (rid,),
        ).fetchone() == (result["unknown_count"],)
        assert (
            admin.execute(
                "select count(*) from topic_assignments where model_run_id=%s", (rid,)
            ).fetchone()[0]
            > 1120
        )
    with psycopg.connect(os.environ["DATABASE_URL"]) as db:
        assert db.execute("select count(*) from model_runs").fetchone() == (0,)
    app.dependency_overrides[identity] = uuid4
    assert client.get(root + "/jobs/" + jid).status_code == 404
    assert client.get(root + "/products").status_code == 404
    assert client.get("/api/v1/workspaces").json() == []


def test_malformed_redaction_and_retry(owner):
    client, root, _ = owner
    raw = b"product,text,rating,external_id\nDemo Grocery A,call +91 9876543210 or demo@example.org,4,T1\nDemo Grocery B,=bad,7,T2\n"
    assert upload(owner, raw, False).status_code == 403
    for bad in (b"", b"\xff", b'product,text\n"oops'):
        assert upload(owner, bad).status_code == 422
    mapped = upload(
        owner,
        b"brand,note\nDemo Grocery A,good",
        mapping='{"product":"brand","text":"note"}',
    )
    assert mapped.json()["accepted"] == 1
    r = upload(owner, raw)
    assert (
        "example.org" not in r.text and "98765" not in r.text and "[redacted]" in r.text
    )
    jid = submit(owner, raw)
    lease = claim()
    fail(lease, permanent=True)
    assert client.post(root + "/jobs/" + jid + "/retry").status_code == 202
    assert not batch(claim())
    status = client.get(root + "/jobs/" + jid).json()
    assert (
        status["state"] == "partial"
        and status["rejected"] == 1
        and status["inserted"] == 1
    )
    assert (
        client.get(root + "/imports/" + jid + "/errors").text
        == "row,reason\n3,invalid_rating\n"
    )
    updated = submit(owner, raw.replace(b"call", b"please call"))
    assert not batch(claim())
    assert client.get(root + "/jobs/" + updated).json()["updated"] == 1


def test_expiry_and_revocation(owner):
    client, root, ids = owner
    raw = b"product,text\nDemo Grocery A,Example"
    token = upload(owner, raw).json()["preview_token"]
    data = {"preview_token": token, "attested": True}
    with psycopg.connect(os.environ["MIGRATION_DATABASE_URL"]) as admin:
        admin.execute("update previews set expires_at=now() where id=%s", (token,))
    assert client.post(root + "/imports", json=data).status_code == 404
    data["preview_token"] = upload(owner, raw).json()["preview_token"]
    with psycopg.connect(os.environ["MIGRATION_DATABASE_URL"]) as admin:
        admin.execute(
            "update sources set permission_manifest='{}' where id=%s", (ids[0],)
        )
    assert client.post(root + "/imports", json=data).status_code == 403
    assert upload(owner, raw).status_code == 403


def test_viewer_and_foreign_source(owner):
    client, root, ids = owner
    wid = root.split("/")[-1]
    other = client.post("/api/v1/workspaces", json={"name": "Separate"}).json()["id"]
    response = upload(
        (client, "/api/v1/workspaces/" + other, ids),
        b"product,text\nDemo Grocery A,hello",
    )
    assert response.status_code == 403
    viewer = uuid4()
    with psycopg.connect(os.environ["MIGRATION_DATABASE_URL"]) as admin:
        admin.execute("insert into users values(%s,%s)", (viewer, str(viewer)))
        admin.execute("insert into memberships values(%s,%s,'viewer')", (wid, viewer))
    app.dependency_overrides[identity] = lambda: viewer
    assert client.get(root + "/products").status_code == 200
    assert (
        client.post(root + "/products", json={"name": "Forbidden"}).status_code == 403
    )
    assert client.get("/api/v1/workspaces/" + other + "/products").status_code == 404
    with psycopg.connect(os.environ["DATABASE_URL"]) as db:
        db.execute(
            "select set_config('pulse.actor',%s,true),set_config('pulse.workspace',%s,true)",
            (str(viewer), other),
        )
        assert db.execute("select count(*) from products").fetchone() == (0,)


def test_missing_model_retry(owner, monkeypatch, tmp_path):
    from productpulse_ml import encoder
    from worker import analysis

    client, root, _ = owner
    jid = submit(owner, b"product,text\nDemo Grocery A,No refund yet")
    assert not batch(claim())
    path = root + "/jobs/" + jid
    monkeypatch.setenv("PULSE_ENCODER", "minilm")
    monkeypatch.setattr(analysis, "CACHE", tmp_path)
    monkeypatch.setattr(encoder, "CACHE", tmp_path)
    encoder.load_encoder.cache_clear()
    assert run_next()
    job = client.get(path).json()
    assert job["state"] == "succeeded" and job["inserted"] == 1
    assert job["analysis"]["error_code"] == "model_unavailable"
    assert client.post(path + "/analysis/retry").status_code == 202
    assert client.post(path + "/analysis/retry").status_code == 409
    monkeypatch.setenv("PULSE_ENCODER", "auto")
    assert run_next()
    retried = client.get(path).json()
    assert retried["analysis"]["state"] == "ready"
    assert retried["analysis"]["encoder"] == "lexical"
    assert retried["analysis"]["id"] != job["analysis"]["id"]
    assert retried["inserted"] == 1 and not run_next()
