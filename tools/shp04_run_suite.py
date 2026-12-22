"""Run the complete unittest suite with a fresh process for each test module.

Large Pygame surfaces and GIF decoder threads are released when each worker
exits. All tests in a module retain their normal unittest ordering.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from functools import lru_cache
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
TESTS = ROOT / "tests"
OUT = ROOT / "artifacts/SHP04_05_FINAL/suite_isolated"


def worker(name):
    sys.path[:0] = [str(ROOT), str(TESTS)]
    suite = unittest.defaultTestLoader.discover(str(TESTS), pattern=name, top_level_dir=str(TESTS))
    # These UI regression modules construct many games. Share their actual,
    # read-only decoded video frames within the worker to avoid decoding the
    # same clips hundreds of times. No tests or game behaviours are skipped.
    if name in ("test_skilltree_arena_ui.py", "test_targeted_technical_repairs.py"):
        import main as app
        original_loader = app.load_video_any
        @lru_cache(maxsize=8)
        def shared_video(candidates, label):
            return original_loader(candidates, label)
        app.load_video_any = lambda candidates, label="Video": shared_video(tuple(candidates), label)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    summary = dict(module=name, run=result.testsRun, failures=len(result.failures),
                   errors=len(result.errors), skipped=len(result.skipped),
                   expected_failures=len(result.expectedFailures),
                   unexpected_successes=len(result.unexpectedSuccesses))
    (OUT / (name + ".json")).write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return 0 if result.wasSuccessful() else 1


def run_module(name):
    with tempfile.TemporaryDirectory(prefix="cs_shp04_test_", ignore_cleanup_errors=True) as tmp:
        env = os.environ.copy()
        env.update(CS_DATA_DIR=tmp, SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy",
                   PYTHONDONTWRITEBYTECODE="1", PYGAME_HIDE_SUPPORT_PROMPT="1")
        with (OUT / (name + ".log")).open("w", encoding="utf-8") as log:
            code = subprocess.run([sys.executable, "-B", str(Path(__file__).resolve()),
                                   "--worker", name], cwd=ROOT, env=env,
                                  stdout=log, stderr=subprocess.STDOUT).returncode
    path = OUT / (name + ".json")
    return name, code, json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--worker")
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    if args.worker:
        return worker(args.worker)
    names = sorted(p.name for p in TESTS.glob("test_*.py"))
    # Remove only prior results for these exact output names to prevent stale summaries.
    for name in names:
        path = OUT / (name + ".json")
        if path.exists():
            path.unlink()
    rows = []
    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = [pool.submit(run_module, name) for name in names]
        for future in as_completed(futures):
            name, code, row = future.result()
            rows.append((name, code, row))
            print(f"{name}: {'OK' if code == 0 else 'FAILED'}", flush=True)
    totals = {k: sum(row[k] for _, _, row in rows if row)
              for k in ("run", "failures", "errors", "skipped", "expected_failures", "unexpected_successes")}
    totals.update(modules=len(names), completed=sum(row is not None for _, _, row in rows),
                  failed_modules=[name for name, code, row in rows if code or row is None])
    (OUT / "suite_summary.json").write_text(json.dumps(totals, indent=2), encoding="utf-8")
    print(json.dumps(totals, indent=2))
    return int(bool(totals["failed_modules"]))


if __name__ == "__main__":
    raise SystemExit(main())
