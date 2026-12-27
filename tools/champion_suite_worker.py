"""Single-module worker for champion_suite, with bounded test video reuse."""
from functools import lru_cache
import sys
import unittest


def main():
    name = sys.argv[1]
    if name in ("test_skilltree_arena_ui.py", "test_targeted_technical_repairs.py"):
        import main as app
        original = app.load_video_any

        @lru_cache(maxsize=8)
        def shared_video(candidates, label):
            return original(candidates, label)

        app.load_video_any = lambda candidates, label="Video": shared_video(tuple(candidates), label)
    suite = unittest.defaultTestLoader.discover("tests", pattern=name)
    result = unittest.TextTestRunner(verbosity=1).run(suite)
    import logging
    logging.shutdown()
    return int(not result.wasSuccessful())


if __name__ == "__main__":
    sys.exit(main())
