"""Run the complete test suite with isolated saves and bounded Pygame caches."""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "artifacts/CHM09/suite_summary.json"


def run_module(name):
    with tempfile.TemporaryDirectory(prefix="cs_chm_test_", ignore_cleanup_errors=True) as temp:
        env = dict(os.environ, CS_DATA_DIR=temp, SDL_VIDEODRIVER="dummy",
                   SDL_AUDIODRIVER="dummy", PYTHONDONTWRITEBYTECODE="1",
                   PYGAME_HIDE_SUPPORT_PROMPT="1", PYTHONIOENCODING="utf-8")
        start = time.monotonic()
        result = subprocess.run([sys.executable, "-B", "-m", "tools.champion_suite_worker",
                                 name], cwd=ROOT, env=env,
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                encoding="utf-8", errors="replace")
        match = re.search(r"Ran (\d+) tests? in", result.stdout)
        row = dict(module=name, tests=int(match.group(1)) if match else 0,
                   exit_code=result.returncode, seconds=round(time.monotonic()-start, 2))
        if result.returncode or not match:
            # Keep diagnostics in the console, not in a committed report with local paths.
            print(result.stdout[-10000:].encode("ascii", "backslashreplace").decode("ascii"), flush=True)
        return row


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--refresh", nargs="+", help="Refresh selected modules in an existing report")
    args = parser.parse_args()
    available = sorted(p.name for p in (ROOT / "tests").glob("test*.py"))
    previous = {}
    if args.refresh:
        if not OUT.exists() or any(name not in available for name in args.refresh):
            parser.error("Existing report and valid test module names required")
        previous = {row["module"]: row for row in json.loads(
            OUT.read_text(encoding="utf-8"))["results"]}
        names = sorted(set(args.refresh))
    else:
        names = available
    rows = []
    with ThreadPoolExecutor(max_workers=2) as pool:
        for future in as_completed([pool.submit(run_module, name) for name in names]):
            row = future.result()
            rows.append(row)
            print(row["module"], row["tests"], row["exit_code"], flush=True)
    if previous:
        previous.update({row["module"]: row for row in rows})
        rows = [previous[name] for name in available if name in previous]
    rows.sort(key=lambda row: row["module"])
    summary = dict(tests=sum(r["tests"] for r in rows), modules=len(rows),
                   failed_modules=[r["module"] for r in rows if r["exit_code"] or not r["tests"]],
                   results=rows)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print("Total", summary["tests"], "failed modules", len(summary["failed_modules"]))
    return int(bool(summary["failed_modules"]))


if __name__ == "__main__":
    sys.exit(main())
