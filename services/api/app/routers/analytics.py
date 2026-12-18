"""All reads are scoped to one permitted, versioned cohort."""

from datetime import date
from typing import Annotated, Literal
from uuid import UUID

from app.domain.metrics import compare, overview, trends
from app.security import Tenant
from fastapi import APIRouter, HTTPException, Query
from psycopg.types.json import Jsonb
from pydantic import BaseModel, Field

router = APIRouter(prefix="/api/v1/workspaces/{wid}")


class Filters(BaseModel):
    snapshot_id: UUID
    product_ids: list[UUID] = Field(default_factory=list, max_length=50)
    date_from: date | None = None
    date_to_exclusive: date | None = None
    scope: str | None = None
    locale: str | None = None
    channel: str | None = None
    language: str | None = None
    rating: int | None = Field(default=None, ge=0, le=5)
    sentiment: str | None = None
    intent: str | None = None
    topic: str | None = None
    cluster: int | None = None
    q: str | None = Field(default=None, max_length=160)
    sort: Literal["newest", "oldest", "rating"] = "newest"
    cursor: UUID | None = None
    limit: int = Field(default=25, ge=1, le=100)


Params = Annotated[Filters, Query()]


def permitted(db, wid, sid):
    snap = db.execute(
        """select s.id,s.run_id,s.version,s.parent_id,s.labels,s.timezone,s.filters,s.action,s.created_at,
        s.editor,m.dataset_id,m.processed,m.config,m.artifact_hash,d.checksum,w.name as workspace,
        (select id from snapshots x where x.workspace_id=s.workspace_id and x.run_id=s.run_id and x.filters='{}'
         order by version desc limit 1) as latest_id,
        (select role from memberships where workspace_id=s.workspace_id and user_id=actor()) as role
        from snapshots s join model_runs m on (m.workspace_id,m.id)=(s.workspace_id,s.run_id)
        join datasets d on (d.workspace_id,d.id)=(m.workspace_id,m.dataset_id)
        join workspaces w on w.id=s.workspace_id
        where s.workspace_id=%s and s.id=%s and m.state='ready' and d.kind='synthetic'
        and not exists(select from jsonb_object_keys(d.permission_snapshot) k
          where not exists(select from sources src where src.workspace_id=s.workspace_id and src.id=k::uuid
          and src.permission_manifest @> '{"attested":true,"analyze":true}'))""",
        (wid, sid),
    ).fetchone()
    if not snap:
        raise HTTPException(
            404,
            "Snapshot unavailable. It may have been removed. Check membership and source permissions.",
        )
    snap["methodology"] = "review-v1"
    snap["synthetic"] = True
    return snap


@router.get("/snapshots")
def history(wid: UUID, db: Tenant):
    return db.execute(
        """select s.id,s.version,s.created_at,s.action->>'type' as action,s.run_id
        from snapshots s join model_runs m on (m.workspace_id,m.id)=(s.workspace_id,s.run_id)
        join datasets d on (d.workspace_id,d.id)=(m.workspace_id,m.dataset_id)
        where s.workspace_id=%s and m.state='ready' and not exists(
          select from jsonb_object_keys(d.permission_snapshot) k where not exists(
          select from sources src where src.workspace_id=s.workspace_id and src.id=k::uuid
          and src.permission_manifest @> '{"attested":true,"analyze":true}'))
        order by s.created_at desc,s.id desc limit 100""",
        (wid,),
    ).fetchall()


@router.get("/snapshots/{sid}")
def lineage(wid: UUID, sid: UUID, db: Tenant):
    snap = permitted(db, wid, sid)
    snap["metrics"] = db.execute(
        """select id,metric_key,topic,numerator,denominator,value,methodology_version
        from metric_results where workspace_id=%s and snapshot_id=%s order by metric_key,topic""",
        (wid, sid),
    ).fetchall()
    snap["products"] = db.execute(
        """select distinct p.id,p.name from snapshot_members m join products p
        on (m.workspace_id,m.product_id)=(p.workspace_id,p.id)
        where m.workspace_id=%s and m.snapshot_id=%s order by p.name,p.id""",
        (wid, sid),
    ).fetchall()
    snap["options"] = db.execute(
        """select array_agg(distinct coalesce(r.body->>'language','unknown')) languages,
        array_agg(distinct coalesce(r.body->>'locale','unknown')) locales,
        array_agg(distinct r.body->>'service_scope') scopes,min(m.day) as first_day,max(m.day) as last_day,count(*) as members
        from snapshot_members m join feedback_revisions r on (r.workspace_id,r.id)=(m.workspace_id,m.revision_id)
        where m.workspace_id=%s and m.snapshot_id=%s""",
        (wid, sid),
    ).fetchone()
    return snap


