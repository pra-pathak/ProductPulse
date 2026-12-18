import hmac
import os
from typing import Annotated
from uuid import NAMESPACE_URL, UUID, uuid5

import jwt
import psycopg
from fastapi import Depends, HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from psycopg.rows import dict_row


def identity(
    request: Request,
    credentials: Annotated[
        HTTPAuthorizationCredentials | None, Depends(HTTPBearer(auto_error=False))
    ],
):
    issuer = os.getenv("AUTH_ISSUER")
    audience = os.getenv("AUTH_AUDIENCE")
    public_key = os.getenv("AUTH_PUBLIC_KEY")
    if issuer or audience or public_key:
        if not (issuer and audience and public_key and credentials):
            raise HTTPException(401, "Signed session required")
        try:
            claims = jwt.decode(
                credentials.credentials,
                public_key.replace("\\n", "\n"),
                algorithms=["RS256"],
                issuer=issuer,
                audience=audience,
                options={"require": ["sub", "iss", "aud", "exp"]},
            )
        except (jwt.PyJWTError, ValueError, TypeError):
            raise HTTPException(401, "Invalid session") from None
        if not claims["sub"]:
            raise HTTPException(401, "Invalid subject")
        return uuid5(NAMESPACE_URL, issuer + "|" + claims["sub"])
    token = os.getenv("PULSE_DEV_TOKEN", "")
    if (
        not request.client
        or request.client.host not in {"127.0.0.1", "::1", "testclient"}
        or len(token) < 32
        or not credentials
        or not hmac.compare_digest(credentials.credentials.encode(), token.encode())
    ):
        raise HTTPException(401, "Local session required")
    return uuid5(NAMESPACE_URL, "productpulse/local-owner")


def session(actor: Annotated[UUID, Depends(identity)]):
    with psycopg.connect(os.environ["DATABASE_URL"], row_factory=dict_row) as db:
        if db.execute("select current_user").fetchone()["current_user"] != "pulse_api":
            raise HTTPException(503, "Check local database roles")
        db.execute("select set_config('pulse.actor',%s,true)", (str(actor),))
        db.execute(
            "insert into users(id,auth_subject) values(%s,%s) on conflict do nothing",
            (actor, str(actor)),
        )
        yield db


Session = Annotated[psycopg.Connection, Depends(session, scope="function")]


def workspace(wid: UUID, request: Request, db: Session):
    db.execute(
        "select pg_advisory_xact_lock_shared(hashtextextended(%s,4))", (str(wid),)
    )
    member = db.execute(
        "select role from memberships where workspace_id=%s and user_id=actor()", (wid,)
    ).fetchone()
    if not member:
        raise HTTPException(404, "Workspace unavailable")
    if request.method != "GET" and member["role"] != "owner":
        raise HTTPException(403, "Owner required")
    db.execute("select set_config('pulse.workspace',%s,true)", (str(wid),))
    return db


Tenant = Annotated[psycopg.Connection, Depends(workspace)]
