"""Local, opt-in multiplayer exercises. No changes to the campaign or shop."""
from typing import Literal
from uuid import UUID, uuid4

from fastapi import Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field
import psycopg
from psycopg.types.json import Jsonb


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Invite(Input):
    account: UUID


class Guild(Input):
    name: str = Field(pattern=r"^[A-Za-z0-9_-]{3,24}$")


class Move(Input):
    turn: int = Field(ge=1, le=3)
    action: Literal["strike", "guard", "feint"]


class Contribution(Input):
    event: UUID
    slot: int = Field(ge=1, le=3)


def grant_cosmetic(db, account, receipt, item):
    """Test entitlement only. There is deliberately no public grant endpoint."""
    db.execute("INSERT INTO cosmetics VALUES (%s,%s,%s)", (account, receipt, item))


def score(moves):
    wins = {"strike": "feint", "guard": "strike", "feint": "guard"}
    result = [0, 0]
    for turn in moves.values():
        if len(turn) == 2:
            for i in range(2):
                result[i] += int(wins[turn[str(i)]] == turn[str(1-i)])
    return result


def register(app, dsn, authenticate):
    def beta(account=Depends(authenticate)):
        with psycopg.connect(dsn) as db:
            if not db.execute("SELECT 1 FROM beta_access WHERE account=%s AND enabled",
                              (account,)).fetchone():
                raise HTTPException(403, "Invitation required")
        return account

    @app.post("/duels", status_code=201)
    def invite(request: Invite, account=Depends(beta)):
        with psycopg.connect(dsn) as db:
            if request.account == account or not db.execute(
                    "SELECT 1 FROM beta_access WHERE account=%s AND enabled",
                    (request.account,)).fetchone():
                raise HTTPException(409)
            match = uuid4()
            db.execute("INSERT INTO duels(id,host,opponent) VALUES (%s,%s,%s)",
                       (match, account, request.account))
            return {"id": match}

    @app.post("/duels/{match}/accept")
    def accept(match: UUID, account=Depends(beta)):
        with psycopg.connect(dsn) as db:
            if not db.execute("""UPDATE duels SET accepted=true WHERE id=%s AND opponent=%s
                              AND NOT accepted RETURNING id""", (match, account)).fetchone():
                raise HTTPException(409)
            return {"accepted": True}

    def duel(db, match, account):
        row = db.execute("""SELECT host,opponent,accepted,moves FROM duels
                WHERE id=%s AND %s IN (host,opponent) FOR UPDATE""", (match, account)).fetchone()
        if not row:
            raise HTTPException(404)
        return row

    def summary(row):
        moves = row[3]
        completed = sum(len(turn) == 2 for turn in moves.values())
        return {"accepted": row[2], "completed": completed, "score": score(moves),
                "finished": completed == 3}

    @app.get("/duels/{match}")
    def view(match: UUID, account=Depends(beta)):
        with psycopg.connect(dsn) as db:
            return summary(duel(db, match, account))

    @app.post("/duels/{match}/move")
    def move(match: UUID, request: Move, account=Depends(beta)):
        with psycopg.connect(dsn) as db:
            row = duel(db, match, account)
            moves = row[3]
            if not row[2] or request.turn != summary(row)["completed"] + 1:
                raise HTTPException(409)
            side = "0" if account == row[0] else "1"
            turn = moves.setdefault(str(request.turn), {})
            if side in turn:
                raise HTTPException(409)
            turn[side] = request.action
            db.execute("UPDATE duels SET moves=%s WHERE id=%s", (Jsonb(moves), match))
            return summary(row)

    @app.post("/guilds", status_code=201)
    def create(request: Guild, account=Depends(beta)):
        guild = uuid4()
        with psycopg.connect(dsn) as db:
            try:
                db.execute("INSERT INTO guilds VALUES (%s,%s,%s)", (guild, request.name, account))
                db.execute("INSERT INTO guild_members VALUES (%s,%s)", (account, guild))
            except psycopg.errors.UniqueViolation as exc:
                raise HTTPException(409) from exc
            return {"id": guild}

    @app.post("/guilds/{guild}/invite")
    def recruit(guild: UUID, request: Invite, account=Depends(beta)):
        with psycopg.connect(dsn) as db:
            row = db.execute("""INSERT INTO guild_invites SELECT id,%s FROM guilds
                WHERE id=%s AND owner=%s AND EXISTS (SELECT 1 FROM beta_access
                WHERE account=%s AND enabled) ON CONFLICT DO NOTHING RETURNING guild""",
                (request.account, guild, account, request.account)).fetchone()
            if not row:
                raise HTTPException(409)
            return {"invited": True}

    @app.post("/guilds/{guild}/join")
    def join(guild: UUID, account=Depends(beta)):
        with psycopg.connect(dsn) as db:
            row = db.execute("""DELETE FROM guild_invites WHERE guild=%s AND account=%s RETURNING guild""",
                             (guild, account)).fetchone()
            if not row:
                raise HTTPException(409)
            try:
                db.execute("INSERT INTO guild_members VALUES (%s,%s)", (account, guild))
            except psycopg.errors.UniqueViolation as exc:
                raise HTTPException(409) from exc
            return {"joined": True}

    @app.post("/guilds/{guild}/challenge")
    def contribute(guild: UUID, request: Contribution, account=Depends(beta)):
        with psycopg.connect(dsn) as db:
            if not db.execute("SELECT id FROM guilds WHERE id=%s FOR UPDATE", (guild,)).fetchone():
                raise HTTPException(404)
            row = db.execute("""INSERT INTO contributions
                SELECT m.guild,m.account,p.id,r.event FROM guild_members m
                JOIN profiles p ON p.account_id=m.account
                JOIN rewards r ON r.profile=p.id
                WHERE m.account=%s AND m.guild=%s AND p.slot=%s AND r.event=%s AND r.claimed
                ON CONFLICT DO NOTHING RETURNING event""",
                (account, guild, request.slot, request.event)).fetchone()
            if not row:
                raise HTTPException(409)
            total = db.execute("SELECT count(DISTINCT account) FROM contributions WHERE guild=%s",
                               (guild,)).fetchone()[0]
            return {"contributors": total, "complete": total >= 2}

    @app.get("/cosmetics")
    def owned(account=Depends(beta)):
        with psycopg.connect(dsn) as db:
            return [r[0] for r in db.execute("SELECT item FROM cosmetics WHERE account=%s ORDER BY item",
                                            (account,))]
