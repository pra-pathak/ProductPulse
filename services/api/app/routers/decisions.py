from typing import Literal
from uuid import UUID

from app.domain.brief import Brief, Create, Pin, render
from app.domain.csv_input import redact
from app.routers.analytics import permitted
from app.security import Session, Tenant
from fastapi import APIRouter, HTTPException, Response
from psycopg.types.json import Jsonb
from pydantic import BaseModel, Field, ValidationError

router = APIRouter(prefix="/api/v1")
base = "/workspaces/{wid}"
collection = base + "/opportunities"
resource = collection + "/{oid}"


def audit(db, action, target, kind="opportunity"):
    db.execute(
        "insert into audit_events(workspace_id,action,target_type,target_id) values(tenant(),%s,%s,%s)",
        (action, kind, target),
    )


def rights(db, wid, sid, export=False):
    snap = permitted(db, wid, sid)
    sources = db.execute(
        """select k.key as id,k.value as frozen,s.permission_manifest as live
       from datasets d cross join lateral jsonb_each(d.permission_snapshot) k
       left join sources s on s.workspace_id=d.workspace_id and s.id=k.key::uuid
       where d.workspace_id=%s and d.id=%s""",
        (wid, snap["dataset_id"]),
    ).fetchall()
    flags = ["attested", "analyze", "display"]
    if export:
        flags.append("export")
    if not sources or not all(
        (row[t] or {}).get(flag) is True
        for row in sources
        for t in ("live", "frozen")
        for flag in flags
    ):
        raise HTTPException(
            403,
            "Missing source rights. Register and import an authorized fictional fixture in a new workspace.",
        )
    return snap, [r["id"] for r in sources]


def load(db, wid, oid, export=False):
    row = db.execute(
        "select * from opportunities where workspace_id=%s and id=%s for update",
        (wid, oid),
    ).fetchone()
    if not row:
        raise HTTPException(404, "Opportunity removed or unavailable")
    snap, sources = rights(db, wid, row["snapshot_id"], export)
    return row, snap, sources


def pins(db, wid, oid):
    rows = db.execute(
        """select e.id,e.note,e.feedback_revision_id,e.metric_result_id,
    m.source_id,m.feedback_id,m.day,m.row_number,r.body->>'text' as snippet,
    t.metric_key,t.topic,t.numerator,t.denominator,t.value,t.methodology_version
    from evidence_links e left join snapshot_members m on (m.workspace_id,m.snapshot_id,m.revision_id)=
    (e.workspace_id,e.snapshot_id,e.feedback_revision_id)
    left join feedback_revisions r on (r.workspace_id,r.id)=(e.workspace_id,e.feedback_revision_id)
    left join metric_results t on (t.workspace_id,t.snapshot_id,t.id)=(e.workspace_id,e.snapshot_id,e.metric_result_id)
    where e.workspace_id=%s and e.opportunity_id=%s order by e.created_at,e.id""",
        (wid, oid),
    ).fetchall()
    for row in rows:
        if row["snippet"]:
            row["snippet"] = redact(row["snippet"])[:400]
    return rows


def record(db, row, action):
    links = pins(db, row["workspace_id"], row["id"])
    state = row["state_json"] | {
        "pins": [
            {
                k: str(p[k])
                for k in ("feedback_revision_id", "metric_result_id", "note")
                if p[k] is not None
            }
            for p in links
        ]
    }
    db.execute(
        """insert into opportunity_versions(workspace_id,opportunity_id,revision,state_json)
        values(tenant(),%s,%s,%s)""",
        (row["id"], row["revision"], Jsonb(state)),
    )
    audit(db, action, row["id"])
    return row | {"pins": links}


def advance(db, oid, state, action):
    row = db.execute(
        """update opportunities set revision=revision+1,updated_at=clock_timestamp(),
        editor_id=actor(),state_json=%s where workspace_id=tenant() and id=%s returning *""",
        (Jsonb(state), oid),
    ).fetchone()
    return record(db, row, action)


@router.post(collection, status_code=201)
def create(wid: UUID, item: Create, db: Tenant):
    rights(db, wid, item.snapshot_id)
    state = item.model_dump(exclude={"snapshot_id"}) | {"score": item.score}
    row = db.execute(
        """insert into opportunities(workspace_id,snapshot_id,state_json)
        values(%s,%s,%s) returning *""",
        (wid, item.snapshot_id, Jsonb(state)),
    ).fetchone()
    return record(db, row, "created")


@router.get(collection)
def browse(wid: UUID, snapshot_id: UUID, db: Tenant):
    rights(db, wid, snapshot_id)
    rows = db.execute(
        """select * from opportunities where workspace_id=%s and snapshot_id=%s
        order by updated_at desc""",
        (wid, snapshot_id),
    ).fetchall()
    for row in rows:
        row["pins"] = pins(db, wid, row["id"])
        row["history"] = db.execute(
            """select revision,editor_id,created_at,state_json from opportunity_versions
          where workspace_id=%s and opportunity_id=%s order by revision desc""",
            (wid, row["id"]),
        ).fetchall()
    return rows


class Edit(BaseModel, extra="allow"):
    expected_version: int = Field(strict=True, gt=0)


