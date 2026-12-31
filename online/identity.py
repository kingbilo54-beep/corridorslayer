"""Local test issuer only. No HTTP endpoint can mint identity proofs."""
from hashlib import sha256
import json
from pathlib import Path
import secrets
from tempfile import TemporaryDirectory
from uuid import uuid4

from psycopg.types.json import Jsonb

from save_slots import MODULES, SKILLS, SLOT_COUNT, initialize_slot

ISSUER = "local-test"


def token_hash(token):
    return sha256(token.encode()).digest()


def issue_ticket(db, subject):
    if not subject or len(subject) > 128:
        raise ValueError("Invalid test subject")
    token = secrets.token_urlsafe(32)
    db.execute("""INSERT INTO login_tickets VALUES (%s, %s, now() + interval '2 minutes')""",
               (token_hash(token), subject))
    return token


def redeem(db, ticket):
    row = db.execute("""DELETE FROM login_tickets WHERE digest = %s AND expires_at > now()
                        RETURNING subject""", (token_hash(ticket),)).fetchone()
    return row[0] if row else None


def session(db, account):
    token = secrets.token_urlsafe(32)
    db.execute("""INSERT INTO sessions VALUES (%s, %s, now() + interval '10 minutes')""",
               (token_hash(token), account))
    return {"account_id": str(account), "access_token": token, "expires_in": 600}


def new_guest(db):
    account = uuid4()
    db.execute("INSERT INTO accounts (id) VALUES (%s)", (account,))
    for slot in range(1, SLOT_COUNT + 1):
        profile = uuid4()
        with TemporaryDirectory(prefix="cs-online-") as tmp:
            root = Path(tmp)
            initialize_slot(root / MODULES, root / SKILLS, str(profile))
            state = {name: json.loads((root / name).read_bytes()) for name in (MODULES, SKILLS)}
        db.execute("INSERT INTO profiles VALUES (%s, %s, %s, %s)",
                   (account, slot, profile, Jsonb(state)))
    return session(db, account)