def cohort(db, wid, f, drill=False):
    snap = lineage(wid, f.snapshot_id, db)
    if f.date_from and f.date_to_exclusive and f.date_from >= f.date_to_exclusive:
        raise HTTPException(422, "End must be after start.")
    if f.topic and f.topic not in snap["labels"]:
        raise HTTPException(422, "Topic unavailable in this version.")
    if not set(f.product_ids) <= {p["id"] for p in snap["products"]}:
        raise HTTPException(404, "Product unavailable.")
    where = ["m.workspace_id=%s", "m.snapshot_id=%s"]
    args = [wid, f.snapshot_id]
    for clause, value in [
        ("m.product_id=any(%s::uuid[])", f.product_ids or None),
        ("m.day >= %s", f.date_from),
        ("m.day < %s", f.date_to_exclusive),
        ("m.sentiment=%s", f.sentiment),
        ("%s=any(m.intents)", f.intent),
        ("coalesce(r.body->>'language','unknown')=%s", f.language),
        ("coalesce(r.body->>'locale','unknown')=%s", f.locale),
        ("r.body->>'service_scope'=%s", f.scope),
        ("r.body->>'channel'=%s", f.channel),
        ("coalesce((r.body->>'rating')::int,0)=%s", f.rating),
        ("m.cluster_id=%s", f.cluster),
        ("strpos(lower(r.body->>'text'),lower(%s))>0", f.q),
        ("%s=any(m.topics)", f.topic if drill else None),
    ]:
        if value is not None:
            where.append(clause)
            args.append(value)
    order = {
        "newest": "m.day desc nulls last",
        "oldest": "m.day asc nulls last",
        "rating": "rating desc nulls last",
    }[f.sort]
    rows = db.execute(
        """select m.feedback_id,m.revision_id,m.product_id,m.day,m.topics,m.sentiment,m.intents,m.cluster_id,
        (r.body->>'rating')::int as rating,r.body->>'service_scope' as scope,r.body->>'locale' as locale,
        r.body->>'channel' as channel,s.provider,s.permission_manifest->>'territory_basis' as basis
        from snapshot_members m join feedback_revisions r on (r.workspace_id,r.id)=(m.workspace_id,m.revision_id)
        join sources s on (s.workspace_id,s.id)=(m.workspace_id,m.source_id)
        where """
        + " and ".join(where)
        + " order by "
        + order
        + ",m.feedback_id",
        args,
    ).fetchall()
    return snap, rows


def evidence(db, wid, sid, ids):
    if not ids:
        return []
    data = db.execute(
        """select m.feedback_id,m.revision_id,m.day,m.row_number,m.topics,m.intents,m.sentiment,
        m.origin,m.cluster_id,m.source_id,p.name as product,r.revision,r.body,s.provider,
        s.permission_manifest->>'permission' as permission
        from snapshot_members m join feedback_revisions r on (r.workspace_id,r.id)=(m.workspace_id,m.revision_id)
        join sources s on (s.workspace_id,s.id)=(m.workspace_id,m.source_id)
        join products p on (p.workspace_id,p.id)=(m.workspace_id,m.product_id)
        where m.workspace_id=%s and m.snapshot_id=%s and m.feedback_id=any(%s::uuid[])""",
        (wid, sid, ids),
    ).fetchall()
    by_id = {r["feedback_id"]: r for r in data}
    return [by_id[i] for i in ids if i in by_id]


@router.get("/feedback")
def feedback(wid: UUID, db: Tenant, f: Params):
    snap, rows = cohort(db, wid, f, True)
    ids = [r["feedback_id"] for r in rows]
    if f.cursor and f.cursor not in ids:
        raise HTTPException(422, "Cursor outside the current selection.")
    start = ids.index(f.cursor) + 1 if f.cursor else 0
    page = ids[start : start + f.limit]
    return {
        "snapshot": snap,
        "total": len(rows),
        "items": evidence(db, wid, f.snapshot_id, page),
        "next_cursor": page[-1] if page and start + len(page) < len(rows) else None,
    }


@router.get("/feedback/{fid}")
def detail(wid: UUID, fid: UUID, snapshot_id: UUID, db: Tenant):
    snap = permitted(db, wid, snapshot_id)
    rows = evidence(db, wid, snapshot_id, [fid])
    if not rows:
        raise HTTPException(404, "Feedback unavailable.")
    return {"snapshot": snap, "review": rows[0]}


