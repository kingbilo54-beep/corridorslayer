"""Run with python -m online.dev against the disposable PostgreSQL cluster."""
import asyncio
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from uuid import uuid4

import httpx
import psycopg

from online import backups, identity
from online.api import create_app
from online.database import migrate
from save_slots import MODULES, SKILLS, SaveSlots, SlotBusyError, initialize_slot
from skilltree_v2.live_profile import load_state


class Prototype(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.dsn = os.environ["CS_ONL_TEST_DSN"]
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        env = patch.dict(os.environ, {"CS_DATA_DIR": str(self.root), "CS_BETA": "0"})
        env.start()
        self.addCleanup(env.stop)
        self.api = httpx.AsyncClient(transport=httpx.ASGITransport(app=create_app(self.dsn)),
                                      base_url="http://127.0.0.1")
        self.addAsyncCleanup(self.api.aclose)

    async def guest(self):
        result = await self.api.post("/guests")
        self.assertEqual(result.status_code, 201)
        return {"Authorization": "Bearer " + result.json()["access_token"]}

    def proof(self, subject):
        with psycopg.connect(self.dsn) as db:
            return {"ticket": identity.issue_ticket(db, subject)}

    async def test_migrations(self):
        migrate(self.dsn)
        with psycopg.connect(self.dsn) as db:
            self.assertEqual(db.execute("SELECT count(*) FROM schema_migrations").fetchone()[0], 1)

    async def test_guest_and_profiles(self):
        self.assertEqual((await self.api.post("/guests", json={"credits": 123})).status_code, 400)
        auth = await self.guest()
        local = SaveSlots(self.root)
        local.create(1, initialize_slot)
        expected = json.loads(local.paths(1)[0].read_bytes())
        ids = set()
        for slot in (1, 2, 3):
            item = (await self.api.get(f"/profiles/{slot}", headers=auth)).json()
            modules = item["state"][MODULES]
            self.assertEqual(modules["credits"], 0)
            self.assertEqual(modules["data_cores"], 0)
            self.assertEqual(modules["levels"], expected["levels"])
            self.assertEqual(modules["cosmetic_hull"], 1)
            self.assertEqual(item["state"][SKILLS], {"levels": {}})
            profile = load_state(modules["skilltree_state"])
            self.assertEqual(profile.profile_id, item["id"])
            ids.add(item["id"])
        self.assertEqual(len(ids), 3)
        self.assertEqual((await self.api.get("/profiles/4", headers=auth)).status_code, 422)
        self.assertEqual((await self.api.post("/profiles/1", headers=auth)).status_code, 405)

    async def test_link_login_and_conflict(self):
        auth, other = await self.guest(), await self.guest()
        subject = str(uuid4())
        before = (await self.api.get("/profiles/1", headers=auth)).json()
        ticket = self.proof(subject)
        linked = await self.api.post("/link", json=ticket, headers=auth)
        self.assertEqual(linked.status_code, 200)
        self.assertEqual((await self.api.post("/login", json=ticket)).status_code, 401)
        self.assertEqual((await self.api.post("/link", json=self.proof(subject), headers=other)).status_code, 409)
        login = await self.api.post("/login", json=self.proof(subject))
        self.assertEqual(login.json()["account_id"], linked.json()["account_id"])
        new_auth = {"Authorization": "Bearer " + login.json()["access_token"]}
        self.assertEqual((await self.api.get("/profiles/1", headers=new_auth)).json(), before)
        self.assertNotEqual((await self.api.get("/profiles/1", headers=other)).json(), before)

    async def test_access_and_expiry(self):
        self.assertEqual((await self.api.get("/profiles/1")).status_code, 401)
        self.assertEqual((await self.api.post("/login", json={"ticket": "a"*43})).status_code, 401)
        auth = await self.guest()
        with psycopg.connect(self.dsn) as db:
            db.execute("UPDATE sessions SET expires_at=now() WHERE digest=%s",
                       (identity.token_hash(auth["Authorization"].split()[1]),))
        self.assertEqual((await self.api.get("/profiles/1", headers=auth)).status_code, 401)

    async def test_backup_revisions_and_restore(self):
        auth, other = await self.guest(), await self.guest()
        before = (await self.api.get("/profiles/1", headers=auth)).json()
        slots = SaveSlots(self.root)
        slots.create(1, initialize_slot)
        modules, skills = slots.paths(1)
        data = json.loads(modules.read_bytes())
        data.update(credits=987654, data_cores=789, pending_idle_report={"credits": 42}, unknown="ä")
        modules.write_bytes(json.dumps(data, ensure_ascii=False).encode())
        skills.write_bytes(b'{"levels": {}, "old":1}\r\n')
        original = (modules.read_bytes(), skills.read_bytes())
        snapshot = backups.snapshot(self.root, 1)
        first = await self.api.post("/backups/1", headers=auth, content=snapshot)
        self.assertEqual(first.json()["revision"], 1)
        self.assertEqual((await self.api.get("/backups/1/1", headers=other)).status_code, 404)
        self.assertEqual((await self.api.post("/backups/2", headers=auth, content=snapshot)).status_code, 422)
        modules.write_bytes(b'{"credits":0}')
        second = await self.api.post("/backups/1", headers=auth, content=backups.snapshot(self.root, 1))
        self.assertEqual(second.json()["revision"], 2)
        downloaded = (await self.api.get("/backups/1/1", headers=auth)).content
        with self.assertRaises(ValueError):
            backups.restore(self.root, 1, downloaded)
        archive = backups.restore(self.root, 1, downloaded, confirmed=True)
        self.assertEqual((archive / MODULES).read_bytes(), b'{"credits":0}')
        self.assertEqual((modules.read_bytes(), skills.read_bytes()), original)
        self.assertEqual((await self.api.get("/profiles/1", headers=auth)).json(), before)

    async def test_concurrent_versions_and_integrity(self):
        auth = await self.guest()
        payload = backups.encode(2, {MODULES: b'{}'})
        replies = await asyncio.gather(*(self.api.post("/backups/2", headers=auth, content=payload)
                                         for _ in range(3)))
        self.assertEqual(sorted(r.json()["revision"] for r in replies), [1, 2, 3])
        self.assertEqual((await self.api.post("/backups/2", headers=auth, content=payload[:-1])).status_code, 422)
        with psycopg.connect(self.dsn) as db:
            db.execute("""UPDATE local_backups SET payload=%s WHERE slot=2 AND revision=1
                          AND account_id=(SELECT account_id FROM sessions WHERE digest=%s)""",
                       (b"broken", identity.token_hash(auth["Authorization"].split()[1])))
        self.assertEqual((await self.api.get("/backups/2/1", headers=auth)).status_code, 500)
        backups.restore(self.root, 2, payload)
        self.assertFalse(SaveSlots(self.root).paths(2)[1].exists())

    async def test_local_guards(self):
        slots = SaveSlots(self.root)
        slots.create(1, initialize_slot)
        raw = backups.snapshot(self.root, 1)
        with slots.acquire(1), self.assertRaises(SlotBusyError):
            backups.restore(self.root, 1, raw, confirmed=True)
        with self.assertRaises(ValueError):
            backups.restore(self.root / "Corridor Slayer Beta", 1, raw)
        with patch.dict(os.environ, {"CS_BETA": "1"}), self.assertRaises(ValueError):
            backups.snapshot(self.root, 1)
        for payload in (raw[:-1], backups.encode(1, {MODULES: b'{}', "../outside": b'{}'})):
            with self.assertRaises(ValueError):
                backups.restore(self.root, 1, payload, confirmed=True)
        self.assertEqual(backups.snapshot(self.root, 1), raw)
        move = os.replace

        def fail_install(source, target):
            if Path(source).parent.name.startswith(".restore-"):
                raise OSError("test")
            move(source, target)

        with patch("online.backups.os.replace", side_effect=fail_install):
            with self.assertRaises(OSError):
                backups.restore(self.root, 1, raw, confirmed=True)
        self.assertEqual(backups.snapshot(self.root, 1), raw)
