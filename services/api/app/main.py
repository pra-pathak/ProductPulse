from typing import Literal

from app import db
from fastapi import FastAPI, Response

app = FastAPI(title="ProductPulse", version="0.0.1")


@app.get("/health/live")
def live() -> dict[str, Literal["ok"]]:
    return {"status": "ok"}


@app.get("/health/ready", responses={503: {"description": "Database unavailable"}})
def readiness(response: Response) -> dict[str, Literal["ok", "unavailable"]]:
    if db.ready():
        return {"status": "ok"}
    response.status_code = 503
    return {"status": "unavailable"}
