"""Per-champion visual timelines, driven by combat simulation time."""
from dataclasses import dataclass

# Nova's release and contact are specified by her source synchronization metadata.
NOVA_RELEASE = 1.5 + 17 / 16
NOVA_CONTACT = 4.0625


@dataclass
class ChampionAction:
    key: str
    target: object = None
    module: object = None
    age: float = 0.0
    resolved: bool = False

    @property
    def duration(self):
        return {"ingenieur": 2.0, "lyra": 6.0, "nova": 5.0}.get(self.key, 2.0)


def body_clip(action):
    t = action.age
    if action.key == "nova":
        if t < 1.5:
            return "ascend", t
        if t < 3.5:
            return "airborne_attack", t - 1.5
        return "descend", t - 3.5
    return ("ability", t) if t < 2 else ("idle", t-2)


def draw_actions(screen, actions, ship, transform, scale):
    """Draw independent, anchored effects over the live world. No damage here."""
    from champion_presentation import frame
    from champion_assets import load_sheets
    def draw(key, clip, t, pos, size, loop=False):
        spec = load_sheets(key).get(clip)
        if not spec:
            return
        image = frame(key, clip, t, max(8, int(size * scale)), loop=loop)
        if image is None:
            return
        x, y = transform(*pos)
        screen.blit(image, (int(x - image.get_width() * spec.anchor[0]),
                            int(y - image.get_height() * spec.anchor[1])))
    sx, sy = ship
    for action in actions:
        if not isinstance(action, ChampionAction):
            continue
        key, t = action.key, action.age
        if key not in ("ingenieur", "lyra", "nova"):
            continue
        target = action.target
        tx, ty = (getattr(target, "x", sx), getattr(target, "y", sy))
        clip, local = body_clip(action)
        draw(key, clip, local, (sx-28, sy-30), 90, loop=(clip == "idle"))
        if key == "ingenieur":
            draw(key, "repair_drone", t, (sx+26, sy-28), 35, True)
            draw(key, "repair_beam", t, (sx+12, sy-12), 42, True)
            draw(key, "repair_impact", t, (sx, sy), 65)
        elif key == "lyra":
            draw(key, "critical_buff", t, (sx, sy), 64, True)
            if target is not None:
                draw(key, "targeting_overlay", t, (tx, ty), 72, True)
                draw(key, "targeting_pulse", t, (tx, ty), 66, True)
        elif key == "nova":
            if NOVA_RELEASE <= t < NOVA_CONTACT:
                p = (t - NOVA_RELEASE) / (NOVA_CONTACT - NOVA_RELEASE)
                draw(key, "attack_projectile", t-NOVA_RELEASE,
                     (sx + (tx-sx)*p, sy + (ty-sy)*p), 38, True)
            elif t >= NOVA_CONTACT:
                draw(key, "attack_impact", t-NOVA_CONTACT, (tx, ty), 70)
