"""Verify the checked-out runtime manifests and repository paths without opening saves."""
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def required():
    import campaign_system as campaign
    import normal_enemy_assets as normal
    import boss_v3_art as bosses
    import champion_presentation as champions
    from champion_v2 import RARITY
    paths = {ROOT / name for name in (
        "main.py", "requirements.txt", "audio/catalog.json", "bg_world.jpg",
        "Bruecke_Hyperlapse_Loop.gif", "intro2.mp4", "defeat_animation.mp4",
        "victory_screen.mp4", "normal_enemy_layout.json", "champions/runtime_v1/manifest.json")}
    for sector in range(1, 16):
        for mission in (1, 6, 11):
            paths.add(ROOT / campaign.planet_background_pack_path(sector, mission))
            paths.add(ROOT / campaign.planet_background_path(sector, mission))
    for kind in normal.PROFILES:
        for state in ("idle", "move", "attack", "hurt", "death"):
            paths.add(normal.ROOT / ("enemy_" + kind) / (normal.FILES.get(state, state) + ".png"))
        if kind in ("shard", "carrier"):
            for state in ("fx_impact", "fx_projectile"):
                paths.add(normal.ROOT / ("enemy_" + kind) / (state + ".png"))
    paths.add(bosses.ROOT / "manifest.json")
    for boss in bosses._index():
        paths.add(bosses.ROOT / boss / "manifest.json")
        for key, clip in bosses.manifest(boss)["clips"].items():
            paths.add(bosses.ROOT / boss / clip["sheet"])
            if not key.startswith("effects/"):
                folder, registered = bosses._body_clip(boss, key)
                paths.add(folder / registered["sheet"])
    for champion in RARITY:
        for row in champions.runtime_manifest()[champion].values():
            paths.add(ROOT / "champions/runtime_v1" / row["file"])
    return paths


def check():
    tracked = set(subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT).decode().split("\0"))
    paths = required()
    for path in sorted(paths):
        name = path.relative_to(ROOT).as_posix()
        if name not in tracked or not path.is_file():
            raise ValueError(f"Fehlende Laufzeitdatei: {name}")
        with path.open("rb") as stream:
            if stream.read(48).startswith(b"version https://git-lfs.github.com/spec/"):
                raise ValueError(f"Nicht aufgelöster LFS-Zeiger: {name}")
    print(f"{len(paths)} geprüfte Laufzeitdateien")


if __name__ == "__main__":
    check()
