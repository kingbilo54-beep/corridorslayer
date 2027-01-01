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

    async def test_cloud_leases_and_receipts(self):
        from online.cloud import issue_reward

        auth = await self.guest()
        base = "/profiles/1"
        profile = (await self.api.get(base, headers=auth)).json()
        event = uuid4()
        with psycopg.connect(self.dsn) as db:
            issue_reward(db, profile["id"], event, 1000, 3)
        lease = (await self.api.post(base + "/lease", json={}, headers=auth)).json()
        command = dict(operation=str(uuid4()), revision=0, generation=lease["generation"],
                       kind="claim", event=str(event))
        url = base + "/commands"
        responses = await asyncio.gather(*(self.api.post(url, json=command, headers=auth)
                                           for _ in range(3)))
        self.assertEqual([r.status_code for r in responses], [200] * 3)
        self.assertEqual(responses[0].json(), responses[2].json())
        self.assertEqual(responses[0].json()["credits"], 1000)
        for change in (dict(credits=50), dict(event=str(uuid4())),
                       dict(operation=str(uuid4()), revision=1)):
            self.assertIn((await self.api.post(url, headers=auth,
                                               json={**command, **change})).status_code, (409, 422))
        self.assertEqual((await self.api.get("/profiles/2", headers=auth)).json()["revision"], 0)
        subject = str(uuid4())
        await self.api.post("/link", json=self.proof(subject), headers=auth)
        login = await self.api.post("/login", json=self.proof(subject))
        second = {"Authorization": "Bearer " + login.json()["access_token"]}
        self.assertEqual((await self.api.post(base + "/lease", json={}, headers=second)).status_code, 409)
        lease = (await self.api.post(base + "/lease", json={"takeover": True}, headers=second)).json()
        self.assertEqual(lease["generation"], 2)
        new = dict(operation=str(uuid4()), revision=1, generation=2, kind="module", module="kanonen")
        self.assertEqual((await self.api.post(url, headers=auth, json=new)).status_code, 409)
        self.assertEqual((await self.api.post(url, headers=second, json=new)).status_code, 409)
        self.assertEqual(len((await self.api.get(base + "/history", headers=auth)).json()), 2)
        from online.cloud import recover_latest
        with psycopg.connect(self.dsn) as db:
            db.execute("UPDATE profiles SET state='{}' WHERE id=%s", (profile["id"],))
            self.assertEqual(recover_latest(db, profile["id"]), 1)
        recovered = (await self.api.get(base, headers=auth)).json()
        self.assertEqual(recovered["state"][MODULES]["credits"], 1000)
        self.assertEqual((await self.api.post(url, headers=second, json=new)).status_code, 409)
        self.assertEqual((await self.api.get(base, headers=auth)).json()["revision"], 1)

    async def test_beta_pvp_and_privacy(self):
        from online.social import grant_cosmetic
        a, b, outsider = [await self.guest() for _ in range(3)]
        async def account(auth):
            return (await self.api.get("/me/export", headers=auth)).json()["account"][0]["id"]
        first, second = await account(a), await account(b)
        self.assertEqual((await self.api.post("/duels", json={"account": second},
                                              headers=a)).status_code, 403)
        with psycopg.connect(self.dsn) as db:
            for uid in (first, second, await account(outsider)):
                db.execute("INSERT INTO beta_access(account) VALUES (%s)", (uid,))
            grant_cosmetic(db, first, uuid4(), "profile_frame")
        self.assertEqual((await self.api.get("/cosmetics", headers=a)).json(), ["profile_frame"])
        self.assertEqual((await self.api.get("/cosmetics", headers=b)).json(), [])
        match = (await self.api.post("/duels", json={"account": second}, headers=a)).json()["id"]
        url = "/duels/" + match
        self.assertEqual((await self.api.get(url, headers=outsider)).status_code, 404)
        self.assertEqual((await self.api.post(url + "/accept", headers=a)).status_code, 409)
        self.assertEqual((await self.api.post(url + "/accept", headers=b)).status_code, 200)
        for turn in (1, 2, 3):
            data = dict(turn=turn, action="guard")
            self.assertEqual((await self.api.post(url + "/move", json=data, headers=a)).status_code, 200)
            self.assertEqual((await self.api.post(url + "/move", json=data, headers=a)).status_code, 409)
            result = await self.api.post(url + "/move", json=dict(turn=turn, action="strike"), headers=b)
        self.assertEqual(result.json()["score"], [3, 0])
        self.assertTrue(result.json()["finished"])
        self.assertEqual((await self.api.delete("/me", headers=a)).status_code, 409)
        self.assertEqual((await self.api.delete("/me?confirm=true", headers=a)).status_code, 204)
        self.assertEqual((await self.api.get("/me/export", headers=a)).status_code, 401)
        self.assertEqual(await account(b), second)

    async def test_guild_challenge_requires_distinct_verified_members(self):
        from online.cloud import issue_reward
        a, b = await self.guest(), await self.guest()
        ids = [(await self.api.get("/me/export", headers=auth)).json()["account"][0]["id"]
               for auth in (a, b)]
        with psycopg.connect(self.dsn) as db:
            for uid in ids:
                db.execute("INSERT INTO beta_access(account) VALUES (%s)", (uid,))
        guild = (await self.api.post("/guilds", json={"name": uuid4().hex[:12]}, headers=a)).json()["id"]
        url = "/guilds/" + guild
        self.assertEqual((await self.api.post(url + "/join", headers=b)).status_code, 409)
        await self.api.post(url + "/invite", json={"account": ids[1]}, headers=a)
        self.assertEqual((await self.api.post(url + "/join", headers=b)).status_code, 200)
        for i, auth in enumerate((a, b)):
            event = uuid4()
            profile = (await self.api.get("/profiles/1", headers=auth)).json()["id"]
            with psycopg.connect(self.dsn) as db:
                issue_reward(db, profile, event, 100, 0)
            data = dict(slot=1, event=str(event))
            self.assertEqual((await self.api.post(url + "/challenge", headers=auth, json=data)).status_code, 409)
            await self.api.post("/profiles/1/lease", json={}, headers=auth)
            claim = dict(operation=str(uuid4()), revision=0, generation=1, kind="claim", event=str(event))
            self.assertEqual((await self.api.post("/profiles/1/commands", json=claim, headers=auth)).status_code, 200)
            result = await self.api.post(url + "/challenge", json=data, headers=auth)
            self.assertEqual(result.json()["complete"], i == 1)
            self.assertEqual((await self.api.post(url + "/challenge", headers=auth, json=data)).status_code, 409)

    async def test_migrations(self):
        migrate(self.dsn)
        with psycopg.connect(self.dsn) as db:
            self.assertEqual(db.execute("SELECT count(*) FROM schema_migrations").fetchone()[0],
                             len(list(Path("online/migrations").glob("*.sql"))))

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
