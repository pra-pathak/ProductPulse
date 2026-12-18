"""Owner edits create a new immutable snapshot and preserve their parent."""

from uuid import UUID, uuid4

from app.domain.csv_input import redact
from app.routers.analytics import permitted
from app.security import Tenant
from fastapi import APIRouter, HTTPException
from psycopg.types.json import Jsonb
from pydantic import BaseModel, Field

router = APIRouter(prefix="/api/v1/workspaces/{wid}")


class Parent(BaseModel):
    snapshot_id: UUID


class Change(BaseModel):
    keys: list[str] = Field(min_length=1, max_length=8)
    name: str = Field(min_length=1, max_length=70)


class Correction(Parent):
    expected_revision_id: UUID
    topics: list[str] = Field(max_length=12)
    new_topic: str | None = Field(default=None, max_length=70)


def current(db, wid, sid):
    db.execute("select pg_advisory_xact_lock(hashtextextended(%s,1))", (str(wid),))
    snap = permitted(db, wid, sid)
    if snap["latest_id"] != sid or snap["filters"]:
        raise HTTPException(409, "Open the latest full version before editing.")
    return snap


def draft(db, wid, did):
    row = db.execute(
        """select snapshot_id,change from taxonomy_drafts
        where workspace_id=%s and id=%s and editor=actor()""",
        (wid, did),
    ).fetchone()
    if not row:
        raise HTTPException(404, "Draft unavailable.")
    return row


@router.post("/taxonomy/versions", status_code=201)
def create(wid: UUID, data: Parent, db: Tenant):
    current(db, wid, data.snapshot_id)
    return db.execute(
        "insert into taxonomy_drafts(workspace_id,snapshot_id,editor) values(%s,%s,actor()) returning id",
        (wid, data.snapshot_id),
    ).fetchone()


@router.post("/taxonomy/versions/{did}/merge")
def change(wid: UUID, did: UUID, data: Change, db: Tenant):
    item = draft(db, wid, did)
    snap = current(db, wid, item["snapshot_id"])
    labels = snap["labels"]
    keys = set(data.keys)
    if len(keys) != len(data.keys) or "unknown" in keys or not keys <= labels.keys():
        raise HTTPException(422, "Select distinct assigned topics.")
    name = data.name.strip()
    if (
        not name
        or redact(name) != name
        or any(
            v.casefold() == name.casefold() for k, v in labels.items() if k not in keys
        )
    ):
        raise HTTPException(422, "Choose a distinct, non-sensitive topic name.")
    edit = {
        "type": "rename" if len(keys) == 1 else "merge",
        "keys": sorted(keys),
        "name": name,
    }
    db.execute(
        "update taxonomy_drafts set change=%s where workspace_id=%s and id=%s",
        (Jsonb(edit), wid, did),
    )
    return edit


def publish_copy(db, wid, snap, labels, action, old, new, fid=None):
    sid = db.execute(
        """insert into snapshots(workspace_id,run_id,parent_id,version,labels,timezone,action,editor)
        values(%s,%s,%s,%s,%s,%s,%s,actor()) returning id""",
        (
            wid,
            snap["run_id"],
            snap["id"],
            snap["version"] + 1,
            Jsonb(labels),
            snap["timezone"],
            Jsonb(action),
        ),
    ).fetchone()["id"]
    db.execute(
        """insert into snapshot_members(workspace_id,snapshot_id,feedback_id,revision_id,product_id,source_id,
       row_number,day,topics,sentiment,intents,origin,cluster_id)
       select workspace_id,%(sid)s,feedback_id,revision_id,product_id,source_id,row_number,day,
       case when feedback_id=%(fid)s::uuid then %(new)s::text[]
       when topics && %(old)s::text[] then array(select distinct t from unnest(topics || %(new)s::text[]) t
           where not (t=any(%(old)s::text[])) order by t)
       else topics end,sentiment,intents,
       case when feedback_id=%(fid)s::uuid then 'manual' else origin end,cluster_id
       from snapshot_members where workspace_id=%(wid)s and snapshot_id=%(parent)s""",
        {
            "sid": sid,
            "wid": wid,
            "parent": snap["id"],
            "fid": fid,
            "new": new,
            "old": old,
        },
    )
    return {"id": sid, "version": snap["version"] + 1, "labels": labels}


@router.post("/taxonomy/versions/{did}/publish")
def publish(wid: UUID, did: UUID, db: Tenant):
    item = draft(db, wid, did)
    snap = current(db, wid, item["snapshot_id"])
    edit = draft(db, wid, did)["change"]
    if not edit:
        raise HTTPException(422, "Empty draft.")
    labels = snap["labels"].copy()
    keys = edit["keys"]
    if len(keys) == 1:
        labels[keys[0]] = edit["name"]
        return publish_copy(db, wid, snap, labels, edit, [], [])
    for key in keys:
        del labels[key]
    merged = str(uuid4())
    labels[merged] = edit["name"]
    return publish_copy(
        db, wid, snap, labels, edit | {"merged_key": merged}, keys, [merged]
    )


@router.post("/feedback/{fid}/corrections")
def correct(wid: UUID, fid: UUID, data: Correction, db: Tenant):
    snap = current(db, wid, data.snapshot_id)
    row = db.execute(
        """select revision_id,topics from snapshot_members where workspace_id=%s
        and snapshot_id=%s and feedback_id=%s""",
        (wid, data.snapshot_id, fid),
    ).fetchone()
    if not row:
        raise HTTPException(404, "Feedback unavailable.")
    if row["revision_id"] != data.expected_revision_id:
        raise HTTPException(409, "Revision changed.")
    topics = sorted(set(data.topics))
    if data.new_topic:
        name = data.new_topic.strip()
        if (
            not name
            or redact(name) != name
            or name.casefold() in {v.casefold() for v in snap["labels"].values()}
        ):
            raise HTTPException(422, "Choose a distinct non-sensitive name.")
        new_key = str(uuid4())
        snap["labels"][new_key] = name
        topics.append(new_key)
    if (
        not topics
        or not set(topics) <= snap["labels"].keys()
        or ("unknown" in topics and len(topics) > 1)
    ):
        raise HTTPException(422, "Choose assigned topics or Unassigned alone.")
    return publish_copy(
        db,
        wid,
        snap,
        snap["labels"],
        {
            "type": "split" if data.new_topic else "correction",
            "feedback_id": str(fid),
            "before": row["topics"],
            "after": topics,
        },
        [],
        topics,
        fid,
    )
