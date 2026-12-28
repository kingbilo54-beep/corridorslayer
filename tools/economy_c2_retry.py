"""A player retries a lost mission after a relevant build change, if possible."""


class AdaptiveRetry:
    def combat_build(self):
        return (self.m.ship_hull_level, self.player.level,
                tuple(self.m.get(k).level for k in ("kanonen", "antrieb", "schild", "huelle",
                                                     "reaktor", "hangar", "reparatur")),
                tuple(sorted(self.profile.ranks)), tuple(sorted(self.m.fortress_rooms.items())))

    def can_improve(self):
        quotes = [self.m.upgrade_quote("ship")]
        quotes.extend(self.m.upgrade_quote("module", k) for k in
                      ("kanonen", "antrieb", "schild", "huelle", "reaktor", "hangar", "reparatur"))
        return any(q and all(r.met for r in q.requirements if r.label not in ("Credits", "Data Cores"))
                   for q in quotes)

    def settle(self, sector, stage, result):
        farm = self.farm
        before = self.combat_build()
        pending = getattr(self, "_retry_build", None)
        out = super().settle(sector, stage, result)
        after = self.combat_build()
        if farm is None and not result["won"]:
            if self.farm is not None and after == before:
                self._retry_build = before
                self._retry_farms = 0
            else:
                self._retry_build = None
                self.farm = None
        elif farm is not None and pending is not None:
            self._retry_farms += int(result["won"])
            if not result["won"] or after != pending or not self.can_improve() or self._retry_farms >= 5:
                self._retry_build = None
                self.farm = None
            else:
                self.farm = farm
        return out
