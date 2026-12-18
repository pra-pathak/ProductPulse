"""Evidence-only responses. No generated text, SQL or external calls."""

import re
from collections import deque
from datetime import date
from threading import Lock
from time import monotonic
from typing import Literal
from uuid import UUID, uuid5

from app.domain.metrics import compare, trends
from app.domain.retrieval import VERSION, keywords, rank, validated
from app.routers.analytics import Filters, cohort
from app.routers.decisions import rights
from app.security import Tenant
from fastapi import APIRouter, HTTPException
from productpulse_ml.encoder import REVISION, encode
from pydantic import BaseModel, Field

router = APIRouter(prefix="/api/v1/workspaces/{wid}")
windows = {}
lock = Lock()


def limit(key):
    now = monotonic()
    with lock:
        for k in list(windows):
            if windows[k][-1] <= now - 60:
                del windows[k]
        times = windows.setdefault(key, deque())
        while times and times[0] <= now - 60:
            times.popleft()
        if len(times) >= 30:
            raise HTTPException(429, "Wait a minute before searching again.")
        times.append(now)


class Question(BaseModel, extra="forbid", str_strip_whitespace=True):
    snapshot_id: UUID
    product_ids: list[UUID] = Field(default_factory=list, max_length=50)
    date_from: date | None = None
    date_to_exclusive: date | None = None
    question: str = Field(min_length=1, max_length=240)


class Claim(BaseModel, extra="forbid"):
    kind: Literal["metric", "quote"]
    text: str | None = None
    metric_id: UUID | None = None
    evidence_ids: list[UUID] = []


class Metric(BaseModel):
    id: UUID
    label: str
    numerator: int
    denominator: int
    delta_pp: float | None = None
    view: Literal["overview", "compare", "trends"]
    topic: str | None = None


class Answer(BaseModel):
    status: Literal["answered", "insufficient_evidence"] = "insufficient_evidence"
    scope: dict
    claims: list[Claim] = []
    metrics: list[Metric] = []
    citations: dict[UUID, UUID] = {}
    limitations: list[str] = [
        "Synthetic sampled reviews only. Excerpts may disagree. No generated interpretation."
    ]
    retrieval: str = "none"
    generation: str = "disabled"


def route(question, labels):
    q = question.casefold().strip(" ?.!")
    if q in (
        "review count",
        "how many reviews",
        "how many reviews are there",
        "count reviews",
    ):
        return "count", None
    for key, label in labels.items():
        for term in {key.casefold(), label.casefold()}:
            if q in (
                f"{term} rate",
                f"what is the {term} rate",
                f"how many reviews mention {term}",
                f"what share of reviews mention {term}",
            ):
                return "rate", key
            if q == f"{term} rate and examples":
                return "mixed", key
            if q == f"compare {term}":
                return "compare", key
            if q == f"{term} weekly change":
                return "change", key
    if (
        re.search(
            r"\d|[;{}]|https?|\b(ignore|instructions?|prompt|system|delete|select|other workspace|how many|how much|why|count|percent|rate|change|compare|orders|customers|revenue|sales|average|total|impact|secret)\b",
            q,
        )
        or "%" in q
    ):
        return "unsupported", None
    if not keywords(q):
        return "unsupported", None
    return "search", None


def search(db, wid, snap, question, topic, rows):
    mode = "bm25-only"
    vector = None
    if (
        snap["config"].get("encoder") == "minilm"
        and snap["config"].get("revision") == REVISION
    ):
        try:
            vector = str(encode([question], "minilm")[0].tolist())
            mode = VERSION
        except (OSError, ValueError, ImportError):
            pass
    records = db.execute(
        """select m.revision_id,m.feedback_id,r.body->>'text' as body,
        1-(e.embedding <=> %s::vector) as similarity
        from snapshot_members m join feedback_revisions r on (r.workspace_id,r.id)=(m.workspace_id,m.revision_id)
        left join embeddings e on (e.workspace_id,e.model_run_id,e.feedback_revision_id)=(m.workspace_id,%s,m.revision_id)
        where m.workspace_id=%s and m.snapshot_id=%s and m.revision_id=any(%s::uuid[]) and (%s::text is null or %s=any(m.topics))""",
        (
            vector,
            snap["run_id"],
            wid,
            snap["id"],
            [r["revision_id"] for r in rows],
            topic,
            topic,
        ),
    ).fetchall()
    docs = {r["revision_id"]: r["body"] for r in records}
    similarities = {r["revision_id"]: r["similarity"] or 0 for r in records}
    lex, order = rank(question, docs, similarities)
    selected = [k for k in order if k in lex or similarities[k] >= 0.55][:8]
    return (
        mode,
        docs,
        {
            r["revision_id"]: r["feedback_id"]
            for r in records
            if r["revision_id"] in selected
        },
        selected,
    )


