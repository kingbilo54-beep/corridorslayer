"""In-memory v2 build editor for the developer arena. No save or wallet access."""
from dataclasses import replace
from functools import lru_cache

from . import Profile, ProgressEvidence, RuleViolation, SkillService, load_catalog
from . import arsenal


class ArenaBuildEditor:
    BUDGETS = (0, 6, 12, 24, 30, 36, 60, 72, 90)

    def __init__(self, ranks=None):
        self.catalog = load_catalog()
        self.service = SkillService(self.catalog)
        evidence = ProgressEvidence(60, frozenset((c, s) for c in range(3)
                                    for s in range(1, 16)), self.catalog.awards.bosses)
        self.empty = Profile("developer-arena", evidence)
        self.profile = self.service.commit_draft(self.empty, ranks or {})
        self.draft = dict(self.profile.ranks)
        self.budget = 90
        self.sandbox_cores = 1000
        self.reset_sequence = 0
        self.tree = self.catalog.trees[0]
        self.selected = self.catalog.tree_skills(self.tree)[0].id
        self.scroll = 0
        self.confirm_reset = False
        self.message = ""

    def spent(self, ranks=None, tree=None):
        ranks = self.draft if ranks is None else ranks
        return sum(sum(self.catalog.skills[k].costs[:v]) for k, v in ranks.items()
                   if tree is None or self.catalog.skills[k].tree == tree)

    @property
    def free(self):
        return self.budget - self.spent()

    @property
    def dirty(self):
        return self.draft != dict(self.profile.ranks)

    def select_tree(self, tree):
        if tree not in self.catalog.trees:
            return
        self.tree = tree
        self.selected = self.catalog.tree_skills(tree)[0].id
        self.scroll = 0
        self.message = ""

    def select(self, sid):
        if sid in self.catalog.skills and self.catalog.skills[sid].tree == self.tree:
            self.selected = sid
            self.scroll = 0
            self.message = ""

    def quote(self, sid):
        return self._quote(tuple(sorted(self.draft.items())), self.budget, sid)

    @lru_cache(maxsize=256)
    def _quote(self, ranks, budget, sid):
        profile = replace(self.empty, ranks=ranks)
        quote = self.service.quote(profile, sid)
        free = budget - self.spent(dict(ranks))
        if quote.allowed and quote.cost > free:
            return replace(quote, allowed=False, reason="insufficient_sp",
                           free_after=free)
        return quote

    def requirements(self, sid):
        skill = self.catalog.skills[sid]
        rows = []
        if skill.min_tree_sp:
            rows.append(("SP im Baum", self.spent(tree=skill.tree), skill.min_tree_sp))
        for req in skill.requires_all:
            rows.append((self.catalog.skills[req.skill].name, self.draft.get(req.skill, 0), req.rank))
        if skill.requires_any:
            rows.append(("Eine Alternative: " + " / ".join(
                f"{self.catalog.skills[r.skill].name} R{r.rank} ({self.draft.get(r.skill, 0)})"
                for r in skill.requires_any),
                int(any(self.draft.get(r.skill, 0) >= r.rank for r in skill.requires_any)), 1))
        quote = self.quote(sid)
        if quote.cost:
            rows.append(("Freie SP", self.free, quote.cost))
        return rows

    def status(self, sid):
        skill = self.catalog.skills[sid]
        rank = self.draft.get(sid, 0)
        if rank == skill.max_rank:
            return "MAXIMAL"
        if self.quote(sid).allowed:
            return "GELERNT +" if rank else "KAUFBAR"
        return "GELERNT" if rank else "GESPERRT"

    def candidate(self, sid):
        quote = self.quote(sid)
        if not quote.allowed:
            return None
        candidate = dict(self.draft)
        candidate[sid] = quote.rank
        return candidate

    def edit(self, sid, delta):
        if sid not in self.catalog.skills or delta not in (-1, 1):
            return False
        if delta > 0:
            candidate = self.candidate(sid)
            if candidate is None:
                self.message = "Voraussetzungen oder freie SP fehlen."
                return False
        else:
            candidate = dict(self.draft)
            if candidate.get(sid, 0) <= dict(self.profile.ranks).get(sid, 0):
                self.message = "Bestätigte Ränge benötigen einen Reset."
                return False
            candidate[sid] -= 1
            if not candidate[sid]:
                del candidate[sid]
            try:
                self.service.commit_draft(self.profile, candidate)
            except RuleViolation:
                self.message = "Ein anderer Rang benötigt diese Voraussetzung."
                return False
        self.draft = candidate
        self.message = ""
        return True

    def discard(self):
        self.draft = dict(self.profile.ranks)
        self.message = "Entwurf verworfen."
        self.scroll = 0

    def apply(self):
        if not self.dirty:
            return False
        if self.spent() > self.budget:
            raise RuleViolation("SP-Budget überschritten")
        self.profile = self.service.commit_draft(self.profile, self.draft)
        self.message = "Ausbau übernommen."
        return True

    def set_budget(self, budget):
        if budget not in self.BUDGETS or budget < self.spent():
            self.message = "Budget liegt unter dem investierten Ausbau."
            return False
        self.budget = budget
        self.message = ""
        return True

    def reset(self):
        self.reset_sequence += 1
        result = self.service.reset(self.profile, self.sandbox_cores,
                                    f"arena-reset-{self.reset_sequence}")
        self.profile, self.sandbox_cores = result.profile, result.balance_after
        self.draft = dict(self.profile.ranks)
        self.confirm_reset = False
        self.message = "Arena-Ausbau zurückgesetzt."
        self.scroll = 0

    def resolve(self, ranks, loadout, *, include=None, **base):
        """Use exactly the combat resolver for both draft and next-rank previews."""
        return self._resolved(tuple(sorted(ranks.items())), loadout, include, tuple(sorted(base.items())))

    @lru_cache(maxsize=64)
    def _resolved(self, items, loadout, include, base):
        ranks = dict(items)
        groups = {prefix: {k: v for k, v in ranks.items() if k.startswith(prefix)}
                  for prefix in "ADBUKL"}
        return arsenal.resolve(groups["A"], loadout, drone_ranks=groups["D"],
            bastion_ranks=groups["B"] if groups["B"] or include == "B" else None,
            survival_ranks=groups["U"] if groups["U"] or include == "U" else None,
            commander_ranks=groups["K"] if groups["K"] or include == "K" else None,
            logistics_ranks=groups["L"] if groups["L"] or include == "L" else None,
            **dict(base))


