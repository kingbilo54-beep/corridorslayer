"""Run the staged beta in a temporary sandbox. This is a desktop SDL test only."""
import argparse
import json
import logging
import os
from pathlib import Path
import subprocess
import sys
import tempfile


def check(platform):
    import beta_launcher
    from beta_diagnostics import configure_log, resident_mib
    from save_store import user_data_dir
    from campaign_bg_pack import read_index, read_frame
    from campaign_system import planet_background_pack_path
    from modular_ship_renderer import ModularShipRenderer
    import boss_v3_art as bosses
    import normal_enemy_assets as normal
    import champion_presentation
    import modular_weapon_fx
    import main
    import pygame

    directory = beta_launcher.beta_directory()
    assert user_data_dir() == directory
    configure_log(directory)
    beta_launcher.prepare(directory)
    game = main.Game()
    if game.state == game.INTRO:
        game._fire("skip")
    if platform == "windows":
        assert game.intro_frames and game.victory_frames and game.defeat_frames
    else:
        assert main.IS_ANDROID and game.defeat_frames
    game.draw()
    renderer = ModularShipRenderer()
    for level in range(1, 16):
        assert modular_weapon_fx.ready(level), level
    for hull in range(1, 13):
        for gun in range(1, 16):
            for engine in range(1, 16):
                assert renderer.ready(hull, gun, engine), (hull, gun, engine)
    for sector in range(1, 16):
        for stage in (1, 6, 11):
            with open(planet_background_pack_path(sector, stage), "rb") as stream:
                info = read_index(stream)
                assert info.size == ((640, 360) if platform == "android" else (1280, 720))
                for i in (0, len(info.frames)-1):
                    assert read_frame(stream, info, i).startswith(bytes.fromhex("ffd8"))
    for kind in normal.PROFILES:
        assert normal.clip(kind, "idle")
    for kind in bosses._index():
        assert bosses.body_frames(kind, "phase1/idle", 160), kind
    for hero in ("lunara", "ingenieur", "nova", "lyra", "kuroi", "solaris"):
        assert champion_presentation.frame(hero, "idle", 0, 96) is not None
    for slot, hull, level, sector in ((1, 1, 1, 1), (2, 8, 24, 8), (3, 12, 60, 15)):
        game._fire("slot_load")
        game._fire(f"slot_choose_{slot}")
        assert game.active_slot == slot, game._slot_error
        assert (game.modules.ship_hull_level, game.rpg.level) == (hull, level)
        game.draw()
        game._fire("btn_settings")
        game.draw()
        assert "set_diagnostics" in game._ui
        rect = game._ui["set_diagnostics"].rect
        x, y = rect.center
        width, height = pygame.display.get_surface().get_size()
        for event_type in (pygame.FINGERDOWN, pygame.FINGERUP):
            pygame.event.post(pygame.event.Event(event_type, x=x/width, y=y/height,
                                                 finger_id=1, touch_id=1))
        game.handle_events()
        assert game.diagnostics.enabled
        game.draw()
        game.draw()
        assert game.diagnostics.image is not None and resident_mib() > 0
        game._fire("set_diagnostics")
        game._fire("set_back")
        game.state = game.STAGES
        game.selected_sector = sector
        game._try_enter_stage(1)
        assert game.state == game.PLAYING
        for _ in range(90):
            game.update(1/30)
            if game.pve.enemies:
                break
        game.draw()
        assert game.pve.enemies and not game.campaign_backgrounds.failed
        if platform == "android":
            pygame.event.post(pygame.event.Event(pygame.APP_WILLENTERBACKGROUND))
            game.handle_events()
            assert game.state == game.PAUSED and game._backgrounded
            pygame.event.post(pygame.event.Event(pygame.APP_DIDENTERFOREGROUND))
            game.handle_events()
            assert not game._backgrounded and game.state == game.PAUSED
        print("Slot", slot, "R", hull, "L", level, "RSS", round(resident_mib()), flush=True)
        assert game._return_to_title()
        snapshot = game.save_slots.paths(slot)[0].read_bytes()
        beta_launcher.prepare(directory)
        assert game.save_slots.paths(slot)[0].read_bytes() == snapshot
    game.radio.close()
    game.campaign_backgrounds.close()
    pygame.quit()
    logging.shutdown()
    assert (directory / "beta.log").is_file()
    print(platform, "desktop smoke OK")


def launch(path, platform):
    path = path.resolve()
    game = path / "game"
    manifest = json.loads((path / "beta_manifest.json").read_text(encoding="utf-8"))
    actual = {p.relative_to(game).as_posix(): p.stat().st_size for p in game.rglob("*")
              if p.is_file() and "__pycache__" not in p.parts}
    if manifest["platform"] != platform or manifest["files"] != actual:
        raise ValueError("Incomplete or unexpected beta files")
    interpreter = path / "runtime/python.exe" if platform == "windows" else sys.executable
    with tempfile.TemporaryDirectory(prefix="cs_beta_smoke_", ignore_cleanup_errors=True) as temp:
        env = dict(os.environ, SDL_AUDIODRIVER="dummy", SDL_VIDEODRIVER="dummy",
                   PYGAME_HIDE_SUPPORT_PROMPT="1", CS_BETA="1", CS_BETA_SMOKE="1", LOCALAPPDATA=temp)
        for key in ("ANDROID_PRIVATE", "ANDROID_ARGUMENT", "ANDROID_ENTRYPOINT", "PYDROID3", "PYDROID"):
            env.pop(key, None)
        if platform == "android":
            env["ANDROID_PRIVATE"] = temp
        folder = Path(temp) / ("corridor-slayer-beta" if platform == "android" else "Corridor Slayer Beta")
        env["CS_DATA_DIR"] = str(folder)
        subprocess.run([str(interpreter), "-B", str(Path(__file__).resolve()), "--child",
                        platform, str(path)], cwd=game, env=env, check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("platform", choices=("windows", "android"))
    parser.add_argument("path", type=Path)
    parser.add_argument("--child", action="store_true")
    args = parser.parse_args()
    if args.child:
        if os.environ.get("CS_BETA_SMOKE") != "1":
            raise ValueError("Isolated smoke-test process required")
        sys.path.insert(0, str(args.path / "game"))
        check(args.platform)
    else:
        launch(args.path, args.platform)
