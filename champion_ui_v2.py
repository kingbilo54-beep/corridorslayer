"""Champion V2 collection, loadout and claim interface."""
import pygame
from champion_v2 import RARITY, CAPTAINS, MARKS, MILESTONE, SKILLS, available, CAPS
from champion_presentation import frame

DESCRIPTIONS = {
    "heal": "8 % Hülle, skaliert mit Level und Sternen",
    "crit": "6 s mehr Hauptwaffen-Krit nach dem Cast",
    "plasma": "3 B Einzelziel · Modulbonus ab Stern 1",
    "blade": "3 × 0,55 B und 1,35 B Abschluss · isoliert ×1,65",
    "crescent": "3 Projektile à 0,6 B",
    "eclipse": "1,4 B auf bis zu 3 Ziele · normale Gegner verlangsamt",
    "moonfall": "4 Einschläge à 1,15 B · höchstens 2 je Ziel",
    "solar": "2,8 B auf bis zu 3 Ziele · Mehrzielbonus ab Stern 1",
    "radiance": "3 Strahlkontakte à 1 B",
    "arsenal": "6 Speere à 1 B · Module ×1,6",
}
PASSIVES = {
    "ingenieur": "Stern 1: 2 % Nachreparatur über 2 s",
    "lyra": "Stern 1: +5 Krit-Prozentpunkte auf fokussierte Ziele",
    "nova": "Stern 1: ×1,10 eigener Modulschaden",
    "kuroi": "Stern 1: 4 Kontakte laden +15 % für die nächste Salve",
    "lunara": "Stern 1: Treffer verlangsamen normale Gegner",
    "solaris": "Stern 1: Flächenbonus bei mehreren Zielen",
}


