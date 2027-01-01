"""Account-scoped data access for the local prototype."""
from base64 import b64encode
from hashlib import sha256

from fastapi import Depends, HTTPException, Response
import psycopg
from psycopg.rows import dict_row


def register(app, dsn, authenticate):
    @app.get("/me/export")
    def export(account=Depends(authenticate)):
        with psycopg.connect(dsn, row_factory=dict_row) as db:
            db.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY")
            data = {}
            for name, sql in {
                "account": "SELECT id,created_at FROM accounts WHERE id=%s",
                "identities": "SELECT issuer,subject FROM identities WHERE account_id=%s",
                "profiles": "SELECT id,slot,revision,state FROM profiles WHERE account_id=%s",
                "history": "SELECT profile,h.revision,h.state FROM profile_history h JOIN profiles p ON p.id=h.profile WHERE p.account_id=%s",
                "rewards": "SELECT r.* FROM rewards r JOIN profiles p ON p.id=r.profile WHERE p.account_id=%s",
                "commands": "SELECT c.* FROM commands c JOIN profiles p ON p.id=c.profile WHERE p.account_id=%s",
                "cosmetics": "SELECT item,receipt FROM cosmetics WHERE account=%s",
                "membership": "SELECT guild FROM guild_members WHERE account=%s",
                "contributions": "SELECT guild,event FROM contributions WHERE account=%s",
                "matches": "SELECT id,accepted FROM duels WHERE %s IN (host,opponent)",
                "backups": "SELECT slot,revision,created_at,payload,digest FROM local_backups WHERE account_id=%s",
            }.items():
                data[name] = list(db.execute(sql, (account,)))
            for backup in data["backups"]:
                if sha256(backup["payload"]).digest() != backup.pop("digest"):
                    raise HTTPException(500, "Damaged backup")
                backup["payload"] = b64encode(backup["payload"]).decode("ascii")
            return data

    @app.delete("/me", status_code=204)
    def erase(confirm: bool = False, account=Depends(authenticate)):
        if not confirm:
            raise HTTPException(409, "Explicit confirmation required")
        with psycopg.connect(dsn) as db:
            db.execute("SELECT id FROM accounts WHERE id=%s FOR UPDATE", (account,))
            db.execute("DELETE FROM sessions WHERE account_id=%s", (account,))
            db.execute("DELETE FROM identities WHERE account_id=%s", (account,))
            db.execute("DELETE FROM local_backups WHERE account_id=%s", (account,))
            db.execute("DELETE FROM profiles WHERE account_id=%s", (account,))
            db.execute("DELETE FROM accounts WHERE id=%s", (account,))
        return Response(status_code=204)
