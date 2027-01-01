"""Authoritative, loopback-only account writes. Offline backups are never read here."""
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Annotated, Literal
from uuid import UUID

from fastapi import Depends, HTTPException, Path as SlotPath
from fastapi.security import HTTPBearer
import psycopg
from psycopg.types.json import Jsonb
from pydantic import BaseModel, ConfigDict, Field

from save_slots import MODULES


class Lease(BaseModel):
    model_config = ConfigDict(extra="forbid")
    takeover: bool = False


class Command(BaseModel):
    model_config = ConfigDict(extra="forbid")
    operation: UUID
    revision: int = Field(ge=0, le=2**63-1)
    generation: int = Field(ge=1, le=2**63-1)
    kind: Literal["module", "hull", "claim"]
    event: UUID | None = None
    module: str | None = Field(default=None, max_length=32)


def issue_reward(db, profile, event, credits, cores):
    """Only trusted server code may register a verified event. No client route."""
    db.execute("""INSERT INTO rewards(profile,event,credits,cores) VALUES (%s,%s,%s,%s)""",
               (profile, event, credits, cores))


def recover_latest(db, profile):
    """Repair a corrupt current state from its own committed revision, never roll back a wallet."""
    row = db.execute("SELECT revision FROM profiles WHERE id=%s FOR UPDATE", (profile,)).fetchone()
    if not row:
        raise ValueError("Unknown profile")
    revision = row[0]
    saved = db.execute("SELECT state FROM profile_history WHERE profile=%s AND revision=%s",
                       (profile, revision)).fetchone()
    if not saved:
        raise ValueError("No matching committed revision")
    db.execute("""UPDATE profiles SET state=%s,writer=NULL,lease_end=NULL,generation=generation+1
                  WHERE id=%s""", (Jsonb(saved[0]), profile))
    return revision


def purchase(state, command):
    from module_system import FortressModules
    with TemporaryDirectory(prefix="cs-cloud-") as root:
        path = Path(root) / MODULES
        path.write_text(json.dumps(state[MODULES]), encoding="utf-8")
        modules = FortressModules(save_path=path)
        modules.load()
        if modules.load_error:
            raise HTTPException(409, "Invalid profile")
        try:
            if command.kind == "hull":
                modules.upgrade_ship()
            else:
                modules.upgrade(command.module)
        except (ValueError, KeyError) as exc:
            raise HTTPException(409, "Purchase rejected") from exc
        if not modules.save():
            raise HTTPException(500, "Purchase failed")
        state[MODULES] = json.loads(path.read_bytes())


def register(app, dsn, authenticate):
    slot_type = Annotated[int, SlotPath(ge=1, le=3)]
    bearer = HTTPBearer()

    def lock(db, account, slot, token):
        digest = sha256(token.credentials.encode()).digest()
        row = db.execute("""SELECT id,state,revision,generation,writer,lease_end>clock_timestamp()
            FROM profiles WHERE account_id=%s AND slot=%s FOR UPDATE""", (account, slot)).fetchone()
        if not row:
            raise HTTPException(404)
        if not db.execute("""SELECT 1 FROM sessions WHERE account_id=%s AND digest=%s
                          AND expires_at>clock_timestamp()""", (account, digest)).fetchone():
            raise HTTPException(401)
        return row, digest

    @app.post("/profiles/{slot}/lease")
    def lease(slot: slot_type, request: Lease, account=Depends(authenticate), token=Depends(bearer)):
        with psycopg.connect(dsn) as db:
            (profile, _, revision, generation, writer, live), digest = lock(db, account, slot, token)
            if live and writer != digest and not request.takeover:
                raise HTTPException(409, "Active writer")
            if writer != digest or not live:
                generation += 1
            db.execute("""UPDATE profiles SET writer=%s,generation=%s,
                       lease_end=clock_timestamp()+interval '90 seconds' WHERE id=%s""",
                       (digest, generation, profile))
            return {"revision": revision, "generation": generation, "seconds": 90}

    @app.get("/profiles/{slot}/history")
    def history(slot: slot_type, account=Depends(authenticate)):
        with psycopg.connect(dsn) as db:
            rows = db.execute("""SELECT h.revision,h.created_at FROM profile_history h
                    JOIN profiles p ON p.id=h.profile WHERE p.account_id=%s AND p.slot=%s
                    ORDER BY h.revision DESC LIMIT 100""", (account, slot))
            return [{"revision": v, "created_at": t} for v, t in rows]

    @app.post("/profiles/{slot}/commands")
    def execute(slot: slot_type, command: Command, account=Depends(authenticate), token=Depends(bearer)):
        with psycopg.connect(dsn) as db:
            (profile, state, rev, generation, writer, live), digest = lock(db, account, slot, token)
            request = command.model_dump(mode="json")
            old = db.execute("SELECT request,result FROM commands WHERE profile=%s AND operation=%s",
                             (profile, command.operation)).fetchone()
            if old:
                if old[0] != request:
                    raise HTTPException(409, "Operation reused")
                return old[1]
            if not live or writer != digest or command.generation != generation or command.revision != rev:
                raise HTTPException(409, "Refresh profile and lease")
            if bool(command.module) != (command.kind == "module") or bool(command.event) != (command.kind == "claim"):
                raise HTTPException(422, "Invalid command")
            db.execute("""INSERT INTO profile_history(profile,revision,state)
                          VALUES (%s,%s,%s) ON CONFLICT DO NOTHING""",
                       (profile, rev, Jsonb(state)))
            before = state[MODULES].copy()
            if command.kind == "claim":
                reward = db.execute("""UPDATE rewards SET claimed=true
                    WHERE profile=%s AND event=%s AND NOT claimed RETURNING credits,cores""",
                    (profile, command.event)).fetchone()
                if not reward:
                    raise HTTPException(409, "Unknown or spent reward")
                state[MODULES]["credits"] += reward[0]
                state[MODULES]["data_cores"] += reward[1]
            else:
                purchase(state, command)
            wallet = {k: state[MODULES][k] for k in ("credits", "data_cores")}
            result = {"revision": rev + 1, **wallet}
            db.execute("UPDATE profiles SET state=%s,revision=%s WHERE id=%s",
                       (Jsonb(state), rev + 1, profile))
            db.execute("INSERT INTO profile_history(profile,revision,state) VALUES (%s,%s,%s)",
                       (profile, rev + 1, Jsonb(state)))
            db.execute("INSERT INTO commands VALUES (%s,%s,%s,%s,%s,%s)",
                       (profile, command.operation, Jsonb(request), Jsonb(result),
                        wallet["credits"] - before["credits"], wallet["data_cores"] - before["data_cores"]))
            return result
