from datetime import date
from typing import Literal
from uuid import UUID

from app.domain.detector import detect
from app.routers.analytics import Filters, cohort
from app.routers.decisions import audit, load, rights
from app.security import Tenant
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

router = APIRouter(prefix="/api/v1/workspaces/{wid}")


class Move(BaseModel, extra="forbid", str_strip_whitespace=True, str_max_length=1000):
    expected_revision: int = Field(ge=0, strict=True)
    expected_version: int = Field(ge=1, strict=True)
    bucket: Literal["Now", "Next", "Later", "Not planned"]
    hypothesis: str = ""
    outcome: str = ""
    success_metric: str = ""
    review_date: date


def history(db, wid, oid):
    return db.execute(
        "select * from roadmap_items where workspace_id=%s and opportunity_id=%s order by revision desc",
        (wid, oid),
    ).fetchall()


@router.get("/roadmap")
def board(wid: UUID, snapshot_id: UUID, db: Tenant):
    rights(db, wid, snapshot_id)
    rows = db.execute(
        """select id,owner_id,revision,state_json->>'title' as title,state_json->>'decision' as decision,
        state_json->>'decision_notes' as notes from opportunities where workspace_id=%s and snapshot_id=%s
        and state_json->>'decision'<>'draft' order by created_at,id""",
        (wid, snapshot_id),
    ).fetchall()
    for row in rows:
        row["history"] = history(db, wid, row["id"])
    return rows


@router.patch("/roadmap/{oid}")
def move(wid: UUID, oid: UUID, item: Move, db: Tenant):
    row, _, _ = load(db, wid, oid)
    versions = history(db, wid, oid)
    if (
        row["state_json"]["decision"] == "draft"
        or item.expected_version != row["revision"]
        or item.expected_revision != len(versions)
    ):
        raise HTTPException(409, "Review the current brief and reload the board.")
    saved = db.execute(
        """insert into roadmap_items(workspace_id,opportunity_id,revision,bucket,hypothesis,outcome,success_metric,review_date)
        values(%s,%s,%s,%s,%s,%s,%s,%s) returning *""",
        (
            wid,
            oid,
            len(versions) + 1,
            item.bucket,
            item.hypothesis,
            item.outcome,
            item.success_metric,
            item.review_date,
        ),
    ).fetchone()
    audit(db, "roadmap_saved", oid)
    return saved


def candidate(db, wid, sid, topic):
    rights(db, wid, sid)
    _, rows = cohort(db, wid, Filters(snapshot_id=sid, topic=topic))
    return detect(rows, topic)


@router.get("/alerts")
def alert(wid: UUID, snapshot_id: UUID, topic: str, db: Tenant):
    result = candidate(db, wid, snapshot_id, topic)
    if result:
        result["reviews"] = db.execute(
            """select verdict,editor_id,created_at from alert_reviews
            where workspace_id=%s and snapshot_id=%s and topic=%s and detector=%s and week=%s order by created_at desc""",
            (wid, snapshot_id, topic, result["detector"], result["week"]),
        ).fetchall()
    return result


class Review(BaseModel, extra="forbid"):
    snapshot_id: UUID
    topic: str = Field(min_length=1, max_length=100)
    week: date
    verdict: Literal["confirmed", "dismissed"]


@router.post("/alerts/reviews", status_code=201)
def review(wid: UUID, item: Review, db: Tenant):
    found = candidate(db, wid, item.snapshot_id, item.topic)
    if not found or found["week"] != item.week:
        raise HTTPException(404, "No matching candidate")
    row = db.execute(
        """insert into alert_reviews(workspace_id,snapshot_id,topic,detector,week,verdict)
    values(%s,%s,%s,%s,%s,%s) returning id""",
        (wid, item.snapshot_id, item.topic, found["detector"], item.week, item.verdict),
    ).fetchone()
    audit(db, "alert_reviewed", row["id"], "alert_review")
    return row
