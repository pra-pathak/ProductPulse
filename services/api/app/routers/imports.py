import csv
import hashlib
import json
from pathlib import Path
from typing import Annotated, Literal
from uuid import UUID

from app.domain.csv_input import LIMIT, parse, redact
from app.security import Session, Tenant
from fastapi import APIRouter, Form, HTTPException, Response, UploadFile
from psycopg.types.json import Jsonb
from pydantic import BaseModel, Field, StringConstraints

router = APIRouter(prefix="/api/v1")
base = "/workspaces/{wid}"
Name = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)
]


class Workspace(BaseModel):
    name: Name


class Product(Workspace):
    vertical: Name = "quick_commerce"


class Source(BaseModel):
    product_id: UUID
    provider: Name
    permission: Literal["internal fictional fixture"]
    territory_basis: Name = "scenario_metadata"
    channel: Literal["synthetic"]
    display: bool = Field(default=False, strict=True)
    export: bool = Field(default=False, strict=True)
    attested: bool = Field(strict=True)


class Commit(BaseModel):
    preview_token: UUID
    attested: bool = Field(strict=True)


@router.get("/me")
def me(db: Session):
    return db.execute("select actor() as id").fetchone()


@router.get("/workspaces")
def list_spaces(db: Session):
    return db.execute(
        "select id,name from workspaces order by created_at,id"
    ).fetchall()


@router.post("/workspaces", status_code=201)
def create_space(item: Workspace, db: Session):
    space = db.execute(
        "insert into workspaces(id,name,owner_id) values(gen_random_uuid(),%s,actor()) returning id,name",
        (item.name,),
    ).fetchone()
    db.execute("insert into memberships values(%s,actor(),'owner')", (space["id"],))
    return space


@router.get(base + "/products")
def products(wid: UUID, db: Tenant):
    return db.execute(
        "select id,name,vertical from products where workspace_id=%s order by name",
        (wid,),
    ).fetchall()


@router.post(base + "/products", status_code=201)
def product(wid: UUID, item: Product, db: Tenant):
    if redact(item.name) != item.name:
        raise HTTPException(422, "Use a fictional product name")
    return db.execute(
        "insert into products(workspace_id,name,vertical) values(%s,%s,%s) returning id,name,vertical",
        (wid, item.name, item.vertical),
    ).fetchone()


@router.get(base + "/sources")
def sources(wid: UUID, db: Tenant):
    return db.execute(
        """select s.id,s.provider,p.name as product,s.product_id,s.permission_manifest
        from sources s join products p on (p.workspace_id,p.id)=(s.workspace_id,s.product_id)
        where s.workspace_id=%s order by p.name,s.id""",
        (wid,),
    ).fetchall()


@router.post(base + "/sources", status_code=201)
def source(wid: UUID, item: Source, db: Tenant):
    if not item.attested:
        raise HTTPException(403, "Permission required")
    if not db.execute(
        "select id from products where workspace_id=%s and id=%s",
        (wid, item.product_id),
    ).fetchone():
        raise HTTPException(404, "Product unavailable")
    manifest = item.model_dump(mode="json") | {
        "analyze": True,
        "external_processing": False,
        "retention_days": 90,
    }
    return db.execute(
        """insert into sources(workspace_id,product_id,provider,permission_manifest)
        values(%s,%s,%s,%s) returning id,provider""",
        (wid, item.product_id, item.provider, Jsonb(manifest)),
    ).fetchone()


def checked_sources(wid, db, ids):
    available = {s["id"]: s for s in sources(wid, db)}
    selected = [available.get(i) for i in ids]
    if not selected or any(
        not s
        or not s["permission_manifest"].get("analyze")
        or not s["permission_manifest"].get("attested")
        for s in selected
    ):
        raise HTTPException(403, "Source permission required")
    if len({s["product"] for s in selected}) != len(ids):
        raise HTTPException(422, "Select one source per product")
    return selected


@router.post(base + "/imports/preview")
def preview(
    wid: UUID,
    db: Tenant,
    file: UploadFile,
    source_ids: Annotated[list[UUID], Form()],
    attested: Annotated[bool, Form()],
    mapping: Annotated[str, Form()] = "{}",
):
    if not attested:
        raise HTTPException(403, "Permission required")
    selected = checked_sources(wid, db, source_ids)
    names = {s["product"]: s["id"] for s in selected}
    raw = file.file.read(LIMIT + 1)
    if len(raw) > LIMIT:
        raise HTTPException(413, "File exceeds 20 MB")
    try:
        rows, errors, columns = parse(raw, json.loads(mapping), names)
    except OverflowError:
        raise HTTPException(413, "Maximum 50000 rows") from None
    except (UnicodeError, csv.Error, json.JSONDecodeError, RecursionError):
        raise HTTPException(422, "Invalid UTF-8 CSV or mapping") from None
    except ValueError as e:
        raise HTTPException(422, str(e)) from None
    config = {"columns": columns, "sources": {k: str(v) for k, v in names.items()}}
    dates = [r["body"]["published_at"] for r in rows if r["body"]["published_at"]]
    config.update(
        {
            "coverage_start": min(dates, default=None),
            "coverage_end": max(dates, default=None),
            "preprocessing": "synthetic-v1",
        }
    )
    token = db.execute(
        """insert into previews(workspace_id,actor,checksum,mapping,rows,errors,expires_at)
        values(%s,actor(),%s,%s,%s,%s,now()+interval '20 minutes') returning id""",
        (
            wid,
            hashlib.sha256(raw).hexdigest(),
            Jsonb(config),
            Jsonb(rows),
            Jsonb(errors),
        ),
    ).fetchone()
    return {
        "preview_token": token["id"],
        "accepted": len(rows),
        "rejected": len(errors),
        "errors": errors,
        "sample": [
            {"row": r["row"], "source": r["source"], **r["body"]} for r in rows[:20]
        ],
    }


