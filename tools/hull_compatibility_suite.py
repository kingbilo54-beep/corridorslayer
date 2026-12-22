"""Run the full suite with isolated saves and separate compatibility evidence."""
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "artifacts/HULL_COMPATIBILITY"


def run_module(name):
    with tempfile.TemporaryDirectory(prefix="cs_hull_suite_", ignore_cleanup_errors=True) as tmp:
        base = Path(tmp)
        env = os.environ.copy()
        env.update(CS_DATA_DIR=str(base / "data"), SDL_VIDEODRIVER="dummy",
                   SDL_AUDIODRIVER="dummy", PYTHONDONTWRITEBYTECODE="1",
                   PYGAME_HIDE_SUPPORT_PROMPT="1", PYTHONUTF8="1")
        code = ("from pathlib import Path; import sys; import tools.shp07_run_suite as r; "
                "r.OUT=Path(sys.argv[1]); r.OUT.mkdir(parents=True,exist_ok=True); "
                "sys.exit(r.worker(sys.argv[2]))")
        result = subprocess.run([sys.executable, "-B", "-c", code, str(base / "results"), name],
                                cwd=ROOT, env=env, stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT)
        path = base / "results" / (name + ".json")
        row = json.loads(path.read_bytes()) if path.exists() else None
        return name, result.returncode, row, (result.stdout.decode(errors="replace")[-6000:]
                                               if result.returncode else "")


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    OUT.mkdir(parents=True, exist_ok=True)
    names = sorted(p.name for p in (ROOT / "tests").glob("test_*.py"))
    results = []
    with ThreadPoolExecutor(max_workers=2) as pool:
        for future in as_completed([pool.submit(run_module, name) for name in names]):
            row = future.result()
            results.append(row)
            print(row[0], "OK" if row[1] == 0 and row[2] else "FAILED", flush=True)
            if row[3]:
                print(row[3], flush=True)
    summary = {k: sum(row[k] for _, _, row, _ in results if row)
               for k in ("run", "failures", "errors", "skipped",
                         "expected_failures", "unexpected_successes")}
    summary.update(modules=len(names), completed=sum(row is not None for _, _, row, _ in results),
                   failed_modules=[name for name, code, row, _ in results if code or not row])
    (OUT / "suite_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2), flush=True)
    return bool(summary["failed_modules"])


if __name__ == "__main__":
    sys.path.insert(0, str(ROOT))
    raise SystemExit(main())