"""Render Champion V2 screens with an isolated, disposable profile."""
import os
import tempfile
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

def main():
    with tempfile.TemporaryDirectory(prefix="cs_champion_v2_render_", ignore_cleanup_errors=True) as tmp:
        os.environ["CS_DATA_DIR"] = tmp
        os.environ["SDL_VIDEODRIVER"] = "dummy"
        os.environ["SDL_AUDIODRIVER"] = "dummy"
        import pygame
        import main as app
        from champion_v2 import RARITY, XP
        from tests.test_arsenal_v2 import enemy
        g=app.Game()
        if g.state==g.INTRO: g._fire("skip")
        g._fire("slot_new"); g._fire("slot_choose_1")
        assert g.active_slot==1, g._slot_error
        v=g.summon.v2
        for key in RARITY:
            v.stars[key]=5; v.xp[key]=XP[80]; v.shards[key]=45
        for i,key in enumerate(("lunara","ingenieur","lyra","nova","kuroi")):
            v.equip(i,key)
        g.summon._sync_champions()
        g._sync_modules_to_combat(new_round=True,prepare_visuals=False)
        out=Path("artifacts/CHM_V2"); out.mkdir(parents=True,exist_ok=True)
        g.state=g.SUMMON; g._summon_tab="collection"; g._summon_from_interior=False
        g._prev_state=g.SUMMON; g._fade=0.; g._champion_selected="lunara"
        g.draw(); pygame.image.save(app.SCREEN,str(out/"collection.png"))
        g._champion_detail_open=True
        g.draw(); pygame.image.save(app.SCREEN,str(out/"detail.png"))
        g._champion_detail_open=False; g._summon_tab="summon"
        g.draw(); pygame.image.save(app.SCREEN,str(out/"summon.png"))
        g.idle_mode=False; g.state=g.PLAYING
        g._prev_state=g.PLAYING; g._fade=0.
        g.pve.spawn_queue=0
        g.pve.enemies=[enemy(x=360,y=270,boss=True,kind="astral_centaur")]
        g.pve._last_combat_center=(100.,270.)
        for i in range(len(g.pve.champ_skills)):
            g.pve.activate_champ_skill(i)
        g.pve.advance_champion_actions(1.7)
        g.draw(); pygame.image.save(app.SCREEN,str(out/"combat.png"))
        # Capture each active variant separately from the live Pygame renderer.
        from champion_v2 import SKILLS
        font=pygame.font.Font(None, 20)
        for key in RARITY:
            variants=SKILLS[key]
            sheet=pygame.Surface((3*400, len(variants)*250))
            sheet.fill((8, 10, 22))
            for variant, spec in enumerate(variants):
                v.selected[key]=variant
                g.pve.champ_skills=[g.summon.skill(key)]
                g.pve.champ_cd=[0.]
                g.pve.champion_actions.clear()
                g.pve.champion_v2_runtime=None
                g.pve.player_hp=g.pve.max_player_hp*.55
                g.pve.enemies=[enemy(x=360,y=270,boss=True,kind="astral_centaur")]
                assert g.pve.activate_champ_skill(0)
                times=(.35, spec["events"][0][0]+.10,
                       max(spec["duration"]-.05, spec["events"][0][0]+.20))
                previous=0.
                for col,t in enumerate(times):
                    g.pve.advance_champion_actions(t-previous)
                    previous=t
                    g.draw()
                    image=pygame.transform.smoothscale(app.SCREEN,(400,225))
                    x,y=col*400,variant*250
                    sheet.blit(image,(x,y+25))
                    label=f"{key} | {spec['name']} | {t:.2f} s"
                    sheet.blit(font.render(label,True,(225,235,255)),(x+6,y+4))
            pygame.image.save(sheet,str(out/(key+"_sequenz.png")))
        pygame.quit()
        import logging
        logging.shutdown()

if __name__=="__main__": main()
