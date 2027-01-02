"""Build the local arm64 debug APK. Run on Linux from an LFS checkout."""
import argparse
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
SDK_LEVEL = 35
NDK_VERSION = "28.2.13676358"
BUILD_TOOLS = "35.0.0"


def command(project, sdk, ndk):
    return [sys.executable, "-m", "pythonforandroid.toolchain", "apk",
            "--private", str(project), "--hook", str(ROOT / "android/asset_hook.py"),
            "--add-asset", str(project.parent / "assets") + ":cs", "--bootstrap=sdl2", "--arch=arm64-v8a",
            "--dist-name=corridorslayer_beta", "--package=de.corridorslayer.localbeta",
            "--name=Corridor Slayer Beta", "--version=0.1.7", "--allow-backup=false",
            "--orientation=landscape", "--orientation=landscape-reverse",
            "--orientation=portrait", "--orientation=portrait-reverse",
            "--requirements=python3,pygame,numpy,Pillow,openpyxl==3.1.5,et-xmlfile==2.0.0",
            "--sdk-dir", str(sdk), "--ndk-dir", str(ndk), "--android-api", str(SDK_LEVEL),
            "--ndk-api=24", "--minsdk=24", "--local-recipes", str(ROOT / "android/recipes"),
            "--storage-dir", str(ROOT / "dist/p4a")]


def verify(apk, tools):
    subprocess.run([str(tools / "apksigner"), "verify", "--verbose", "--print-certs",
                    str(apk)], check=True)
    subprocess.run([str(tools / "zipalign"), "-c", "-P", "16", "4", str(apk)], check=True)
    info = subprocess.check_output([str(tools / "aapt"), "dump", "badging", str(apk)], text=True)
    for line in info.splitlines():
        if line.startswith(("package:", "sdkVersion:", "targetSdkVersion:", "native-code:",
                            "launchable-activity:", "application-debuggable")):
            print(line)
    if "package: name='de.corridorslayer.localbeta'" not in info or "arm64-v8a" not in info:
        raise ValueError("Unexpected Android package or ABI")
    permissions = subprocess.check_output([str(tools / "aapt"), "dump", "permissions", str(apk)], text=True)
    if "android.permission.INTERNET" in permissions:
        raise ValueError("Unexpected network permission")
    with zipfile.ZipFile(apk) as archive:
        files = archive.namelist()
        if ("AndroidManifest.xml" not in files or "assets/private.tar" not in files
                or not any(name.startswith("lib/arm64-v8a/") for name in files)):
            raise ValueError("Incomplete Android package")
        native = "lib/arm64-v8a/"
        for library in ("libSDL2.so", "libSDL2_image.so", "libSDL2_mixer.so", "libSDL2_ttf.so",
                        "libmain.so", "libpybundle.so"):
            if native + library not in files:
                raise ValueError(f"Missing library {library}")
        if not any(path.startswith(native + "libpython3.") for path in files):
            raise ValueError("Missing Python runtime")
        with archive.open(native + "libpybundle.so") as stream, tarfile.open(fileobj=stream, mode="r|*") as tar:
            packages = {entry.name.split("site-packages/")[-1].split("/")[0] for entry in tar}
        required = {"pygame", "numpy", "PIL", "openpyxl", "et_xmlfile"}
        if required - packages:
            raise ValueError(f"Missing Python packages {required - packages}")
        print("Python packages", sorted(required))
        manifest = None
        paths = {}
        with archive.open("assets/private.tar") as stream, tarfile.open(fileobj=stream, mode="r|*") as tar:
            for entry in tar:
                if entry.isfile():
                    name = entry.name.removeprefix("./")
                    paths[name] = entry.size
                    if name == "beta_manifest.json":
                        manifest = json.load(tar.extractfile(entry))
        if not manifest or manifest.get("platform") != "android" or not manifest.get("files"):
            raise ValueError("Missing Android manifest")
        external = {name.removeprefix("assets/cs/"): archive.getinfo(name)
                    for name in files if name.startswith("assets/cs/")}
        if external.keys() - manifest["files"].keys():
            raise ValueError("Unlisted external asset")
        for path, size in manifest["files"].items():
            name = "game/" + path
            if name.endswith(".py") and name + "c" in paths:
                continue
            if path in external:
                if paths.get(name) != 0 or external[path].file_size != size:
                    raise ValueError(f"Incorrect external asset {path}")
                if external[path].compress_type != zipfile.ZIP_STORED:
                    raise ValueError(f"Unexpected compression {path}")
                continue
            if paths.get(name) != size:
                raise ValueError(f"Missing or incomplete runtime file {name}")
        for name in ("main", "game/main", "game/beta_launcher", "game/beta_diagnostics"):
            if not any(name + ext in paths for ext in (".py", ".pyc")):
                raise ValueError(f"Missing application module {name}")
        if sum(path.endswith(".bgpack") for path in paths) != (53 if external else 45):
            raise ValueError("Background pack count mismatch")
        if any(set(Path(path).parts) & {"saves", "online", "asset_archive", "bosses_V2", "Vorschau"}
               or Path(path).name in ("corridor_slayer_modules.json", "corridor_slayer_skills.json",
                                      "beta_initialized.json", "last_active.json")
               for path in paths):
            raise ValueError("Unexpected files in APK")
        print("Private archive bytes", archive.getinfo("assets/private.tar").file_size,
              "external assets", len(external))
        print("Private files", len(paths), "verified runtime files", len(manifest["files"]),
              "native files", sum(p.startswith("lib/") for p in files))
    with apk.open("rb") as stream:
        print(apk, apk.stat().st_size, hashlib.file_digest(stream, "sha256").hexdigest())