def layout(game, env):
    u, margin, Btn = (env[k] for k in ("u", "margin", "Btn"))
    w, h = env["ui_kit"].W, env["ui_kit"].H
    m, gap = margin(), u(7)
    ui = {"sm_detail_back": Btn("sm_detail_back", pygame.Rect(m,m,u(54),u(38)),
                                 "ZURÜCK", "", env["CYAN"])}
    cols = 3 if w >= h else 2
    bw = (w-2*m-(cols-1)*gap)//cols
    top = int(h*.46)
    bh = max(u(30), min(u(44), (h-top-m-5*gap)//6))
    actions = [("sm_fuse","FUSION"), ("sm_star","STERN +1"), ("sm_item","EXP-ITEM"),
               ("sm_skill","FÄHIGKEIT"), ("sm_claim","MEILENSTEIN")]
    for n, (bid, label) in enumerate(actions):
        x, y = m+(n%cols)*(bw+gap), top+(n//cols)*(bh+gap)
        ui[bid] = Btn(bid, pygame.Rect(x,y,bw,bh), label, "", env["AMBER"])
    rows = (len(actions)+cols-1)//cols
    y0 = top+rows*(bh+gap)
    for n in range(5):
        row, col = divmod(n, cols)
        bid = "sm_slot"+str(n)
        ui[bid] = Btn(bid, pygame.Rect(m+col*(bw+gap),y0+row*(bh+gap),bw,bh),
                      "KAPITÄN" if n==0 else f"KAMPFPLATZ {n}", "", env["CYAN"])
    return ui


def selected(game):
    k = getattr(game, "_champion_selected", None)
    return k if k in RARITY else next(iter(RARITY))


def transaction(game, action):
    snapshot = game.summon.serialize()
    try:
        action()
        if not game._save_modules():
            raise OSError("Speichern fehlgeschlagen.")
    except (ValueError, KeyError, OSError) as exc:
        game.summon.restore(snapshot)
        game.show_message(str(exc))
        return False
    game._sync_modules_to_combat()
    return True


def handle(game, bid):
    if bid == "sm_detail":
        game._champion_detail_open = True
        return True
    if not getattr(game, "_champion_detail_open", False):
        return False
    if bid == "sm_detail_back":
        game._champion_detail_open = False
        return True
    key = selected(game)
    state = game.summon.v2
    actions = {"sm_fuse":"fuse", "sm_star":"star", "sm_item":"item", "sm_skill":"skill"}
    if bid in actions:
        transaction(game, lambda: game.summon.progress_action(actions[bid], key))
    elif bid.startswith("sm_slot"):
        slot = int(bid[7:])
        transaction(game, lambda: game.summon.equip(slot, None if state.equipped[slot]==key else key))
    elif bid == "sm_claim":
        unique = len(set(map(tuple, game.modules.completed_stages)))
        mark = next((m for m in MARKS if m<=unique and m not in state.claimed), None)
        if mark is not None:
            transaction(game, lambda: state.claim(mark, key, unique))
    return True


def draw_detail(game, env):
    u, margin, text, fit_font = (env[k] for k in ("u","margin","text","fit_font"))
    screen, kit = env["SCREEN"], env["ui_kit"]
    w,h,m = kit.W,kit.H,margin()
    key, state = selected(game), game.summon.v2
    unit = env["rpg_config"].UNITS_BY_KEY[key]
    stars = state.stars.get(key)
    level = state.level(key)
    name = unit["name"].upper()
    art = frame(key, "portrait", 0, min(int(h*.24), u(100)))
    if art:
        screen.blit(art, art.get_rect(center=(w//2, int(h*.115))))
    def label(t, y, color, size=10):
        text(screen,t,fit_font(t,size,w-2*m),env[color],(w//2,int(h*y)),"center")
    label(name,.235,"WHITE",13)
    label(f"Sterne {stars if stars is not None else '–'}/5  ·  Level {level}/{CAPS[stars or 0]}  ·  Shards {state.shards[key]}",.275,"CYAN")
    label(f"EXP {state.xp[key]}  ·  Items {state.items}  ·  Fusion/Stern je 30 Shards",.31,"WHITE",9)
    choices = available(key, stars or 0)
    skill = SKILLS[key][state.selected[key]]
    label(f"{skill['name']}  ·  {skill['cd']} s Abklingzeit  ·  {len(choices)} Auswahl",.35,"AMBER",11)
    label(DESCRIPTIONS[skill["kind"]],.375,"WHITE",10)
    label(PASSIVES[key],.40,"CYAN",10)
    unique = len(set(map(tuple, game.modules.completed_stages)))
    mark = next((m for m in MARKS if m<=unique and m not in state.claimed), None)
    label(f"Missionen {unique}/180  ·  Anspruch: {mark if mark else 'keiner'}  ·  Wahl: {name}",.425,"WHITE",10)
    label("Platz wählen zum Ausrüsten oder Ablegen · 30 Shards je Fusion und Stern",.445,"MUTED",9)
    for bid, button in game._ui.items():
        if bid == "sm_fuse": button.enabled = stars is None and state.shards[key]>=30
        elif bid == "sm_star": button.enabled = stars is not None and stars<5 and state.shards[key]>=30
        elif bid == "sm_item": button.enabled = stars is not None and state.items>0
        elif bid == "sm_skill":
            button.enabled = stars is not None and len(choices)>1
            button.sub = skill["name"]
        elif bid == "sm_claim":
            button.enabled = mark is not None
            button.sub = f"{MILESTONE[RARITY[key]][MARKS.index(mark)]} Shards · {mark}" if mark else "Gesperrt"
        elif bid.startswith("sm_slot"):
            n = int(bid[7:])
            occupant = state.equipped[n]
            button.enabled = stars is not None and (n!=0 or key in CAPTAINS) and key not in game.summon.service_officers
            button.sub = ("ABLEGEN" if occupant==key else env["rpg_config"].UNITS_BY_KEY[occupant]["name"] if occupant else "FREI")
        kit.draw_compact_btn(screen,button,pressed=game._pressed(bid))


def draw(game, env):
    u, margin, text, fit_font = (env[k] for k in ("u","margin","text","fit_font"))
    screen, kit = env["SCREEN"], env["ui_kit"]
    w,h,m = kit.W,kit.H,margin()
    game._ui = game._layout_summon()
    if getattr(game, "_champion_detail_open", False):
        draw_detail(game, env)
        return
    band = pygame.Surface((w,u(100)),pygame.SRCALPHA)
    band.fill((4,9,18,205)); screen.blit(band,(0,0))
    game._draw_rpg_chips(u(64))
    for bid in ("sm_tab_sum","sm_tab_col"):
        b=game._ui[bid]; b.active = bid==("sm_tab_sum" if game._summon_tab=="summon" else "sm_tab_col")
        kit.draw_mini_btn(screen,b,pressed=game._pressed(bid))
    for bid in ("sm_back","snd_s"):
        env["draw_compact_icon_btn"](screen,game._ui[bid],pressed=game._pressed(bid))
    if game._summon_tab=="summon":
        lines = ["4 CORES / ZUG  ·  36 CORES / 10 ZÜGE",
                 "Volltreffer: R 1 % · E 5 % · L 1 %",
                 "Shards: R 28 % ×2 · E 13 % ×2 · L 17,5 % ×4",
                 "EXP-Item: 34,5 % ×240 EXP",
                 f"Legendäre Garantie: {game.summon.v2.draws%70}/70"]
        for i,line in enumerate(lines):
            text(screen,line,fit_font(line,10,w-2*m),env["WHITE" if i<4 else "AMBER"],
                 (w//2,u(103+i*17)),"center")
        results = (game._summon_result or {}).get("results", [])
        if not results:
            keys=list(RARITY)
            cw=(w-2*m)//len(keys)
            for i,key in enumerate(keys):
                x=m+i*cw
                rect=pygame.Rect(x+u(3),u(205),cw-u(6),min(u(145),h-u(290)))
                if rect.h < u(50): continue
                env["glass_panel"](screen,rect,accent=env["CYAN"],radius=u(8),alpha=150,width=1)
                art=frame(key,"portrait",0,min(u(65),rect.h//2,cw-u(10)))
                if art: screen.blit(art,art.get_rect(center=(rect.centerx,rect.y+rect.h//3)))
                name=env["rpg_config"].UNITS_BY_KEY[key]["name"]
                chance={"R":"29 %","E":"9 %","L":"6,17 %"}[RARITY[key]]
                text(screen,name,fit_font(name,11,rect.w-u(6)),env["WHITE"],(rect.centerx,rect.bottom-u(30)),"center")
                text(screen,chance,fit_font(chance,10,rect.w-u(6)),env["CYAN"],(rect.centerx,rect.bottom-u(13)),"center")
        if results:
            top, bottom = u(200), h-u(76)
            cols = max(1,min(5,(w-2*m)//u(125)))
            rows = (len(results)+cols-1)//cols
            cw, ch = (w-2*m)//cols, max(u(22),(bottom-top)//max(1,rows))
            for i,r in enumerate(results):
                key=r["key"]; unit=env["rpg_config"].UNITS_BY_KEY.get(key)
                name=unit["name"] if unit else "EXP-ITEM"
                label=f"{name} · {r['amount']}"
                x,y=m+(i%cols)*cw,top+(i//cols)*ch
                if unit and ch>=u(46):
                    art=frame(key,"portrait",0,u(32))
                    if art: screen.blit(art,art.get_rect(center=(x+cw//2,y+u(16))))
                text(screen,label,fit_font(label,9,cw-u(6)),env["CYAN"],(x+cw//2,y+ch-u(10)),"center")
        for bid in ("sm_pull1","sm_pull10"):
            b=game._ui[bid]; b.enabled=game.modules.data_cores >= game.summon.cost("single" if bid=="sm_pull1" else "multi")
            kit.draw_compact_btn(screen,b,pressed=game._pressed(bid))
    else:
        game._draw_champion_team_strip()
        clip=screen.get_clip(); screen.set_clip(game._collection_viewport())
        for row,rect in game._collection_card_rects():
            key=row["key"]; color=env["AMBER"] if key==selected(game) else env["CYAN"]
            env["glass_panel"](screen,rect,accent=color,radius=u(8),alpha=120,width=1)
            art=frame(key,"portrait",0,u(45))
            if art: screen.blit(art,art.get_rect(center=(rect.centerx,rect.y+u(26))))
            s=game.summon.v2
            label=f"{row['name']}  ·  {s.shards[key]} Shards"
            text(screen,label,fit_font(label,9,rect.w-u(8)),env["WHITE"],(rect.centerx,rect.y+u(60)),"center")
            label=(f"Sterne {s.stars[key]} · L{s.level(key)}" if key in s.stars else "Fusion möglich" if s.shards[key]>=30 else "Nicht fusioniert")
            text(screen,label,fit_font(label,9,rect.w-u(8)),color,(rect.centerx,rect.y+u(82)),"center")
        screen.set_clip(clip)
        b=game._ui["sm_equip"]; b.enabled=True; b.label="DETAILS"; b.sub="Öffnen"
        kit.draw_compact_btn(screen,b,pressed=game._pressed("sm_equip"))
