"""Run the full unittest suite in isolated worker groups for BAL-06–08."""
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def run_group(files):
    with tempfile.TemporaryDirectory(prefix="cs_bal_tests_") as temp:
        env = dict(os.environ, CS_DATA_DIR=temp, SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy",
                   PYGAME_HIDE_SUPPORT_PROMPT="1", PYTHONDONTWRITEBYTECODE="1",
                   PYTHONPATH=os.pathsep.join((str(ROOT / "tests"), str(ROOT))))
        return subprocess.run([sys.executable, "-B", "-m", "unittest", "-q", *files],
                              cwd=ROOT, env=env, text=True, capture_output=True)


if __name__ == "__main__":
    files = sorted(p.stem for p in (ROOT / "tests").glob("test_*.py"))
    groups = [files[i::4] for i in range(4)]
    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(run_group, groups))
    output = "\n".join(f"Group {i+1} exit {r.returncode}\n{r.stdout}\n{r.stderr}"
                       for i, r in enumerate(results))
    (ROOT / "artifacts/BAL0608_implementation_tests.log").write_text(output, encoding="utf-8")
    print("Exit codes", [r.returncode for r in results], flush=True)
    sys.exit(int(any(r.returncode for r in results)))