def preview_values(sid, stats, loadout):
    """Values for the selected rank in its stated combat context."""
    n = int(sid[1:])
    if sid[0] == "A":
        return {
            1: {"Haupttreffer": stats.main_damage},
            2: {"Salven/s": 1/stats.interval()},
            3: {"Reichweite +%": 100*stats.range_bonus, "Projektiltempo": stats.projectile_speed},
            4: {"Zusatzläufe": stats.side_count, "Salvenwert vor Krit": stats.main_damage*(1+.35*stats.side_count)},
            5: {"Weitere Ziele": stats.pierce_rank},
            6: {"Krit-Chance %": 100*stats.crit_chance},
            7: {"Sprengspitze aktiv": int(stats.splash), "Radius": 90 if stats.splash else 0},
            8: {"Taktschuss aktiv": int(stats.cadence)},
            9: {"Krit-Faktor": stats.crit_multiplier, "Bossbonus %": 100*stats.boss_bonus},
            10: {"Aktive Salven/s": 1/stats.interval(True) if stats.overdrive else 0},
        }[n]
    if sid[0] == "D":
        d = stats.drone
        return {
            1: {"Drohnen": d.count, "Drohnenwert": d.damage},
            2: {"Schüsse/s · Drohne 1": 1/d.interval(0)},
            3: {"Zielübernahme (s)": .60-.12*d.rank(3) if d.rank(3) else 0},
            4: {"Drohnen": d.count, "Drohnenwert": d.damage},
            5: {"Keilbonus %": 100*d.situation(True, False)},
            6: {"Fokusfenster (s)": .75*d.rank(6)},
            7: {"Abfangen aktiv": int(bool(d.rank(7)))},
            8: {"Synchronfeuer aktiv": int(bool(d.rank(8)))},
            9: {"Fokusbonus %": 100*d.situation(False, True)},
            10: {"Staffelschlag aktiv": int(bool(d.rank(10)))},
        }[n]
    if sid[0] == "B":
        b = stats.bastion
        return {
            1: {"Hüllenbonus %": 6*b.rank(1)},
            2: {"Impulsreduktion %": 75+2*b.rank(2)},
            3: {"Dauerreduktion +%": 100*b.reduction_bonus},
            4: {"Schilddauer (s)": b.shield_duration, "Bereit nach (s)": b.shield_ready},
            5: {"Speicher (s)": b.capacity},
            6: {"Spiegelanteil %": 12*b.rank(6)},
            7: {"Notbarriere % HP": 8 if b.rank(7) else 0},
            8: {"Autoladung s/s": .10+.10*bool(b.rank(8)) if b.rank(5) else 0},
            9: {"Präzisionsblock %": 90 if b.rank(9) else 75+2*b.rank(2)},
            10: {"Nova-Maximum P·s": min(3., 1.35*b.capacity) if b.rank(10) else min(2.4, b.capacity)},
        }[n]
    if sid[0] == "U":
        u = stats.survival
        return {
            1: {"Regeneration HP/s": u.regeneration_bonus(False)},
            2: {"Drohnentick / 1000 HP": u.drone_heal(1000, 1000)},
            3: {"Ladung je 1 % HP Überschuss (s)": .2*u.rank(3)},
            4: {"Zellenbonus / 1000 HP": u.cell_heal(1000, 0), "Ohne Zelle HP/s": u.regeneration_bonus(False)},
            5: {"Triage / 1000 HP": u.drone_heal(1000, 300)},
            6: {"Kaskadenladung (s)": .25*u.rank(6)},
            7: {"Lebensentzug %": 2.5 if u.rank(7) else 0},
            8: {"Brückenschaden P·s": .32 if u.rank(8) else 0},
            9: {"Rettung % HP": 18 if u.rank(9) else 0},
            10: {"Impuls-Maximum P·s": 1.55 if u.rank(10) else 1.20},
        }[n]
    if sid[0] == "K":
        k = stats.commander
        return {
            1: {"Markenbonus %": 3*k.rank(1)},
            2: {"Champion-Faktor": k.champion_factor},
            3: {"Ausweichfenster (s)": k.dodge_window},
            4: {"Scanverlängerung (s)": k.rank(4)},
            5: {"CD bei 1 s Basis": k.champion_cd(1.)},
            6: {"EMP-Pause (s)": .30*k.rank(6)},
            7: {"Abbruch P·s": .80 if k.rank(7) else 0},
            8: {"Kette P·s": .75 if k.rank(8) else 0},
            9: {"Gegenmanöver P·s": .75 if k.rank(9) else 0},
            10: {"Manuelles Paket P·s": 1.40 if k.rank(10) else 0},
        }[n]
    l = stats.logistics
    return {
        1: {"Aktive Credits": l.credits(1000, loadout.radar)[1]},
        2: {"Ladungskapazität": l.capacity},
        3: {"Passiver Faktor": l.passive_rate()},
        4: {"Core-Chance %": l.rank(4)},
        5: {"Ausgabe je Ladung P·s": .25+.05*l.rank(5)},
        6: {"Aktive Credits": l.credits(1000, loadout.radar)[1], "Reparaturbonus bei 5 HP/s": l.repair_bonus(5)},
        7: {"Preis von 1000": l.price(1000)},
        8: {"Bergungsbonus P·s": .45 if l.rank(8) else 0},
        9: {"Heilung % HP": 3.5 if l.rank(9) else 0},
        10: {"Aktive Credits": l.credits(1000, loadout.radar)[1], "Passiver Faktor": l.passive_rate()},
    }[n]
