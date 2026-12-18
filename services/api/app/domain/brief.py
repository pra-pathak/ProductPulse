import csv
import io
import math
import string
from datetime import UTC, datetime
from typing import Annotated, Literal
from uuid import UUID

from app.domain.csv_input import redact
from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

Required = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=2000)
]
Number = Annotated[float, Field(strict=True, ge=0, allow_inf_nan=False)]


class Brief(BaseModel):
    model_config = ConfigDict(
        extra="forbid", str_strip_whitespace=True, str_max_length=2000
    )
    title: Required
    problem: Required
    journey: Required
    proposal: Required
    open_questions: Required
    decision: Literal["draft", "reviewed", "accepted", "deferred", "rejected"]
    assumptions: str = ""
    decision_notes: str = ""
    rationale: str = ""
    period: str = ""
    reach: Number | None = None
    confidence: Number | None = Field(default=None, le=100)
    impact: Number | None = None
    effort: Number | None = Field(default=None, gt=0)

    @model_validator(mode="after")
    def validate_rice(self):
        if self.impact is not None and self.impact not in (0.25, 0.5, 1, 2, 3):
            raise ValueError("Invalid impact")
        if self.score is not None and not math.isfinite(self.score):
            raise ValueError("Invalid score")
        return self

    @property
    def score(self):
        if not self.period or None in (
            self.reach,
            self.impact,
            self.confidence,
            self.effort,
        ):
            return None
        return self.reach * self.impact * (self.confidence / 100) / self.effort


class Create(Brief):
    snapshot_id: UUID


class Pin(BaseModel):
    model_config = ConfigDict(extra="forbid")
    feedback_revision_id: UUID | None = None
    metric_result_id: UUID | None = None
    note: str = Field(default="", max_length=500)

    @model_validator(mode="after")
    def target(self):
        if bool(self.feedback_revision_id) == bool(self.metric_result_id):
            raise ValueError("Choose exactly one target")
        return self


def render(item, snap, fmt, sources):
    rows = [
        ("ProductPulse", "Synthetic fictional data only. Internal use."),
        ("Exported UTC", datetime.now(UTC).isoformat()),
        (
            "Caveats",
            "Reviews are a selected sample. Labels are experimental and may overlap. Counts describe selected reviews. Zero denominators are unavailable. RICE uses human estimates of users, percent confidence and person-months.",
        ),
        ("Sources", ", ".join(sources)),
        (
            "Permission",
            "Internal fictional fixture. Display and export approved for this snapshot and current sources.",
        ),
    ]
    for key in (
        "id",
        "version",
        "created_at",
        "dataset_id",
        "checksum",
        "run_id",
        "artifact_hash",
        "timezone",
        "filters",
        "methodology",
    ):
        rows.append(("Snapshot " + key, snap[key]))
    for key in ("id", "revision", "owner_id", "editor_id", "updated_at"):
        rows.append(("Opportunity " + key, item[key]))
    for k, v in item["state_json"].items():
        rows.append((k, redact(v) if isinstance(v, str) else v))
    if not item["pins"]:
        rows.append(("Evidence", "No supporting evidence pinned"))
    for n, pin in enumerate(item["pins"], 1):
        for k, v in pin.items():
            if v is not None:
                rows.append((f"Citation {n} {k}", redact(v) if k == "note" else v))
    clean = [
        (k, "Unknown" if v is None or v == "" else " ".join(str(v).split()))
        for k, v in rows
    ]
    if fmt == "csv":
        out = io.StringIO(newline="")
        writer = csv.writer(out)
        writer.writerow(["Field", "Value"])
        for k, v in clean:
            writer.writerow(
                [
                    k,
                    "'" + v
                    if v.lstrip("\ufeff \t\r\n").startswith(("=", "-", "+", "@"))
                    else v,
                ]
            )
        return out.getvalue()
    escape = str.maketrans(
        {c: "\\" + c for c in string.punctuation if c not in "-.:%/"}
    )
    return (
        "# Synthetic decision brief\n\n"
        + "\n\n".join(
            f"**{k.replace('_', ' ')}** {v.translate(escape)}" for k, v in clean
        )
        + "\n"
    )
