"""Load and render the actual second-form sheets into a diagnostic contact sheet."""
import json
import os
from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
_data = tempfile.TemporaryDirectory(prefix="cs_phase2_render_", ignore_cleanup_errors=True)
os.environ["CS_DATA_DIR"] = _data.name

import pygame
import main
import pve_system as pve
from boss_phases import BOSS_PHASES
from boss_attack_sequences import BOSS_SEQUENCES
from enemy_animation_system import NEW_ENEMY_ANIMATIONS
from enemy_visual_transitions import hit_flash_sprite


def main_cli():
    pygame.init()
    pygame.display.set_mode((960, 540))
    font = pygame.font.Font(None, 18)
    tile_w, tile_h = 210, 145
    kinds = list(BOSS_PHASES)
    contact = pygame.Surface((tile_w * 6, tile_h * len(kinds)), pygame.SRCALPHA)
    contact.fill((14, 17, 26, 255))
    results = {}
    for row, kind in enumerate(kinds):
        enemy = pve.Enemy("render", 1000, 1000, 20, 0, 0, kind, is_boss=True,
                          boss_phase=2, enraged=True)
        enemy.boss_phase_duration = 1.
        enemy.boss_phase_timer = .5
        states = NEW_ENEMY_ANIMATIONS[kind]["states"]
        actions = BOSS_SEQUENCES.get(kind, {}).get(2, ())
        samples = []

        def capture(label, column=None):
            clip, frames, fps, loop = main._boss_animation_frames(enemy, kind)
            if not frames or clip not in states or states[clip].phase != 2:
                raise AssertionError((kind, label, clip, len(frames)))
            index = main._boss_animation_index(enemy, clip, len(frames), loop, fps)
            frame = frames[index]
            if frame.get_bounding_rect(min_alpha=8).size == (0, 0):
                raise AssertionError((kind, label, "empty frame"))
            frame = hit_flash_sprite(frame, .12 if label == "hurt" else 0.)
            samples.append({"sample": label, "clip": clip, "frame": index, "frames": len(frames)})
            if column is not None:
                area = pygame.Rect(column * tile_w + 5, row * tile_h + 21, tile_w - 10, tile_h - 43)
                scale = min(area.width / frame.get_width(), area.height / frame.get_height())
                preview = pygame.transform.smoothscale(frame, (max(1, round(frame.get_width()*scale)),
                                                               max(1, round(frame.get_height()*scale))))
                contact.blit(preview, preview.get_rect(center=area.center))
                contact.blit(font.render(label, True, (210, 220, 235)),
                             (column * tile_w + 6, row * tile_h + tile_h - 20))

        enemy.boss_phase = 1
        enemy.boss_phase_state = "transforming"
        capture("transform", 0)
        enemy.boss_phase, enemy.boss_phase_state = 2, "combat"
        enemy.boss_anim_state = "idle"
        capture("idle", 1)
        enemy.boss_anim_state, enemy.hurt_t = "hurt", .3
        capture("hurt / flash", 2)
        for i, action in enumerate(actions):
            enemy.boss_sequence_key = action.key
            for label, frame in (("prepare", action.first), ("attack", action.active_start),
                                 ("recovery", action.active_end)):
                enemy.boss_sequence_elapsed = (frame - action.first) / action.fps
                enemy.boss_anim_state = {"prepare": "anticipation", "attack": "attack",
                                        "recovery": "recovery"}[label]
                capture(f"{action.key}/{label}", 3 if i == 0 and label == "attack" else
                        4 if i == 0 and label == "recovery" else None)
        enemy.boss_phase_state = "dying"
        capture("death", 5)
        for col in range(6):
            contact.blit(font.render(kind, True, (155, 195, 235)), (col * tile_w + 6, row * tile_h + 3))
        results[kind] = samples
        main._new_enemy_clip_cache.clear()
    output = ROOT / "reports"
    output.mkdir(exist_ok=True)
    pygame.image.save(contact, str(output / "boss_phase2_render_contact.png"))
    (output / "boss_phase2_render_validation.json").write_text(
        json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print(f"Rendered {sum(map(len, results.values()))} samples for {len(kinds)} forms.")
    pygame.quit()


if __name__ == "__main__":
    main_cli()
