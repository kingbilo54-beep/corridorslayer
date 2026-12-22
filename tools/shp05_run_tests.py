"""Run every unittest once in two isolated worker processes for SHP-05."""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "artifacts/SHP05"
sys.path.insert(0, str(ROOT))


def flatten(suite):
    for item in suite:
        if isinstance(item, unittest.TestSuite):
            yield from flatten(item)
        else:
            yield item


def worker(index, count):
    suite = unittest.defaultTestLoader.discover(str(ROOT / "tests"), pattern="test_*.py",
                                                 top_level_dir=str(ROOT / "tests"))
    tests = list(flatten(suite))
    # Keep whole modules together. Some existing tests share class-level fixtures
    # between classes in the same module.
    sizes = Counter(test.__class__.__module__ for test in tests)
    loads = [0] * count
    assignment = {}
    for module, size in sorted(sizes.items(), key=lambda item: (-item[1], item[0])):
        target = min(range(count), key=lambda i: (loads[i], i))
        assignment[module] = target
        loads[target] += size
    selected = unittest.TestSuite(test for test in tests
                                  if assignment[test.__class__.__module__] == index)
    result = unittest.TextTestRunner(verbosity=1).run(selected)
    summary = dict(discovered=len(tests), run=result.testsRun,
        failures=len(result.failures), errors=len(result.errors),
        skipped=len(result.skipped), expected_failures=len(result.expectedFailures),
        unexpected_successes=len(result.unexpectedSuccesses))
    (OUT / f"worker_{index}.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return 0 if result.wasSuccessful() else 1


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--worker", type=int)
    parser.add_argument("--count", type=int, default=2)
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    if args.worker is not None:
        return worker(args.worker, args.count)
    with tempfile.TemporaryDirectory(prefix="cs_shp05_suite_", ignore_cleanup_errors=True) as tmp:
        env = os.environ.copy()
        env.update(SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy", CS_DATA_DIR=tmp)
        handles = [(OUT / f"worker_{i}.log").open("w", encoding="utf-8") for i in range(args.count)]
        processes = [subprocess.Popen([sys.executable, "-B", str(Path(__file__).resolve()),
                      "--worker", str(i), "--count", str(args.count)],
                      cwd=ROOT, env=env, stdout=handles[i], stderr=subprocess.STDOUT)
                     for i in range(args.count)]
        codes = [p.wait() for p in processes]
        for handle in handles:
            handle.close()
    summaries = [json.loads((OUT / f"worker_{i}.json").read_text(encoding="utf-8"))
                 for i in range(args.count)]
    total = {k: sum(row[k] for row in summaries) for k in summaries[0] if k != "discovered"}
    total["discovered"] = summaries[0]["discovered"]
    total["complete"] = (all(row["discovered"] == total["discovered"] for row in summaries)
                         and total["run"] == total["discovered"])
    (OUT / "suite_summary.json").write_text(json.dumps(total, indent=2), encoding="utf-8")
    print(json.dumps(total, indent=2))
    return 0 if not any(codes) and total["complete"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
