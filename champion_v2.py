"""Champion V2 rules and per-profile progression. No disk I/O."""
from bisect import bisect_right
from copy import deepcopy
from random import random, choice

SCHEMA = 3
RARITY = {"ingenieur": "R", "lyra": "E", "nova": "E",
          "kuroi": "L", "lunara": "L", "solaris": "L"}
CAPTAINS = ("lunara", "solaris")
MARKS = (15, 45, 75, 120, 180)
MILESTONE = {"R": (10, 10, 10, 10, 10), "E": (2, 2, 2, 2, 2),
             "L": (1, 1, 1, 11, 11)}
PACKS = (("R", .28, 2), ("E", .13, 2), ("L", .175, 4))
FULL = {"R": .01, "E": .05, "L": .01}
ITEM_CHANCE, ITEM_XP = .345, 240
CAPS = (40, 50, 60, 70, 75, 80)
ANCHORS = ((1, 0), (10, 1955), (20, 6015), (30, 14219), (40, 19729),
           (50, 27062), (60, 33885), (70, 42655), (75, 47854), (80, 54868))


def thresholds():
    xp = [0]*81
    for (a, x), (b, y) in zip(ANCHORS, ANCHORS[1:]):
        for level in range(a, b+1):
            xp[level] = round(x+(y-x)*(level-a)/(b-a))
    return tuple(xp)


XP = thresholds()


def level_for(xp, stars):
    return min(CAPS[stars], max(1, bisect_right(XP[1:], max(0, xp))))


def skill(name, cd, duration, kind, events=()):
    return dict(name=name, cd=cd, duration=duration, kind=kind, events=events)


SKILLS = {
    "ingenieur": (skill("Feldreparatur", 28, 2, "heal", ((2, "heal"),)),),
    "lyra": (skill("Ziel-Overlay", 24, 2, "crit", ((2, "crit"),)),),
    "nova": (skill("Plasmastoß", 18, 5, "plasma", ((2.5625, "projectile"),)),),
    "kuroi": (skill("Klingenfolge", 18, 25/3, "blade",
                    ((2.875, "contact"), (3.5, "contact"), (4.25, "contact"), (5.5, "finish"))),),
    "lunara": (
        skill("Mondsichel", 16, 2, "crescent", ((.75, "projectile"), (1.125, "projectile"), (1.5625, "projectile"))),
        skill("Eklipse", 22, 2, "eclipse", ((1.5, "projectile"),)),
        skill("Mondfall", 20, 2, "moonfall", ((2, "impact"), (2.25, "impact"), (2.5, "impact"), (2.75, "impact"))),
    ),
    "solaris": (
        skill("Sonnenurteil", 24, 2, "solar", ((1.5, "projectile"),)),
        skill("Göttliche Strahlung", 20, 2, "radiance", ((1.25, "beam"), (1.5, "beam"), (1.75, "beam"))),
        skill("Himmelsarsenal", 24, 2, "arsenal",
              tuple((f/16, "projectile") for f in (16, 18, 21, 23, 26, 28))),
    ),
}


def available(key, stars):
    return tuple(range(1 + (int(stars >= 2) + int(stars >= 4) if key in CAPTAINS else 0)))


def damage_factor(level, stars):
    return (1+.006*(level-1))*(1+.08*stars)


