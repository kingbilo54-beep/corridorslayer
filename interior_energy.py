"""Interior reactor and defense rules. Combat clocks use simulation seconds."""
from collections import Counter
from dataclasses import dataclass

REACTOR = "reactor_chamber"
DEFENSE = "defense_center"
BUDGET = (0, 6, 8)
DEFAULT = {0: (0, 0, 0), 1: (2, 2, 2), 2: (3, 3, 2)}
TRANSFER_CD = 2.
RESERVE_DISCOUNT = 20.
COMMAND_EXCLUDED = frozenset(("emergency", "total", "bastion"))


@dataclass(frozen=True)
class Defense:
    label: str
    rank: int
    kinds: tuple
    charges: int
    cooldown: float
    fraction: float
    cap: float
    front: bool = False


SYSTEMS = {
    "kinetic": Defense("Kinetischer Ableiter", 1, ("projectile",), 2, 16., .25, .04, True),
    "beam": Defense("Strahlverteiler", 2, ("beam",), 2, 20., .30, .04),
    "shock": Defense("Stoßanker", 3, ("area", "contact"), 1, 30., .35, .06),
}
ACTIVE_SECONDS = 2.
GLOBAL_LOCK = 1.


def clean_config(raw, reactor_rank, defense_rank):
    raw = raw if isinstance(raw, dict) else {}
    rank = max(0, min(2, int(reactor_rank)))
    budget = BUDGET[rank]
    alloc = raw.get("allocation", DEFAULT[rank])
    if not (isinstance(alloc, (list, tuple)) and len(alloc) == 3
            and all(type(n) is int and 0 <= n <= 4 for n in alloc)):
        alloc = DEFAULT[rank]
    alloc = list(alloc)
    if sum(alloc) != budget:
        # Preserve a lower-rank allocation when a new reactor rank is bought.
        if rank == 2 and sum(alloc) == 6:
            for i in (0, 1, 2, 0, 1, 2):
                if sum(alloc) >= budget:
                    break
                if alloc[i] < 4:
                    alloc[i] += 1
        else:
            alloc = list(DEFAULT[rank])
    limit = min(2, max(0, int(defense_rank)))
    available = [k for k, s in SYSTEMS.items() if s.rank <= defense_rank]
    chosen = raw.get("defense", available[:limit])
    if not isinstance(chosen, (list, tuple)):
        chosen = available[:limit]
    chosen = list(dict.fromkeys(k for k in chosen if isinstance(k, str) and k in available))[:limit]
    for k in available:
        if len(chosen) >= limit:
            break
        if k not in chosen:
            chosen.append(k)
    mode = raw.get("reserve_mode", "field")
    return {"allocation": alloc if rank else list(DEFAULT[0]), "defense": chosen,
            "reserve_mode": mode if mode in ("field", "command") else "field"}


def validate_config(raw, reactor_rank, defense_rank):
    if not isinstance(raw, dict):
        raise ValueError("Ungültige Raumkonfiguration.")
    allocation = raw.get("allocation")
    rank = max(0, min(2, int(reactor_rank)))
    if (not isinstance(allocation, (tuple, list)) or len(allocation) != 3
            or any(type(n) is not int or not 0 <= n <= 4 for n in allocation)
            or sum(allocation) != BUDGET[rank]):
        raise ValueError("Energieverteilung ist ungültig.")
    selected = raw.get("defense")
    if (not isinstance(selected, (tuple, list)) or len(selected) != min(2, defense_rank)
            or any(not isinstance(k, str) or k not in SYSTEMS or SYSTEMS[k].rank > defense_rank for k in selected)
            or len(set(selected)) != len(selected)):
        raise ValueError("Verteidigungsauswahl ist ungültig.")
    if raw.get("reserve_mode") not in ("field", "command"):
        raise ValueError("Ungültiger Reservemodus.")
    return clean_config(raw, rank, defense_rank)


class EnergyRuntime:
    def __init__(self, reactor_rank=0, defense_rank=0, config=None, aux=None):
        self.reactor_rank = max(0, min(2, int(reactor_rank)))
        self.defense_rank = max(0, min(3, int(defense_rank)))
        self.config = clean_config(config, self.reactor_rank, self.defense_rank)
        self.allocation = list(self.config["allocation"])
        self.clock = 0.
        self.transfer_ready = 0.
        self.global_ready = 0.
        self.ready = {}
        self.charges = {k: SYSTEMS[k].charges for k in self.config["defense"]}
        self.active = None
        self.reserve_available = ((aux == "F08" and self.reactor_rank >= 1 and self.defense_rank >= 1)
                                  or (aux == "F11" and self.reactor_rank >= 2 and self.defense_rank >= 2))
        self.reserve_mode = ("command" if aux == "F11" and self.config["reserve_mode"] == "command" else "field")
        self.metrics = Counter()

    def advance(self, dt):
        self.clock += max(0., float(dt))

    def factors(self):
        if not self.reactor_rank:
            return 1., 1., 1.
        w, d, v = self.allocation
        return 1. + .08 * (w - 2), 1. + .08 * (d - 2), 1. - .06 * (v - 2)

    def transfer(self, src, dst):
        if (not self.reactor_rank or src not in range(3) or dst not in range(3) or src == dst
                or self.clock + 1e-9 < self.transfer_ready
                or self.allocation[src] <= 0 or self.allocation[dst] >= 4):
            return False
        self.allocation[src] -= 1
        self.allocation[dst] += 1
        self.transfer_ready = self.clock + TRANSFER_CD
        self.metrics["transfers"] += 1
        return True

    def activate(self, key, max_hp):
        if (key not in self.charges or self.charges[key] <= 0 or max_hp <= 0
                or self.clock + 1e-9 < self.global_ready
                or self.clock + 1e-9 < self.ready.get(key, 0.)):
            return False
        spec = SYSTEMS[key]
        self.charges[key] -= 1
        self.ready[key] = self.clock + spec.cooldown
        self.active = {"key": key, "start": self.clock, "end": self.clock + ACTIVE_SECONDS,
                       "limit": spec.cap * max_hp}
        self.global_ready = self.clock + ACTIVE_SECONDS + GLOBAL_LOCK
        self.metrics["activated_" + key] += 1
        return True

    def mitigate(self, loss, kind, direction=None, duration=None, end_time=None):
        if loss <= 0:
            return loss
        loss *= self.factors()[2]
        active = self.active
        if not active or active["limit"] <= 0:
            return loss
        spec = SYSTEMS[active["key"]]
        if kind not in spec.kinds:
            return loss
        if spec.front and (not direction or direction[0] >= 0 or abs(direction[1]) > -direction[0]):
            return loss
        end_time = self.clock if end_time is None else end_time
        if duration and duration > 0:
            overlap = max(0., min(end_time, active["end"]) -
                          max(end_time-duration, active["start"]))
            fraction = min(1., overlap / duration)
        else:
            fraction = float(active["start"] <= end_time < active["end"])
        prevented = min(active["limit"], loss * spec.fraction * fraction)
        active["limit"] = max(0., active["limit"] - prevented)
        self.metrics["prevented_" + active["key"]] += prevented
        return max(0., loss - prevented)

    def can_reserve(self, mode):
        return self.reserve_available and self.reserve_mode == mode

    def consume_reserve(self, mode):
        if not self.can_reserve(mode):
            return False
        self.reserve_available = False
        self.metrics["reserve_" + mode] += 1
        return True
