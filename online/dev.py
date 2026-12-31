"""Run the prototype against a disposable, loopback-only PostgreSQL cluster."""
import argparse
from contextlib import contextmanager
import os
from pathlib import Path
import secrets
import socket
import subprocess
import tempfile
import unittest

import psycopg
import uvicorn

from .api import create_app
from .database import migrate
from .identity import issue_ticket


@contextmanager
def cluster(binary):
    with tempfile.TemporaryDirectory(prefix="cs-onl-") as tmp:
        root = Path(tmp)
        data = root / "data"
        password = secrets.token_urlsafe(32)
        secret = root / "initial-password"
        secret.write_text(password, encoding="ascii")
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]
        subprocess.run([binary / "initdb", "-D", data, "-U", "prototype",
                        "--auth=scram-sha-256", "--encoding=UTF8", "--locale=C",
                        "--pwfile", secret], check=True, stdout=subprocess.DEVNULL)
        secret.unlink()
        control = [binary / "pg_ctl", "-D", data, "-w"]
        options = f"-h 127.0.0.1 -p {port}"
        if os.name != "nt":
            options += " -c unix_socket_directories=''"
        log = root / "postgres.log"
        started = subprocess.run([*control, "-l", log, "-o", options, "start"],
                                 stdout=subprocess.DEVNULL)
        if started.returncode:
            raise RuntimeError(log.read_text(errors="replace") if log.exists() else "PostgreSQL start failed")
        try:
            dsn = psycopg.conninfo.make_conninfo(host="127.0.0.1", port=port, user="prototype",
                                                 dbname="postgres", password=password)
            migrate(dsn)
            yield dsn, root
        finally:
            subprocess.run([*control, "-m", "fast", "stop"], check=True, stdout=subprocess.DEVNULL)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pg-bin", required=True, type=Path)
    parser.add_argument("--serve", action="store_true")
    args = parser.parse_args()
    with cluster(args.pg_bin.resolve()) as (dsn, root):
        os.environ["CS_DATA_DIR"] = str(root / "isolated")
        if args.serve:
            with psycopg.connect(dsn) as db:
                for purpose in ("link", "login"):
                    path = root / f"{purpose}-ticket.txt"
                    path.write_text(issue_ticket(db, "local-player"), encoding="ascii")
            print("Local test tickets (valid for two minutes)", root, flush=True)
            uvicorn.run(create_app(dsn), host="127.0.0.1", port=8765, access_log=False)
        else:
            os.environ["CS_ONL_TEST_DSN"] = dsn
            suite = unittest.defaultTestLoader.discover("online/tests", pattern="test_*.py")
            if not suite.countTestCases() or not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful():
                raise SystemExit(1)


if __name__ == "__main__":
    main()
