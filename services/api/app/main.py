import json
import logging
from time import perf_counter
from typing import Literal

from app import db
from app.routers import analytics, copilot, decisions, planning, taxonomy
from app.routers.imports import router
from fastapi import FastAPI, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from psycopg import Error
from psycopg.errors import UniqueViolation

app = FastAPI(title="ProductPulse", version="0.6.0")
app.include_router(router)
app.include_router(analytics.router)
app.include_router(taxonomy.router)
app.include_router(decisions.router)
app.include_router(copilot.router)
app.include_router(planning.router)


@app.middleware("http")
async def limit(request: Request, call_next):
    if request.url.path.endswith("/imports/preview"):
        size = request.headers.get("content-length", "")
        if not size.isdecimal() or int(size) > 20_100_000:
            return JSONResponse({"detail": "Upload too large or missing length"}, 413)
    start = perf_counter()
    status = 500
    try:
        response = await call_next(request)
        status = response.status_code
        response.headers["Cache-Control"] = "no-store"
        response.headers["X-Content-Type-Options"] = "nosniff"
        return response
    finally:
        route = request.scope.get("route")
        logging.getLogger("uvicorn.error").info(
            json.dumps(
                {
                    "event": "api",
                    "route": getattr(route, "path", "unmatched"),
                    "status": status,
                    "elapsed_ms": round(1000 * (perf_counter() - start), 2),
                }
            )
        )


@app.exception_handler(RequestValidationError)
def invalid(request, exc):
    return JSONResponse({"detail": "Check required fields and formats"}, 422)


@app.exception_handler(UniqueViolation)
def conflict(request, exc):
    return JSONResponse({"detail": "Already exists"}, 409)


@app.exception_handler(Error)
def unavailable(request, exc):
    return JSONResponse({"detail": "Database unavailable"}, 503)


@app.get("/health/live")
def live() -> dict[str, Literal["ok"]]:
    return {"status": "ok"}


@app.get("/health/ready", responses={503: {"description": "Database unavailable"}})
def readiness(response: Response) -> dict[str, Literal["ok", "unavailable"]]:
    if db.ready():
        return {"status": "ok"}
    response.status_code = 503
    return {"status": "unavailable"}