@router.patch(resource)
def update(wid: UUID, oid: UUID, item: Edit, db: Tenant):
    row, _, _ = load(db, wid, oid)
    if row["revision"] != item.expected_version:
        raise HTTPException(409, "Brief changed. Reload before editing.")
    fields = row["state_json"].copy()
    fields.pop("score")
    try:
        brief = Brief.model_validate(fields | item.model_extra)
    except ValidationError:
        raise HTTPException(
            422, "Check required fields, impact, confidence and positive effort."
        ) from None
    return advance(db, oid, brief.model_dump() | {"score": brief.score}, "edited")


@router.post(resource + "/evidence", status_code=201)
def link(wid: UUID, oid: UUID, item: Pin, db: Tenant):
    row, _, _ = load(db, wid, oid)
    target = db.execute(
        """select 1 from snapshot_members where workspace_id=%s and snapshot_id=%s and revision_id=%s
        union all select 1 from metric_results where workspace_id=%s and snapshot_id=%s and id=%s""",
        (
            wid,
            row["snapshot_id"],
            item.feedback_revision_id,
            wid,
            row["snapshot_id"],
            item.metric_result_id,
        ),
    ).fetchone()
    if not target:
        raise HTTPException(404, "Evidence unavailable in this snapshot")
    result = db.execute(
        """insert into evidence_links(workspace_id,snapshot_id,opportunity_id,feedback_revision_id,metric_result_id,note)
        values(%s,%s,%s,%s,%s,%s) returning *""",
        (
            wid,
            row["snapshot_id"],
            oid,
            item.feedback_revision_id,
            item.metric_result_id,
            item.note,
        ),
    ).fetchone()
    advance(db, oid, row["state_json"], "pinned")
    return result


@router.delete(resource + "/evidence/{lid}", status_code=204)
def unlink(wid: UUID, oid: UUID, lid: UUID, db: Tenant):
    row, _, _ = load(db, wid, oid)
    if not db.execute(
        "delete from evidence_links where workspace_id=%s and opportunity_id=%s and id=%s",
        (wid, oid, lid),
    ).rowcount:
        raise HTTPException(404, "Evidence unavailable")
    advance(db, oid, row["state_json"], "unpinned")


@router.get(resource + "/export")
def export_brief(wid: UUID, oid: UUID, db: Tenant, format: Literal["md", "csv"] = "md"):
    row, snap, sources = load(db, wid, oid, True)
    row["pins"] = pins(db, wid, oid)
    if snap["role"] != "owner":
        raise HTTPException(403, "Owner required for export")
    audit(db, "exported", oid)
    return Response(
        render(row, snap, format, sources),
        media_type="text/csv" if format == "csv" else "text/markdown",
        headers={
            "Cache-Control": "no-store",
            "Content-Disposition": f'attachment; filename="brief-{oid}.{format}"',
        },
    )


@router.get(base + "/settings")
def settings(wid: UUID, db: Tenant):
    workspace = db.execute(
        """select w.name,m.role from workspaces w join memberships m on m.workspace_id=w.id
        where w.id=%s and m.user_id=actor()""",
        (wid,),
    ).fetchone()
    workspace["datasets"] = db.execute(
        "select id,created_at,checksum from datasets where workspace_id=%s order by created_at desc",
        (wid,),
    ).fetchall()
    workspace["products"] = db.execute(
        "select name from products where workspace_id=%s", (wid,)
    ).fetchall()
    workspace["sources"] = db.execute(
        "select provider,permission_manifest from sources where workspace_id=%s", (wid,)
    ).fetchall()
    return workspace


class Confirmation(BaseModel):
    confirm: UUID


def enqueue(db, wid, did, item):
    if item.confirm != (did or wid):
        raise HTTPException(422, "Confirm the exact target ID")
    if (
        did
        and not db.execute(
            "select id from datasets where workspace_id=%s and id=%s", (wid, did)
        ).fetchone()
    ):
        raise HTTPException(404, "Dataset unavailable")
    if (
        did
        and db.execute(
            """select 1 from feedback_dataset target join feedback_dataset other
        on other.workspace_id=target.workspace_id and other.feedback_id=target.feedback_id
        where target.workspace_id=%s and target.dataset_id=%s and other.dataset_id<>target.dataset_id
        and other.revision_id is null limit 1""",
            (wid, did),
        ).fetchone()
    ):
        raise HTTPException(
            409,
            "A legacy import shares unversioned feedback. Remove that legacy dataset first or review the entire workspace scope.",
        )
    job = db.execute(
        "insert into purge_jobs(workspace_id,dataset_id) values(%s,%s) returning id,state",
        (wid, did),
    ).fetchone()
    audit(db, "purge_requested", did or wid, "dataset" if did else "workspace")
    return job


@router.delete(base + "/datasets/{did}", status_code=202)
def remove_dataset(wid: UUID, did: UUID, item: Confirmation, db: Tenant):
    return enqueue(db, wid, did, item)


@router.delete(base + "/workspace", status_code=202)
def remove_workspace(wid: UUID, item: Confirmation, db: Tenant):
    return enqueue(db, wid, None, item)


@router.get("/purges/{jid}")
def receipt(jid: UUID, db: Session):
    job = db.execute(
        "select id,state,updated_at from purge_jobs where id=%s and actor_id=actor()",
        (jid,),
    ).fetchone()
    if not job:
        raise HTTPException(404, "Receipt unavailable")
    return job
