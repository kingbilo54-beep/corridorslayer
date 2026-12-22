"""Check real-time background prefetch across a complete loop."""
import argparse
import csv
import os
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

import pygame
import campaign_system as campaign
from campaign_bg_pack import read_index
from campaign_backgrounds import CampaignBackgroundRenderer


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--fps", type=int, default=60)
    parser.add_argument("--output", default="artifacts/campaign_background_review/loop_check.csv")
    args = parser.parse_args()
    if args.fps < 1:
        parser.error("--fps must be positive")
    rows = []
    try:
        for size in ((960, 540), (1280, 720)):
            for sector, stage in ((1, 1), (8, 6), (15, 11)):
                pack = campaign.planet_background_pack_path(sector, stage)
                with open(pack, "rb") as stream:
                    duration = read_index(stream).ends_ms[-1] / 1000
                renderer = CampaignBackgroundRenderer()
                try:
                    start, ticks = time.monotonic(), 0
                    while time.monotonic() - start < duration + .5:
                        tick = time.monotonic()
                        renderer.surface(pack, campaign.planet_static_background_path(sector, stage),
                                         tick, size, campaign.planet_background_path(sector, stage))
                        ticks += 1
                        time.sleep(max(0, 1 / args.fps - (time.monotonic() - tick)))
                    playback = renderer.playback
                    rows.append(dict(width=size[0], sector=sector, stage=stage,
                        seconds=round(time.monotonic() - start, 2), ticks=ticks,
                        held_ticks=renderer.held_frames, decoded=playback.decoded,
                        cache_peak_mib=round(playback.peak_bytes / 2**20, 2)))
                finally:
                    renderer.close()
        output = ROOT / args.output
        output.parent.mkdir(parents=True, exist_ok=True)
        with output.open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=rows[0].keys())
            writer.writeheader()
            writer.writerows(rows)
        print(f"{len(rows)} loop checks written to {output}")
    finally:
        pygame.quit()


if __name__ == "__main__":
    main()