@router.post(base + "/imports", status_code=202)
def commit(wid: UUID, item: Commit, db: Tenant):
    if not item.attested:
        raise HTTPException(403, "Permission required")
    p = db.execute(
        """select * from previews where workspace_id=%s and id=%s and actor=actor()
        and expires_at>now() for update""",
        (wid, item.preview_token),
    ).fetchone()
    if not p:
        raise HTTPException(404, "Preview unavailable or expired")
    selected = checked_sources(
        wid, db, [UUID(v) for v in p["mapping"]["sources"].values()]
    )
    if p["job_id"]:
        return {"job_id": p["job_id"], "replayed": True}
    if not p["rows"]:
        raise HTTPException(422, "No valid records")
    snapshot = {str(s["id"]): s["permission_manifest"] for s in selected}
    dataset = db.execute(
        """insert into datasets(workspace_id,checksum,mapping,permission_snapshot,actor)
       values(%s,%s,%s,%s,actor()) on conflict do nothing returning id""",
        (wid, p["checksum"], Jsonb(p["mapping"]), Jsonb(snapshot)),
    ).fetchone()
    if not dataset:
        job = db.execute(
            """select j.id,d.mapping from datasets d join jobs j on (d.workspace_id,d.id)=(j.workspace_id,j.dataset_id)
          where d.workspace_id=%s and d.checksum=%s""",
            (wid, p["checksum"]),
        ).fetchone()
        if job["mapping"] != p["mapping"]:
            raise HTTPException(409, "File already committed with another mapping")
    else:
        job = db.execute(
            "insert into jobs(workspace_id,dataset_id) values(%s,%s) returning id",
            (wid, dataset["id"]),
        ).fetchone()
        db.execute(
            """insert into import_jobs(workspace_id,job_id,seen,rejected,errors) values(%s,%s,%s,%s,%s)""",
            (
                wid,
                job["id"],
                len(p["rows"]) + len(p["errors"]),
                len(p["errors"]),
                Jsonb(p["errors"]),
            ),
        )
        db.execute(
            """insert into staging(workspace_id,job_id,row_number,payload)
            select %s,%s,(x->>'row')::int,x from previews, lateral jsonb_array_elements(rows) x
            where workspace_id=%s and id=%s""",
            (wid, job["id"], wid, item.preview_token),
        )
    db.execute(
        "update previews set job_id=%s,rows='[]' where workspace_id=%s and id=%s",
        (job["id"], wid, item.preview_token),
    )
    return {"job_id": job["id"], "replayed": not dataset}


@router.get(base + "/jobs/{jid}")
@router.get(base + "/imports/{jid}")
def status(wid: UUID, jid: UUID, db: Tenant):
    job = db.execute(
        """select j.id,j.state,j.attempt,j.error_code,j.dataset_id,i.seen,i.inserted,i.updated,i.duplicates,i.rejected
    from jobs j join import_jobs i on (j.workspace_id,j.id)=(i.workspace_id,i.job_id) where j.workspace_id=%s and j.id=%s""",
        (wid, jid),
    ).fetchone()
    if not job:
        raise HTTPException(404, "Job unavailable")
    job["analysis"] = db.execute(
        """select id,state,processed,unknown_count,error_code,config->>'encoder' as encoder
        from model_runs where workspace_id=%s and dataset_id=%s order by created_at desc,id limit 1""",
        (wid, job["dataset_id"]),
    ).fetchone()
    return job


@router.get(base + "/imports/{jid}/errors")
def report(wid: UUID, jid: UUID, db: Tenant):
    result = db.execute(
        "select errors from import_jobs where workspace_id=%s and job_id=%s", (wid, jid)
    ).fetchone()
    if not result:
        raise HTTPException(404, "Job unavailable")
    return Response(
        "row,reason\n"
        + "".join(f"{e['row']},{e['reason']}\n" for e in result["errors"]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=errors.csv"},
    )


@router.post(base + "/jobs/{jid}/retry", status_code=202)
def retry(wid: UUID, jid: UUID, db: Tenant):
    status(wid, jid, db)
    if not db.execute(
        """update jobs set state='queued',available_at=now(),error_code=null,attempt=0
        where workspace_id=%s and id=%s and state='failed' returning id""",
        (wid, jid),
    ).fetchone():
        raise HTTPException(409, "Only failed jobs can be retried")
    return {"job_id": jid}


@router.get("/demo")
def demo():
    path = Path(__file__).resolve().parents[4] / "data/synthetic/quick_commerce_v1.csv"
    with path.open(encoding="utf8") as stream:
        reader = csv.DictReader(stream)
        return [
            {
                "row": index,
                "product": r["product"],
                "text": redact(r["text"]),
                "rating": r["rating"],
            }
            for index, r in zip(range(8), reader, strict=False)
        ]


@router.post(base + "/jobs/{jid}/analysis/retry", status_code=202)
def retry_analysis(wid: UUID, jid: UUID, db: Tenant):
    db.execute(
        "select id from jobs where workspace_id=%s and id=%s for update", (wid, jid)
    )
    job = status(wid, jid, db)
    if not job["analysis"] or job["analysis"]["state"] != "failed":
        raise HTTPException(409, "Only failed analysis can be retried")
    return db.execute(
        "insert into model_runs(workspace_id,dataset_id) values(%s,%s) returning id,state",
        (wid, job["dataset_id"]),
    ).fetchone()
