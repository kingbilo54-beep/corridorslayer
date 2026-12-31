"""Fetch only the pinned portable PostgreSQL test tools, without system installation."""
import hashlib
from io import BytesIO
from pathlib import Path
import shutil
import tarfile
import tempfile
from urllib.request import urlopen
from zipfile import ZipFile

NAME = "embedded-postgres-binaries-windows-amd64"
URL = f"https://repo.maven.apache.org/maven2/io/zonky/test/postgres/{NAME}/16.16.0/{NAME}-16.16.0.jar"
SHA256 = "f9244f7a47415f8b777b6113b59209033de598965340926d992a70dcf3f557ad"


def install():
    target = Path(__file__).resolve().parents[1] / "dist" / "onl-db"
    if target.exists():
        raise FileExistsError(target)
    target.parent.mkdir(exist_ok=True)
    with urlopen(URL, timeout=60) as response:
        payload = response.read()
    if hashlib.sha256(payload).hexdigest() != SHA256:
        raise ValueError("Unexpected PostgreSQL archive")
    with tempfile.TemporaryDirectory(dir=target.parent) as tmp, ZipFile(BytesIO(payload)) as jar:
        with jar.open("postgres-windows-x86_64.txz") as stream, tarfile.open(fileobj=stream, mode="r|xz") as tar:
            tar.extractall(tmp, filter="data")
        if not (Path(tmp) / "bin" / "pg_ctl.exe").is_file():
            raise ValueError("Incomplete PostgreSQL tools")
        shutil.move(tmp, target)


if __name__ == "__main__":
    install()
