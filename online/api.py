"""Loopback-only prototype. No gameplay or wallet mutation endpoints."""
from hashlib import sha256
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Request, Response, Path
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
import psycopg
from pydantic import BaseModel, ConfigDict, Field

from starlette.concurrency import run_in_threadpool
from starlette.middleware.trustedhost import TrustedHostMiddleware

from . import backups, identity, cloud, privacy, social


class Ticket(BaseModel):
    model_config = ConfigDict(extra="forbid")
    ticket: str = Field(min_length=43, max_length=43)


def create_app(dsn):
    app = FastAPI(title="Corridor Slayer · local test only", docs_url=None,
                  redoc_url=None, openapi_url=None)
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost"])
    bearer = HTTPBearer(auto_error=False)

    def authenticate(credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)]):
        if credentials:
            with psycopg.connect(dsn) as db:
                row = db.execute("""SELECT account_id FROM sessions
                                    WHERE digest = %s AND expires_at > now()""",
                                 (identity.token_hash(credentials.credentials),)).fetchone()
                if row:
                    return row[0]
        raise HTTPException(401, "Session missing or expired", headers={"WWW-Authenticate": "Bearer"})

    @app.post("/guests", status_code=201)
    async def guest(request: Request):
        if request.headers.get("origin"):
            raise HTTPException(400)
        async for part in request.stream():
            if part:
                raise HTTPException(400)
        return await run_in_threadpool(create_guest)

    def create_guest():
        with psycopg.connect(dsn) as db:
            return identity.new_guest(db)

    @app.post("/login")
    def login(proof: Ticket):
        with psycopg.connect(dsn) as db:
            subject = identity.redeem(db, proof.ticket)
            if subject is None:
                raise HTTPException(401, "Invalid ticket")
            row = db.execute("SELECT account_id FROM identities WHERE issuer=%s AND subject=%s",
                             (identity.ISSUER, subject)).fetchone()
            if row:
                return identity.session(db, row[0])
        raise HTTPException(401, "Unknown identity")

    @app.post("/link")
    def link(proof: Ticket, account=Depends(authenticate)):
        with psycopg.connect(dsn) as db:
            subject = identity.redeem(db, proof.ticket)
            if subject is None:
                raise HTTPException(401, "Invalid ticket")
            linked = db.execute("""INSERT INTO identities VALUES (%s,%s,%s)
                                   ON CONFLICT DO NOTHING RETURNING account_id""",
                                (identity.ISSUER, subject, account)).fetchone()
            if linked:
                return {"account_id": str(account)}
        raise HTTPException(409, "Identity or account already linked")

    @app.get("/profiles/{slot}")
    def profile(slot: Annotated[int, Path(ge=1, le=3)], account=Depends(authenticate)):
        with psycopg.connect(dsn) as db:
            row = db.execute("SELECT id,state,revision FROM profiles WHERE account_id=%s AND slot=%s",
                             (account, slot)).fetchone()
            if row is None:
                raise HTTPException(404)
            return {"id": row[0], "slot": slot, "state": row[1], "revision": row[2]}

    @app.get("/backups/{slot}")
    def versions(slot: Annotated[int, Path(ge=1, le=3)], account=Depends(authenticate)):
        with psycopg.connect(dsn) as db:
            rows = db.execute("""SELECT revision,created_at,octet_length(payload) FROM local_backups
                WHERE account_id=%s AND slot=%s ORDER BY revision DESC LIMIT 100""", (account, slot))
            return [{"revision": v, "created_at": t, "bytes": n} for v, t, n in rows]

    @app.post("/backups/{slot}", status_code=201)
    async def upload(slot: Annotated[int, Path(ge=1, le=3)], request: Request, account=Depends(authenticate)):
        data = bytearray()
        async for part in request.stream():
            if len(data) + len(part) > backups.MAX_BYTES:
                raise HTTPException(413)
            data.extend(part)
        return await run_in_threadpool(store_backup, account, slot, bytes(data))

    def store_backup(account, slot, payload):
        try:
            backups.decode(payload, slot)
        except ValueError as exc:
            raise HTTPException(422, "Invalid backup") from exc
        with psycopg.connect(dsn) as db:
            db.execute("SELECT id FROM accounts WHERE id=%s FOR UPDATE", (account,))
            revision = db.execute("""SELECT coalesce(max(revision),0)+1 FROM local_backups
                                     WHERE account_id=%s AND slot=%s""", (account, slot)).fetchone()[0]
            db.execute("""INSERT INTO local_backups (account_id,slot,revision,payload,digest)
                          VALUES (%s,%s,%s,%s,%s)""",
                       (account, slot, revision, payload, sha256(payload).digest()))
            return {"slot": slot, "revision": revision}

    @app.get("/backups/{slot}/{revision}")
    def download(slot: Annotated[int, Path(ge=1, le=3)],
                 revision: Annotated[int, Path(ge=1, le=2**63-1)], account=Depends(authenticate)):
        with psycopg.connect(dsn) as db:
            row = db.execute("""SELECT payload,digest FROM local_backups
                                WHERE account_id=%s AND slot=%s AND revision=%s""",
                             (account, slot, revision)).fetchone()
            if row is None:
                raise HTTPException(404)
            payload, checksum = row
            if sha256(payload).digest() != checksum:
                raise HTTPException(500, "Damaged backup")
            return Response(payload, media_type="application/octet-stream")

    cloud.register(app, dsn, authenticate)
    social.register(app, dsn, authenticate)
    privacy.register(app, dsn, authenticate)
    return app