def split_assets(project, folder):
    """Keep filename discovery intact without unpacking bulk art during startup."""
    private, assets = folder / "private", folder / "assets"
    shutil.copytree(project, private, copy_function=os.link,
                    ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    for path in (private / "game").rglob("*"):
        name = path.relative_to(private / "game")
        if not path.is_file() or not (path.suffix == ".bgpack" or (
                path.suffix == ".png" and name.parts[0] in {
                    "boss_battle_spritesheets", "new_normal_enemy_assets", "new_enemy_asstes",
                    "ship_assets", "champions"})):
            continue
        dest = assets / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        path.rename(dest)
        path.touch()
    return private


def build(prepared=False):
    if not sys.platform.startswith("linux"):
        raise SystemExit("Android-Build benötigt Linux x86-64 mit JDK 17, Android SDK und NDK.")
    if importlib.metadata.version("python-for-android") != "2026.5.9":
        raise SystemExit("Installiere android/requirements-build.txt.")
    sdk = Path(os.environ["ANDROIDSDK"]).resolve()
    ndk = sdk / "ndk" / NDK_VERSION
    tools = sdk / "build-tools" / BUILD_TOOLS
    for path in (sdk / f"platforms/android-{SDK_LEVEL}/android.jar",
                 ndk / "source.properties", tools / "apksigner"):
        if not path.is_file():
            raise SystemExit(f"Fehlende SDK-Komponente {path}")
    if not shutil.which("javac"):
        raise SystemExit("JDK 17 fehlt.")
    project = ROOT / "dist/android"
    if not prepared:
        subprocess.run([sys.executable, "-B", str(ROOT / "tools/build_beta.py"),
                        "android", str(project)], check=True)
    subprocess.run([sys.executable, "-B", str(ROOT / "tools/check_beta.py"),
                    "android", str(project)], check=True)
    out = ROOT / "dist/apk"
    out.mkdir(exist_ok=True)
    # p4a creates bytecode alongside the source files. Keep the checked staging
    # directory reusable and avoid duplicating the large read-only assets.
    with tempfile.TemporaryDirectory(dir=out) as temp:
        # p4a creates a fresh venv over a cached one. Mixed pip versions can
        # break imports on rebuild. Keep only the existing native recipe cache.
        cached = ROOT / "dist/p4a/build/venv"
        if (cached / "pyvenv.cfg").is_file():
            cached.rename(Path(temp) / "old-pip-env")
        private = split_assets(project, Path(temp))
        subprocess.run(command(private, sdk, ndk), cwd=out, check=True)
    apk = out / "corridorslayer_beta-debug-0.1.7.apk"
    verify(apk, tools)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--print-command", action="store_true")
    parser.add_argument("--prepared", action="store_true", help="Validate and build existing dist/android")
    parser.add_argument("--verify", type=Path, help="Inspect an existing signed APK")
    args = parser.parse_args()
    if args.verify:
        verify(args.verify.resolve(), Path(os.environ["ANDROIDSDK"]) / "build-tools" / BUILD_TOOLS)
    elif args.print_command:
        sdk = Path(os.environ.get("ANDROIDSDK", "/opt/android-sdk"))
        print(subprocess.list2cmdline(command(ROOT / "dist/android", sdk, sdk / "ndk" / NDK_VERSION)))
    else:
        build(args.prepared)
