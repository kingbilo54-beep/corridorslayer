"""Isolated SDL desktop comparison with the actual Android artwork. Never use a live slot."""
import argparse
import cProfile
import json
import math
import os
from pathlib import Path
import random
import statistics
import sys
import tempfile
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


def summarize(samples):
    ordered = sorted(samples)
    n = len(ordered)
    return dict(fps=1000 / statistics.mean(samples),
                low=1000 / statistics.mean(ordered[-math.ceil(n / 100):]),
                p95=ordered[math.ceil(.95 * n) - 1], p99=ordered[math.ceil(.99 * n) - 1],
                maximum=ordered[-1])


def load_mobile_poses(apk):
    """Use the resized APK metadata together with the APK sheets, not desktop cell sizes."""
    import tarfile
    import zipfile
    import boss_v3_art
    poses = {}
    with zipfile.ZipFile(apk) as archive, archive.open("assets/private.tar") as stream:
        with tarfile.open(fileobj=stream, mode="r|*") as data:
            for entry in data:
                if "/bosses_V3_motion_poses/" in entry.name and entry.name.endswith("_manifest.json"):
                    boss = Path(entry.name).parent.name
                    poses.setdefault(boss, {}).update(json.load(data.extractfile(entry)))
    boss_v3_art._motion_poses = lambda boss: poses.get(boss, {})


def setup(game, scenario):
    slot = 1 if scenario in ("home", "idle", "campaign") else 2 if scenario == "boss" else 3
    game._activate_slot(slot)
    assert game.active_slot and game.skill_v2_profile
    game.state = game.MENU
    if scenario == "home":
        return
    if scenario == "idle":
        game.idle_mode = True
        game.state = game.PLAYING
    elif scenario in ("endless", "boss_rush"):
        game._open_mode(scenario)
        if scenario == "endless":
            game._endless_start()
        else:
            game._series_start()
    else:
        game.selected_sector = 1 if scenario != "champion" else 14
        game._try_enter_stage(15 if scenario in ("boss", "champion") else 1)
    assert game.state == game.PLAYING, (scenario, game.state)


def populate(combat, factor):
    from pve_system import Projectile
    combat.spawn_queue = 0
    for i in range(round(8 * factor)):
        combat._spawn_single_enemy("lancer" if i % 2 else "skitter")
        enemy = combat.enemies[-1]
        enemy.x, enemy.y = 460 + i % 4 * 100, 100 + i // 4 * 92
    for i in range(round(40 * factor)):
        combat.projectiles.append(Projectile(160 + i % 8 * 30, 80 + i % 10 * 40,
                                             200, 0, 1, (240, 150, 100), 4))
    for i in range(round(4 * factor)):
        combat._spawn_explosion(460 + i * 40, 260, "skitter")


def soak(game, seconds):
    """Measure an uninterrupted desktop session with the 60 FPS clock used by Game.run."""
    import beta_diagnostics as diag
    import pygame
    clock = pygame.time.Clock()
    start = time.monotonic()
    stop = start + seconds
    window = start
    cpu = time.process_time()
    samples = []
    peak = [0, 0, 0]
    while time.monotonic() < stop:
        dt = clock.tick(60) / 1000
        game._advance_frame(dt)
        game.draw()
        assert game.state == game.PLAYING
        combat = game.idle_combat if game.idle_mode else game.pve
        for i, group in enumerate((combat.enemies, combat.projectiles, combat.particles)):
            peak[i] = max(peak[i], len(group))
        samples.append(max(dt * 1000, .001))
        now = time.monotonic()
        if now - window >= 30 or now >= stop:
            print(json.dumps(dict(seconds=round(now-start, 1), rss=diag.resident_mib(),
                                  cpu=100*(time.process_time()-cpu)/(now-window),
                                  peak=peak, frames=len(samples), **summarize(samples))), flush=True)
            window, cpu, samples, peak = now, time.process_time(), [], [0, 0, 0]