def measurements(snap, rows, action, topic, answer):
    if action in ("count", "rate", "mixed"):
        key = "coverage" if action == "count" else "prevalence"
        for m in snap["metrics"]:
            if (
                m["metric_key"] == key
                and m["topic"] == topic
                and m["denominator"] == len(rows)
            ):
                n = len(rows) if not topic else sum(topic in r["topics"] for r in rows)
                if m["numerator"] == n:
                    return [
                        Metric(
                            id=m["id"],
                            label=snap["labels"][topic] if topic else "Review count",
                            numerator=n,
                            denominator=len(rows),
                            view="overview",
                            topic=topic,
                        )
                    ]
    if action == "compare":
        stats = compare(rows, snap["labels"], snap["products"], None)
        if not stats["allowed"]:
            answer.limitations.append(stats["reason"])
            return []
        answer.limitations.extend(stats["warnings"])
        answer.scope.update(
            {k: stats[k] for k in ("date_from", "date_to_exclusive", "scope")}
        )
        return [
            Metric(
                id=uuid5(snap["metric_namespace"], f"compare-v1/{topic}/{p['id']}"),
                label=p["name"],
                delta_pp=t["gap_pp"],
                view="compare",
                topic=topic,
                numerator=t["numerator"],
                denominator=t["denominator"],
            )
            for p in stats["products"]
            for t in p["topics"]
            if t["key"] == topic
        ]
    if action == "change":
        weeks = [
            w
            for w in trends(rows, topic, snap.get("start"), snap.get("end"))["weeks"]
            if not w["partial"]
        ]
        if weeks and weeks[-1]["delta_pp"] is not None:
            return [
                Metric(
                    id=uuid5(snap["metric_namespace"], f"week-v1/{topic}/{w['start']}"),
                    label=str(w["start"]),
                    delta_pp=w["delta_pp"] if w is weeks[-1] else None,
                    view="trends",
                    topic=topic,
                    numerator=w["numerator"],
                    denominator=w["denominator"],
                )
                for w in weeks[-2:]
            ]
    return []


@router.post("/copilot/query")
def query(wid: UUID, item: Question, db: Tenant) -> Answer:
    limit((wid, db.execute("select actor() as id").fetchone()["id"]))
    db.execute("set local statement_timeout='15s'")
    rights(db, wid, item.snapshot_id)
    filters = Filters(**item.model_dump(exclude={"question"}))
    snap, rows = cohort(db, wid, filters)
    selected = item.model_dump(
        mode="json",
        exclude={"question", "snapshot_id"},
        exclude_none=True,
        exclude_defaults=True,
    )
    snap["start"] = item.date_from
    snap["end"] = item.date_to_exclusive
    snap["metric_namespace"] = item.snapshot_id
    if selected:
        snap["metric_namespace"] = uuid5(
            item.snapshot_id, item.model_dump_json(exclude={"question"})
        )
        snap["products"] = [
            p
            for p in snap["products"]
            if not item.product_ids or p["id"] in item.product_ids
        ]
        snap["metrics"] = [
            {
                "id": uuid5(snap["metric_namespace"], "count-v1"),
                "metric_key": "coverage",
                "topic": None,
                "numerator": len(rows),
                "denominator": len(rows),
            }
        ]
        snap["metrics"].extend(
            {
                "id": uuid5(snap["metric_namespace"], "rate-v1/" + t),
                "metric_key": "prevalence",
                "topic": t,
                "numerator": sum(t in r["topics"] for r in rows),
                "denominator": len(rows),
            }
            for t in snap["labels"]
        )
    answer = Answer(
        scope={
            "encoder": snap["config"].get("encoder"),
            "run_id": snap["run_id"],
            "provider_cost": 0,
            "snapshot_id": item.snapshot_id,
            "selection": selected,
            "filters": snap["filters"],
            "methodology": snap["methodology"],
        }
    )
    action, topic = route(item.question, snap["labels"])
    if not rows or action == "unsupported":
        return answer
    metrics = measurements(snap, rows, action, topic, answer)
    claims = [Claim(kind="metric", metric_id=m.id) for m in metrics]
    docs = {}
    if action in ("search", "mixed"):
        term = snap["labels"][topic] if topic else item.question
        answer.retrieval, docs, answer.citations, selected = search(
            db, wid, snap, term, topic, rows
        )
        claims.extend(
            Claim(kind="quote", text=docs[k][:320], evidence_ids=[k]) for k in selected
        )
    if validated(claims, {m.id for m in metrics}, docs):
        answer.status = "answered"
        answer.claims = claims
        answer.metrics = metrics
    return answer