@router.get("/overview")
@router.get("/topics")
def summary(wid: UUID, db: Tenant, f: Params):
    snap, rows = cohort(db, wid, f, True)
    stats = overview(rows, snap["labels"])
    stats["snapshot"] = snap
    focus = f.topic or stats["topics"][0]["key"]
    dates = [r["day"] for r in rows if r["day"]]
    if (
        dates
        and ((f.date_to_exclusive or max(dates)) - (f.date_from or min(dates))).days
        < 3660
    ):
        stats["series"] = trends(rows, focus, f.date_from, f.date_to_exclusive)
    stats["clusters"] = [
        {"id": k, "count": sum(r["cluster_id"] == k for r in rows)}
        for k in sorted({r["cluster_id"] for r in rows})
    ]
    return stats


@router.get("/topics/{key}")
def topic_detail(wid: UUID, key: str, db: Tenant, f: Params):
    snap, rows = cohort(db, wid, f)
    if key not in snap["labels"]:
        raise HTTPException(404, "Topic unavailable.")
    matching = [r for r in rows if key in r["topics"]]
    related = {r["cluster_id"] for r in matching if r["cluster_id"] >= 0}
    counter = [
        r["feedback_id"]
        for r in rows
        if key not in r["topics"] and r["cluster_id"] in related
    ][:2]
    breakdown = []
    for p in snap["products"]:
        sample = [r for r in rows if r["product_id"] == p["id"]]
        if sample:
            breakdown.append(
                {
                    **p,
                    "count": sum(key in r["topics"] for r in sample),
                    "total": len(sample),
                }
            )
    examples = []
    for r in matching:
        group = (r["product_id"], r["sentiment"])
        if group not in [x[0] for x in examples]:
            examples.append((group, r["feedback_id"]))
        if len(examples) == 8:
            break
    return {
        "snapshot": snap,
        "stats": next(
            t for t in overview(rows, snap["labels"])["topics"] if t["key"] == key
        ),
        "products": breakdown,
        "counterexamples": evidence(db, wid, f.snapshot_id, counter),
        "examples": evidence(db, wid, f.snapshot_id, [fid for _, fid in examples]),
        "weeks": trends(rows, key, f.date_from, f.date_to_exclusive)["weeks"],
    }


@router.get("/comparisons")
def comparisons(wid: UUID, db: Tenant, f: Params):
    snap, rows = cohort(db, wid, f)
    products = [
        p for p in snap["products"] if not f.product_ids or p["id"] in f.product_ids
    ]
    return {"snapshot": snap, **compare(rows, snap["labels"], products, f.scope)}


@router.get("/trends")
def weekly(wid: UUID, db: Tenant, f: Params):
    snap, rows = cohort(db, wid, f)
    topic = f.topic or next((k for k in snap["labels"] if k != "unknown"), "unknown")
    return {"snapshot": snap, **trends(rows, topic, f.date_from, f.date_to_exclusive)}


@router.post("/snapshots")
def freeze(wid: UUID, db: Tenant, f: Filters):
    snap, rows = cohort(db, wid, f, True)
    if not rows:
        raise HTTPException(422, "No matching feedback.")
    filters = f.model_dump(
        mode="json", exclude_none=True, exclude={"cursor", "limit", "sort"}
    )
    if f.q:
        raise HTTPException(422, "Clear text search before saving.")
    sid = db.execute(
        """insert into snapshots(workspace_id,run_id,parent_id,version,labels,timezone,filters,action,editor)
        values(%s,%s,%s,%s,%s,%s,%s,'{"type":"selection"}',actor()) returning id""",
        (
            wid,
            snap["run_id"],
            snap["id"],
            snap["version"],
            Jsonb(snap["labels"]),
            snap["timezone"],
            Jsonb(filters),
        ),
    ).fetchone()["id"]
    db.execute(
        """insert into snapshot_members(workspace_id,snapshot_id,feedback_id,revision_id,product_id,source_id,row_number,day,topics,sentiment,intents,origin,cluster_id)
        select workspace_id,%s,feedback_id,revision_id,product_id,source_id,row_number,day,topics,sentiment,intents,origin,cluster_id
        from snapshot_members where workspace_id=%s and snapshot_id=%s and feedback_id=any(%s::uuid[])""",
        (sid, wid, snap["id"], [r["feedback_id"] for r in rows]),
    )
    return {"id": sid, "members": len(rows)}