def run(scenario, frames, factor):
    import main as app
    import beta_diagnostics as diag
    import pygame
    random.seed(1901)
    game = app.Game()
    # The APK supplies this packed loop instead of the desktop GIF.
    game._menu_gif_path = str(Path(app.__file__).with_name("Bruecke_Hyperlapse_Loop.bgpack"))
    setup(game, scenario)
    if args.soak:
        soak(game, args.soak)
        game.radio.close()
        game.campaign_backgrounds.close()
        game._slot_lock.close()
        pygame.quit()
        return
    combat = game.idle_combat if game.idle_mode else game.pve
    if factor:
        populate(combat, factor)
    timings, updates, renders, rss = [], [], [], []
    counts, phases, casts = [], set(), 0
    import gc
    initial_gc = sum(row["collections"] for row in gc.get_stats())
    profile = cProfile.Profile()
    cpu = time.process_time()
    profile.enable()
    for tick in range(frames):
        if game.state not in (game.MENU, game.PLAYING):
            break
        if scenario == "champion" and combat.boss_ref:
            casts += sum(bool(combat.activate_champ_skill(i)) for i in range(len(combat.champ_skills)))
        if combat.boss_ref:
            phases.add(combat.boss_ref.boss_phase)
        counts.append([len(combat.enemies), len(combat.projectiles), len(combat.particles)])
        started = time.perf_counter()
        game._advance_frame(1 / 30)
        updated = time.perf_counter()
        game.draw()
        finished = time.perf_counter()
        timings.append((finished-started)*1000)
        updates.append((updated-started)*1000)
        renders.append((finished-updated)*1000)
        if tick % 30 == 0:
            rss.append(diag.resident_mib())
    profile.disable()
    duration = sum(timings)
    cpu = 100000 * (time.process_time() - cpu) / duration
    stats = sorted(profile.getstats(), key=lambda item: -item.inlinetime)
    costs = [(getattr(s.code, "co_name", str(s.code)), round(s.inlinetime*1000/len(timings), 4))
             for s in stats[:20]]
    playback = getattr(game.menu_gif, "worker", None) if scenario == "home" else game.campaign_backgrounds.playback
    if playback and playback.error:
        raise playback.error
    result = dict(scene=scenario, factor=factor, frames=len(timings), cpu=cpu, rss=rss,
                  decoded=playback.decoded if playback else 0,
                  gc=sum(row["collections"] for row in gc.get_stats())-initial_gc,
                  initial=counts[0], peak=[max(items) for items in zip(*counts)],
                  phases=sorted(phases), casts=casts, update=statistics.mean(updates),
                  render=statistics.mean(renders), costs=costs, **summarize(timings))
    print(json.dumps(result), flush=True)
    game.radio.close()
    game.campaign_backgrounds.close()
    if hasattr(game.menu_gif, "close"):
        game.menu_gif.close()
    if game._slot_lock:
        game._slot_lock.close()
    pygame.quit()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("apk", type=Path)
    parser.add_argument("scene")
    parser.add_argument("--frames", type=int, default=120)
    parser.add_argument("--factor", type=float, default=0)
    parser.add_argument("--baseline", action="store_true")
    parser.add_argument("--soak", type=int, default=0, help="Duration in wall-clock seconds")
    args = parser.parse_args()
    if args.soak and args.scene != "idle":
        parser.error("Use idle for an uninterrupted session")
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as root:
        os.environ.update(CS_DATA_DIR=root, CS_ANDROID_APK=str(args.apk.resolve()),
                          SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy",
                          PYGAME_HIDE_SUPPORT_PROMPT="1", CS_BETA="1")
        if args.baseline:
            import subprocess
            import types
            for name in ("ui_kit", "campaign_backgrounds", "animated_gif", "main"):
                source = subprocess.check_output(["git", "show", "f9c6c08:" + name + ".py"])
                module = types.ModuleType(name)
                module.__file__ = str(Path(__file__).resolve().parents[1] / (name + ".py"))
                sys.modules[name] = module
                exec(compile(source, module.__file__, "exec"), module.__dict__)
        import main as app
        import beta_launcher
        import pygame
        app.IS_ANDROID = True
        app.SCREEN = pygame.display.set_mode((540, 1170))
        app.ui_kit.set_screen(540, 1170)
        if args.scene in ("boss", "boss_rush", "champion"):
            load_mobile_poses(args.apk)
        beta_launcher.prepare(Path(root))
        run(args.scene, args.frames, args.factor)
