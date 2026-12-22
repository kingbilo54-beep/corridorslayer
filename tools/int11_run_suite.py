"""Run every unittest module in an isolated process to bound Pygame caches."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "artifacts/INT11_KOMMANDO"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    parser = argparse.ArgumentParser()
    parser.add_argument("--rerun", nargs="+", help="Refresh these modules in an existing summary")
    args = parser.parse_args()
    names = sorted({p.name for p in (ROOT / "tests").rglob("test*.py")})
    previous = {}
    if args.rerun:
        previous = {r["module"]: r for r in json.loads(
            (OUT / "suite_summary.json").read_text(encoding="utf-8"))["modules"]}
        if any(name not in names or name not in previous for name in args.rerun):
            parser.error("Unknown module for rerun")
        names = sorted(set(args.rerun))
    results = []
    started = time.monotonic()
    with tempfile.TemporaryDirectory(prefix="cs_int11_suite_", ignore_cleanup_errors=True) as temp:
        for i, name in enumerate(names, 1):
            env = dict(os.environ, SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy",
                       PYGAME_HIDE_SUPPORT_PROMPT="1", PYTHONDONTWRITEBYTECODE="1",
                       CS_DATA_DIR=str(Path(temp) / str(i)))
            t = time.monotonic()
            proc = subprocess.run(
                [sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests",
                 "-p", name, "-q"], cwd=ROOT, env=env, stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
            match = re.search(r"Ran (\d+) tests? in", proc.stdout)
            result = dict(module=name, tests=int(match.group(1)) if match else 0,
                          exit_code=proc.returncode, seconds=round(time.monotonic()-t, 2))
            if proc.returncode or not match:
                result["output"] = proc.stdout
            results.append(result)
            print(f"[{i}/{len(names)}] {name}: {result['tests']} tests, exit {proc.returncode}", flush=True)
    if previous:
        previous.update({r["module"]: r for r in results})
        results = [previous[name] for name in sorted(previous)]
    summary = dict(tests=sum(r["tests"] for r in results),
                   failed_modules=sum(r["exit_code"] != 0 or r["tests"] == 0 for r in results),
                   seconds=round(sum(r["seconds"] for r in results), 2), modules=results)
    (OUT / "suite_summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Total {summary['tests']} tests; {summary['failed_modules']} failed modules", flush=True)
    return int(bool(summary["failed_modules"]))


if __name__ == "__main__":
    sys.exit(main())
