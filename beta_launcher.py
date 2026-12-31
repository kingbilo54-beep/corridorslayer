"""Local beta entry. Never bind a production data directory or import existing saves."""
import logging
import os
from pathlib import Path
import threading
import sys


def beta_directory():
    if os.environ.get("ANDROID_PRIVATE"):
        return Path(os.environ["ANDROID_PRIVATE"]) / "corridor-slayer-beta"
    return Path(os.environ.get("LOCALAPPDATA") or Path.home() / ".local" / "share") / "Corridor Slayer Beta"


def initialize(slot, module_path, skill_path):
    from main import Game
    from module_system import FortressModules
    from rpg_config import xp_for_level
    from rpg_progression import PlayerProgress
    from skilltree_v2 import live_profile, arsenal
    from summon_system import SummonSystem
    from champion_v2 import XP
    from upgrade_unlocks import MODULE_KEYS, module_limit

    Game._initialize_slot(module_path, skill_path)
    if slot == 1:
        return
    m = FortressModules(save_path=module_path)
    hull, level, sector = (8, 24, 8) if slot == 2 else (12, 60, 15)
    cycles = 1 if slot == 2 else 3
    m.cosmetic_hull = hull
    m.highest_campaign, m.highest_stage = sector, 1
    m.ng_plus = 0 if slot == 2 else 10
    m.completed_campaigns = list(range(1, sector + (1 if slot == 3 else 0)))
    m.completed_stages = [(s, n) for s in m.completed_campaigns for n in range(1, 16)]
    m.credits, m.data_cores = (120000, 30) if slot == 2 else (1500000, 300)
    for key in MODULE_KEYS:
        m.get(key).level = module_limit(hull, key)
    if slot == 2:
        m.get("huelle").level = 11
        m.get("kanonen").level = 8
    player = PlayerProgress()
    player.add_xp(sum(xp_for_level(n) for n in range(1, level)))
    service = live_profile.service()
    profile = service.record_level(live_profile.load_state(m.skilltree_state), level)
    for cycle in range(cycles):
        for s in m.completed_campaigns:
            profile = service.record_sector(profile, s, cycle)
    for s, n in service.catalog.awards.bosses:
        if s in m.completed_campaigns:
            profile = service.record_boss(profile, s, n)
    ranks = dict(arsenal.PRESETS[24 if slot == 2 else 36])
    team = SummonSystem()
    if slot == 3:
        ranks.update(arsenal.DRONE_PRESETS[24])
        ranks.update(arsenal.BASTION_PRESETS[12])
        ranks.update(arsenal.SURVIVAL_PRESETS[6])
        ranks.update(arsenal.COMMANDER_PRESETS[6])
        from skilltree_v2.logistics import LOGISTICS_PRESETS
        ranks.update(LOGISTICS_PRESETS[6])
        m.fortress_rooms.update(command=5, lab=3, production=3, navigation_center=4,
                                reactor_chamber=2, defense_center=3, crew_quarters=2)
        m.interior_hangar_rank = 5
        m.interior_hangar_slots = ["hunter", "bomber", "siege", "shield", "jammer", "tech"]
        m.interior_command_loadout = ["focus", "total", "bastion"]
        m.repair_cells = 3
        for i, key in enumerate(("lunara", "ingenieur", "lyra", "nova", "kuroi")):
            team.v2.stars[key], team.v2.xp[key] = 5, XP[80]
            team.equip(i, key)
        from endgame import Mission, record_win
        for grade in (0, 1):
            for area in range(1, 6):
                for n in range(1, 7):
                    if (grade, area, n) != (1, 5, 6):
                        record_win(m, Mission(area, n, grade))
    else:
        m.fortress_rooms["command"] = 1
        m.interior_hangar_rank = 1
    profile = service.commit_draft(profile, ranks)
    m.skilltree_state = live_profile.with_profile(m.skilltree_state, profile)
    m.skilltree_state["stage_records"] = [[cycle, s, n] for cycle in range(cycles)
                                           for s, n in m.completed_stages]
    m.rpg_raw = {"progress": player.serialize(), "summon": team.serialize()}
    if not m.save():
        raise OSError(m.save_error)


def prepare(directory):
    from save_slots import SaveSlots
    from save_store import write_json
    slots = SaveSlots(directory, legacy_dir=directory)
    marker = slots.root / "beta_initialized.json"
    if marker.is_file():
        return
    for slot in (1, 2, 3):
        if not slots.occupied(slot):
            slots.create(slot, lambda m, s: initialize(slot, m, s))
    write_json(marker, {"initialized": True})


def run():
    from beta_diagnostics import configure_log
    directory = beta_directory()
    os.environ.update(CS_DATA_DIR=str(directory), CS_BETA="1")
    if os.environ.get("ANDROID_PRIVATE"):
        # SDL2's native alpha compositor is much faster on Android.
        os.environ["PYGAME_BLEND_ALPHA_SDL2"] = "1"
    sys.dont_write_bytecode = True
    os.chdir(Path(__file__).resolve().parent)
    logger = configure_log(directory)
    threading.excepthook = lambda args: logger.error("Thread", exc_info=(
        args.exc_type, args.exc_value, args.exc_traceback))
    try:
        import time
        started = time.perf_counter()
        if not os.environ.get("ANDROID_PRIVATE"):
            prepare(directory)
        from main import Game
        imported = time.perf_counter()
        game = Game()
        logger.info("startup import_ms=%.1f init_ms=%.1f beta_seed_marker=%s",
                    (imported-started)*1000, (time.perf_counter()-imported)*1000,
                    (directory / "saves/beta_initialized.json").is_file())
        game.run()
    except Exception:
        logger.exception("Beta")
        raise


if __name__ == "__main__":
    run()