class ChampionState:
    def __init__(self):
        self.shards = dict.fromkeys(RARITY, 0)
        self.stars = {}  # Presence means fused; 0 through 5.
        self.xp = dict.fromkeys(RARITY, 0)
        self.selected = dict.fromkeys(RARITY, 0)
        self.equipped = [None]*5  # captain, then four combat seats
        self.items = 0
        self.draws = 0
        self.claimed = set()
        self.legacy = None

    def level(self, key):
        return level_for(self.xp[key], self.stars.get(key, 0))

    def fuse(self, key):
        if key not in RARITY or key in self.stars or self.shards[key] < 30:
            raise ValueError("Fusion nicht möglich.")
        self.shards[key] -= 30
        self.stars[key] = 0

    def upgrade(self, key):
        if key not in self.stars or self.stars[key] >= 5 or self.shards[key] < 30:
            raise ValueError("Sternaufstieg nicht möglich.")
        self.shards[key] -= 30
        self.stars[key] += 1

    def use_item(self, key):
        if key not in self.stars or self.items <= 0:
            raise ValueError("EXP-Item nicht verfügbar.")
        self.items -= 1
        self.xp[key] += ITEM_XP

    def add_mission_xp(self, amount):
        # Preserve fifths exactly across mission boundaries.
        n = max(0, int(amount)) + getattr(self, "xp_remainder", 0)
        each, self.xp_remainder = divmod(n, 5)
        for key in RARITY:
            self.xp[key] += each

    def equip(self, slot, key):
        if not 0 <= slot < 5 or key is not None and (key not in self.stars or
                slot == 0 and key not in CAPTAINS):
            raise ValueError("Ungültiger Champion-Platz.")
        if key in self.equipped:
            self.equipped[self.equipped.index(key)] = None
        self.equipped[slot] = key

    def select(self, key, index):
        if key not in self.stars or index not in available(key, self.stars[key]):
            raise ValueError("Fähigkeit gesperrt.")
        self.selected[key] = index

    def claim(self, mark, key, unique):
        if mark not in MARKS or key not in RARITY or unique < mark or mark in self.claimed:
            raise ValueError("Meilenstein nicht verfügbar.")
        self.shards[key] += MILESTONE[RARITY[key]][MARKS.index(mark)]
        self.claimed.add(mark)

    def roll(self, rng):
        self.draws += 1
        if self.draws % 70 == 0:
            key = rng.choice(tuple(k for k, r in RARITY.items() if r == "L"))
            return self._reward(key, 30, "guarantee_full" if rng.random() < .5 else "guarantee_shards")
        n = rng.random()
        for rarity in ("R", "E", "L"):
            n -= FULL[rarity]
            if n < 0:
                key = rng.choice(tuple(k for k, r in RARITY.items() if r == rarity))
                return self._reward(key, 30, "full")
        for rarity, chance, size in PACKS:
            n -= chance
            if n < 0:
                key = rng.choice(tuple(k for k, r in RARITY.items() if r == rarity))
                return self._reward(key, size, "shards")
        self.items += 1
        return dict(key="exp_item", kind="experience", amount=ITEM_XP, rarity="R", new=False,
                    dup_credits=0, champion_levelups=0)

    def _reward(self, key, amount, kind):
        self.shards[key] += amount
        return dict(key=key, kind=kind, amount=amount, rarity=RARITY[key],
                    new=key not in self.stars, dup_credits=0, champion_levelups=0)

    def serialize(self):
        return dict(schema=SCHEMA, shards=dict(self.shards), stars=dict(self.stars),
                    xp=dict(self.xp), selected=dict(self.selected), equipped=list(self.equipped),
                    items=self.items, draws=self.draws, claimed=sorted(self.claimed),
                    xp_remainder=getattr(self, "xp_remainder", 0), legacy=deepcopy(self.legacy))

    @classmethod
    def restore(cls, data):
        if not isinstance(data, dict) or data.get("schema") != SCHEMA:
            raise ValueError("Unbekanntes Champion-V2-Format.")
        if set(data)-{"schema", "shards", "stars", "xp", "selected", "equipped",
                      "items", "draws", "claimed", "xp_remainder", "legacy"}:
            raise ValueError("Unbekannte Champion-V2-Felder; Spielstand bleibt unverändert.")
        s = cls()
        def number(n, upper=10**12):
            if type(n) is not int or not 0 <= n <= upper:
                raise ValueError("Ungültiger Champion-Fortschritt.")
            return n
        for field in ("shards", "xp", "selected"):
            values = data.get(field, {})
            if not isinstance(values, dict) or set(values)-set(RARITY):
                raise ValueError("Unbekannte Champion-ID.")
            setattr(s, field, {k: number(values.get(k, 0)) for k in RARITY})
        stars = data.get("stars", {})
        if not isinstance(stars, dict) or set(stars)-set(RARITY):
            raise ValueError("Unbekannte Champion-ID.")
        s.stars = {k: number(v, 5) for k, v in stars.items()}
        for k, v in s.selected.items():
            if v not in available(k, s.stars.get(k, 0)):
                raise ValueError("Ungültige Fähigkeitsauswahl.")
        eq = data.get("equipped", [None]*5)
        if not isinstance(eq, list) or len(eq) != 5:
            raise ValueError("Ungültige Mannschaft.")
        for i, key in enumerate(eq):
            if key is not None:
                if not isinstance(key, str):
                    raise ValueError("Ungültige Champion-ID.")
                if key in s.equipped:
                    raise ValueError("Doppelter Champion.")
                s.equip(i, key)
        s.items, s.draws = number(data.get("items", 0)), number(data.get("draws", 0))
        s.xp_remainder = number(data.get("xp_remainder", 0), 4)
        claimed = data.get("claimed", [])
        if not isinstance(claimed, list) or any(type(n) is not int for n in claimed):
            raise ValueError("Ungültige Meilensteinquittung.")
        s.claimed = set(claimed)
        if s.claimed-set(MARKS):
            raise ValueError("Ungültige Meilensteinquittung.")
        s.legacy = deepcopy(data.get("legacy"))
        return s

    @classmethod
    def migrate(cls, old, old_xp_for_level):
        """Preserve the complete old block and convert known owned heroes once."""
        if not isinstance(old, dict):
            raise ValueError("Ungültiger Champion-Altbestand.")
        s = cls()
        s.legacy = deepcopy(old)
        owned = old.get("owned", {})
        if not isinstance(owned, dict):
            raise ValueError("Ungültiger Champion-Besitz.")
        import rpg_config as cfg
        if set(owned)-set(cfg.UNITS_BY_KEY):
            raise ValueError("Unbekannte alte Champion- oder Einheiten-ID.")
        prior = old.get("legacy_snapshot")
        if prior is not None:
            if not isinstance(prior, dict):
                raise ValueError("Unklarer alter Champion-Snapshot.")
            for field in ("owned", "champion_levels", "champion_xp"):
                values = prior.get(field, {})
                if not isinstance(values, dict) or set(values)-set(cfg.UNITS_BY_KEY):
                    raise ValueError("Unbekannte ID im alten Champion-Snapshot.")
        for field in ("champion_levels", "champion_xp"):
            values = old.get(field, {})
            if not isinstance(values, dict) or set(values)-set(owned):
                raise ValueError("Unbekannter alter Champion-Fortschritt.")
        for key, count in owned.items():
            if type(count) is not int or count < 0:
                raise ValueError("Ungültige alte Besitzanzahl.")
            if key in RARITY and count:
                # Old duplicate summons already paid credits; retain their history in legacy.
                level = old.get("champion_levels", {}).get(key, 1)
                partial = old.get("champion_xp", {}).get(key, 0)
                if type(level) is not int or not 1 <= level <= 80 or type(partial) is not int or partial < 0:
                    raise ValueError("Unklarer alter Champion-Level.")
                # Grant only the minimum star caps needed to preserve an earned level.
                s.stars[key] = next(i for i, cap in enumerate(CAPS) if cap >= level)
                old_need = old_xp_for_level(level)
                if (old_need is None and partial) or (old_need is not None and partial >= old_need):
                    raise ValueError("Unklarer alter Champion-EXP-Fortschritt.")
                span = XP[level+1]-XP[level] if level < 80 else 0
                s.xp[key] = XP[level] + (min(span-1, partial*span//old_need)
                                        if old_need and span else 0)
        eq = old.get("equipped", [])
        if not isinstance(eq, list) or any(k is not None and k not in owned for k in eq):
            raise ValueError("Unklare alte Champion-Ausrüstung.")
        for key in eq:
            if key in s.stars and key not in s.equipped:
                slot = 0 if key in CAPTAINS and s.equipped[0] is None else next(
                    (i for i in range(1,5) if s.equipped[i] is None), None)
                if slot is None:
                    raise ValueError("Zu viele alte Kampf-Champions.")
                s.equipped[slot] = key
        pity = old.get("pity_legendary", 0)
        if type(pity) is not int or not 0 <= pity < 60 or (pity and not owned):
            raise ValueError("Unklarer Garantiezähler.")
        # Each historical summon increments exactly one owned counter.
        s.draws = sum(owned.values())
        return s
