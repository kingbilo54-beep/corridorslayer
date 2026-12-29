"""V2 champion operations on the existing summon facade."""
from copy import deepcopy
from champion_v2 import ChampionState, RARITY, SKILLS, available


class ChampionV2Profile:
    def _sync_champions(self):
        state = self.v2
        self.owned = {k: v for k, v in self.owned.items() if k not in RARITY}
        self.owned.update({k: 1 for k in state.stars})
        self.equipped = list(state.equipped)
        self.champion_levels = {k: state.level(k) for k in state.stars}
        self.champion_xp = {k: state.xp[k] for k in state.stars}
        self.pity_legendary = state.draws % 70

    def equip(self, slot, key):
        if key in self.service_officers:
            raise ValueError("Champion dient im Mannschaftsquartier.")
        self.v2.equipped = list(self.equipped)
        self.v2.equip(slot, key)
        self._sync_champions()

    def unequip(self, slot):
        self.equip(slot, None)

    def skill(self, key):
        i = self.v2.selected.get(key, 0)
        result = dict(SKILLS[key][i])
        result.update(key=key, hero=key, variant=i, level=self.v2.level(key),
                      stars=self.v2.stars.get(key, 0))
        return result

    def equipped_heroes(self):
        import rpg_config as cfg
        return [(k, dict(cfg.UNITS_BY_KEY[k], stats={"dmg_mult": 1., "rate_mult": 1., "hp": 0.}))
                for k in self.equipped if k in self.v2.stars and k not in self.service_officers]

    def collection_mods(self):
        import rpg_config as cfg
        return {"drone_dmg_pct": sum(cfg.PASSIV_DRONE_DMG_PCT.get(cfg.UNITS_BY_KEY[k]["rarity"], 0.)
                for k, n in self.owned.items() if n > 0 and k in cfg.UNITS_BY_KEY and k not in RARITY)}

    def pull(self, cores, kind="single", rng=None):
        import random
        rng = rng or random
        cost = self.cost(kind)
        if cores < cost:
            raise ValueError(f"Zu wenig Data Cores: {cost} benötigt.")
        results = [self.v2.roll(rng) for _ in range(self.pull_count(kind))]
        self._sync_champions()
        return dict(spent=cost, results=results, credits_back=0)

    def progress_action(self, action, key):
        if action == "fuse":
            self.v2.fuse(key)
        elif action == "star":
            self.v2.upgrade(key)
        elif action == "item":
            self.v2.use_item(key)
        elif action == "skill":
            choices = available(key, self.v2.stars.get(key, 0))
            self.v2.select(key, choices[(self.v2.selected[key]+1) % len(choices)])
        else:
            raise ValueError("Unbekannte Champion-Aktion.")
        self._sync_champions()

    def serialize(self):
        self.v2.equipped = list(self.equipped)
        self._sync_champions()
        return {"champion_schema": 3, "champion_v2": self.v2.serialize(),
                "owned": dict(self.owned), "legacy_snapshot": deepcopy(self.v2.legacy)}

    def restore(self, data):
        import rpg_config as cfg
        if not isinstance(data, dict):
            raise ValueError("Ungültiger Champion-Spielstand.")
        if data.get("champion_schema") not in (None, 2, 3):
            raise ValueError("Unbekannte Champion-Spielstandversion.")
        if data.get("champion_schema") == 3:
            if set(data)-{"champion_schema", "champion_v2", "owned", "legacy_snapshot"}:
                raise ValueError("Unbekannte Champion-Spielstandfelder.")
            state = ChampionState.restore(data.get("champion_v2"))
        else:
            state = ChampionState.migrate(data, cfg.legacy_champion_xp_for_level)
        old_owned = data.get("owned", {})
        if not isinstance(old_owned, dict) or set(old_owned)-set(cfg.UNITS_BY_KEY):
            raise ValueError("Unbekannter alter Einheitenbestand.")
        self.owned = {k: v for k, v in old_owned.items() if k not in RARITY and type(v) is int and v > 0}
        self.v2 = state
        self.legacy_snapshot = deepcopy(state.legacy)
        self._sync_champions()
