"""Collect an authorized phone's beta timings and thermal status without reading saves."""
import argparse
from datetime import datetime
import json
from pathlib import Path
import re
import subprocess
import time

PACKAGE = "de.corridorslayer.localbeta"


def collect(adb, seconds, output):
    def call(*args, optional=False):
        result = subprocess.run([adb, *args], capture_output=True, timeout=30)
        if result.returncode and not optional:
            raise RuntimeError("ADB command failed. Check USB authorization and the beta installation.")
        return result.stdout if result.returncode == 0 else b""

    if call("get-state").strip() != b"device":
        raise RuntimeError("No authorized device")
    model = call("shell", "getprop", "ro.product.model").decode().strip()
    if not model.startswith("SM-S901"):
        raise ValueError(f"Expected Galaxy S22, got {model}")
    output.mkdir(parents=True, exist_ok=False)
    package = call("shell", "dumpsys", "package", PACKAGE).decode(errors="replace")
    version = re.search(r"versionName=([^\s]+)", package)
    if not version:
        raise RuntimeError("Beta package unavailable")

    def snapshot(label):
        for suffix in ("", ".1", ".2"):
            data = call("exec-out", "run-as", PACKAGE, "cat",
                        "files/corridor-slayer-beta/beta.log" + suffix, optional=True)
            if data:
                (output / (label + ".log" + suffix)).write_bytes(data)

    snapshot("before")
    start = time.monotonic()
    with (output / "device.jsonl").open("w", encoding="utf-8") as file:
        while True:
            thermal = call("shell", "dumpsys", "thermalservice", optional=True).decode(errors="replace")
            status = re.search(r"Thermal Status\s*[:=]\s*(\d+)", thermal, re.I)
            battery = call("shell", "dumpsys", "battery", optional=True).decode(errors="replace")
            temp = re.search(r"temperature:\s*(-?\d+)", battery)
            row = dict(model=model, version=version[1], seconds=round(time.monotonic()-start, 1),
                       thermal=int(status[1]) if status else None,
                       battery_c=int(temp[1])/10 if temp else None)
            print(json.dumps(row), file=file, flush=True)
            if time.monotonic() - start >= seconds:
                break
            time.sleep(min(30, max(0, seconds - (time.monotonic() - start))))
    snapshot("after")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--adb", default="dist/s22/platform-tools/adb.exe")
    parser.add_argument("--seconds", type=int, default=1800)
    args = parser.parse_args()
    collect(args.adb, args.seconds, Path("dist/r2-01") / datetime.now().strftime("%Y%m%d-%H%M%S"))
