"""Build the local arm64 debug APK. Run on Linux from an LFS checkout."""
import argparse
import importlib.metadata
import os
from pathlib import Path
import shutil
import subprocess
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]
SDK_LEVEL = 35
NDK_VERSION = "28.2.13676358"
BUILD_TOOLS = "35.0.0"


def command(project, sdk, ndk):
    return [sys.executable, "-m", "pythonforandroid.toolchain", "apk",
            "--private", str(project), "--bootstrap=sdl2", "--arch=arm64-v8a",
            "--dist-name=corridorslayer_beta", "--package=de.corridorslayer.localbeta",
            "--name=Corridor Slayer Beta", "--version=0.1.0", "--allow-backup=false",
            "--orientation=landscape", "--orientation=landscape-reverse",
            "--orientation=portrait", "--orientation=portrait-reverse",
            "--requirements=python3,pygame,numpy,Pillow,openpyxl==3.1.5,et-xmlfile==2.0.0",
            "--sdk-dir", str(sdk), "--ndk-dir", str(ndk), "--android-api", str(SDK_LEVEL),
            "--ndk-api=24", "--minsdk=24", "--local-recipes", str(ROOT / "android/recipes"),
            "--storage-dir", str(ROOT / "dist/p4a")]


def build():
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
    subprocess.run([sys.executable, "-B", str(ROOT / "tools/build_beta.py"),
                    "android", str(project)], check=True)
    subprocess.run([sys.executable, "-B", str(ROOT / "tools/check_beta.py"),
                    "android", str(project)], check=True)
    out = ROOT / "dist/apk"
    out.mkdir(exist_ok=False)
    subprocess.run(command(project, sdk, ndk), cwd=out, check=True)
    apk, = out.glob("*.apk")
    subprocess.run([str(tools / "apksigner"), "verify", "--verbose", str(apk)], check=True)
    with zipfile.ZipFile(apk) as archive:
        files = archive.namelist()
        if ("AndroidManifest.xml" not in files or "assets/private.tar" not in files
                or not any(name.startswith("lib/arm64-v8a/") for name in files)):
            raise ValueError("Incomplete Android package")
    print(apk, apk.stat().st_size)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--print-command", action="store_true")
    args = parser.parse_args()
    if args.print_command:
        sdk = Path(os.environ.get("ANDROIDSDK", "/opt/android-sdk"))
        print(subprocess.list2cmdline(command(ROOT / "dist/android", sdk, sdk / "ndk" / NDK_VERSION)))
    else:
        build()
