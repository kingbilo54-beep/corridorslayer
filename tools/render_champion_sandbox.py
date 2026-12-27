"""Render CHM-08 test-only choreography over the actual Pygame combat view.

The overlay is a proposal preview, not production combat or approved values.
"""
import os
import tempfile
from pathlib import Path


def main():
    with tempfile.TemporaryDirectory(prefix="cs_chm_preview_", ignore_cleanup_errors=True) as temp:
        os.environ.update(CS_DATA_DIR=temp, SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy")
        import pygame
        import main as app
        from PIL import Image
        from champion_assets import load_sheets
        from champion_presentation import frame
        from tools.champion_balance_sandbox import TEST_ONLY
        from tests.test_arsenal_v2 import enemy

        game = app.Game()
        game.idle_mode = False
        game.state = game.PLAYING
        game._prev_state, game._fade = game.PLAYING, 0.
        game.pve.enemies = [enemy(350, 270), enemy(400, 245), enemy(410, 305)]
        game.pve._dodge_base_center = (100., 270.)
        game.draw()
        background = app.SCREEN.copy()
        s, ox, oy, _, _ = game._view()
        s, ox, oy = app.combat_render_view(s, ox, oy)
        def T(x, y):
            return ox + x*s, oy + y*s

        def blit(key, clip, local, pos, size, loop=False):
            spec = load_sheets(key).get(clip)
            if not spec:
                return
            img = frame(key, clip, max(0., local), max(8, int(size*s)), loop)
            x, y = T(*pos)
            app.SCREEN.blit(img, (int(x-img.get_width()*spec.anchor[0]),
                                  int(y-img.get_height()*spec.anchor[1])))

        out = Path("artifacts/CHM09")
        out.mkdir(parents=True, exist_ok=True)
        for key, spec in TEST_ONLY.items():
            images = []
            for n in range(round(spec.duration*8)):
                t = n/8
                app.SCREEN.blit(background, (0, 0))
                x, y = 145., 245.
                clip, local = spec.clip, t
                if key == "kuroi":
                    if t < 1.5:
                        clip, local = "ascend", t
                    elif t < 2.5:
                        clip, local = "dash_forward", t-1.5
                        x += (332-x)*(t-1.5)
                        y += 25*(t-1.5)
                    elif t < 4.5:
                        clip, local, x, y = "attack_combo", t-2.5, 332., 270.
                    elif t < 5.84:
                        clip, local, x, y = "finishing_strike", t-4.5, 332., 270.
                    elif t < 6.84:
                        clip, local = "dash_return", t-5.84
                        p = min(1., t-5.84)
                        x, y = 332+(145-332)*p, 270+(245-270)*p
                    else:
                        clip, local = "descend", t-6.84
                    if 1.5 <= t < 6.84:
                        blit(spec.champion, "aura_effect", t, (x, y), 105, True)
                elif t >= 2.:
                    clip, local = "idle", t-2.
                blit(spec.champion, clip, local, (x, y), 85, clip in ("idle",))
                if key == "kuroi":
                    for event in spec.events:
                        age = t-event.time
                        if 0 <= age < .5:
                            blit(spec.champion, "execution_effect" if event.factor > 1 else "slash_effect",
                                 age, (350, 270), 90)
                else:
                    fx = {
                        "lunar_crescent": ("lunar_crescent_projectile", "lunar_crescent_impact"),
                        "eclipse": ("eclipse_sphere", "eclipse_implosion"),
                        "moonfall": ("moonfall_projectile", "moonfall_impact"),
                        "solar_judgment": ("solar_sphere_projectile", "solar_explosion"),
                        "divine_radiance": ("divine_radiance_beam", "divine_radiance_impact"),
                        "heavens_arsenal": ("celestial_spear_projectile", "celestial_spear_impact"),
                    }[key]
                    if t < 2. and key in ("eclipse", "solar_judgment", "heavens_arsenal"):
                        prep = {"eclipse": "eclipse_sphere", "solar_judgment": "solar_sphere_charge",
                                "heavens_arsenal": "heavens_arsenal_formation"}[key]
                        blit(spec.champion, prep, t, (x+24, y-18), 60)
                    for event in spec.events:
                        age = t-event.time
                        if -.4 <= age < 0:
                            p = (age+.4)/.4
                            blit(spec.champion, fx[0], t, (x+(350-x)*p, y+(270-y)*p),
                                 85 if key == "divine_radiance" else 45, True)
                        if 0 <= age < .65:
                            blit(spec.champion, fx[1], age, (350, 270), 100)
                font = pygame.font.Font(None, 18)
                label = font.render("TEST · " + key.upper() + "  %.2f s" % t, True, (255, 224, 160))
                app.SCREEN.blit(label, (12, 35))
                small = pygame.transform.smoothscale(app.SCREEN, (640, 360))
                images.append(Image.frombytes("RGB", small.get_size(),
                                              pygame.image.tobytes(small, "RGB")))
            images[0].save(out / (key + ".gif"), save_all=True, append_images=images[1:],
                           duration=125, loop=0, disposal=2, optimize=True)
        pygame.quit()
        import logging
        logging.shutdown()


if __name__ == "__main__":
    main()
