"""Interior crew assignments and one-encounter service effects."""
from collections import Counter

HULLS = (11, 12)
PRICES = ((70000, 16), (180000, 36))
CAMPAIGNS = (3, 4)
ROLES = ("navigation", "maintenance", "command", "fleet")
LABELS = dict(zip(ROLES, ("Navigation", "Wartung", "Gefechtsleitung", "Flottenführung")))
DETAILS = {
    "navigation": "Eine zusätzliche vorab erzeugte Route je Expedition.",
    "maintenance": "Eine vorhandene Zelle automatisch bei höchstens 30 % Hülle.",
    "command": "8 zusätzliche Kommandopunkte beim Gefechtsstart.",
    "fleet": "Drohnen bevorzugen angreifbare Bossmodule bei der Zielsuche.",
}
OFFICERS = {
    "ingenieur": ("maintenance", "Feldmeister", "Einmal 35 % Hülle ohne Zelle bei höchstens 50 %."),
    "lyra": ("command", "Taktische Vorausplanung", "30 Startpunkte und einmal +3 s auf einen offensiven Befehl."),
    "nova": ("fleet", "Resonanzführung", "20 s +100 % direkte Drohnentreffer gegen Bosse; bis zu zwei Module öffnen."),
}
OFFICER_DUTIES = {
    **{(data[0], key): data[2] for key, data in OFFICERS.items()},
    ("navigation", "lyra"): "Eine zusätzliche sichere Route; zeigt die zulässigen Gegnerfamilien.",
}

def officers_for(role):
    return tuple(key for duty, key in OFFICER_DUTIES if duty == role)
def empty():
    return []

def slots(rank):
    return min(2, max(0, int(rank)))

def clean(raw, rank):
    if raw is None:
        return []
    if not isinstance(raw, list) or len(raw) > 2:
        raise ValueError("Ungültige Dienstposten.")
    out, roles, officers = [], set(), set()
    for entry in raw:
        if not isinstance(entry, dict):
            raise ValueError("Ungültiger Dienstposten.")
        role, officer = entry.get("role"), entry.get("officer")
        if role not in ROLES or role in roles:
            raise ValueError("Dienstposten doppelt oder unbekannt.")
        if officer is not None and ((role, officer) not in OFFICER_DUTIES or officer in officers):
            raise ValueError("Offizier passt nicht zum Dienstposten.")
        roles.add(role)
        if officer:
            officers.add(officer)
        out.append({"role": role, "officer": officer})
    if len(out) > slots(rank):
        raise ValueError("Zu viele Dienstposten.")
    return out

def available_roles(rank, rooms):
    if rank <= 0:
        return ()
    return tuple(role for role in ROLES if
        (role == "navigation" and rooms.get("navigation_center", 0) > 0) or
        (role == "maintenance" and rooms.get("production", 0) > 0) or
        (rank >= 2 and role == "command" and rooms.get("command", 0) > 0) or
        (rank >= 2 and role == "fleet"))

def validate(raw, rank, owned, rooms=None):
    result = clean(raw, rank)
    for row in result:
        if rooms is not None and row["role"] not in available_roles(rank, rooms):
            raise ValueError("Das zugehörige System ist noch nicht freigeschaltet.")
        if row["officer"] and not owned.get(row["officer"], 0):
            raise ValueError("Offizier befindet sich nicht im Besitz.")
    return result

def officers(assignments):
    return {row["officer"] for row in assignments if row["officer"]}

class CrewRuntime:
    def __init__(self, assignments, rank):
        self.assignments = clean(assignments, rank)
        self.roles = {r["role"]: r["officer"] for r in self.assignments}
        self.clock = 0.
        self.repaired = False
        self.nova_until = None
        self.nova_limit = 0.
        self.nova_used = 0.
        self.nova_modules = set()
        self.lyra_used = False
        self.metrics = Counter()

    def advance(self, dt):
        self.clock += max(0., float(dt))

    @property
    def navigation(self):
        return "navigation" in self.roles

    @property
    def fleet(self):
        return "fleet" in self.roles

    @property
    def command_bonus(self):
        return 30. if self.roles.get("command") == "lyra" else 8. if "command" in self.roles else 0.

    @property
    def repair_fraction(self):
        return .35 if self.roles.get("maintenance") == "ingenieur" else .18

    @property
    def free_repair(self):
        return self.roles.get("maintenance") == "ingenieur"

    def enhance_command(self, command, key):
        from interior_command import COMMANDS
        if (self.roles.get("command") != "lyra" or self.lyra_used or
                key not in COMMANDS or not COMMANDS[key].offensive or
                key not in command.active):
            return
        command.active[key].until += 3.
        self.lyra_used = True
        self.metrics["lyra_extended"] += 1

    def should_repair(self, hp, maximum):
        threshold = .50 if self.roles.get("maintenance") == "ingenieur" else .30
        return ("maintenance" in self.roles and not self.repaired and maximum > 0
                and 0 < hp <= maximum * threshold)

    def repaired_cell(self):
        self.repaired = True
        self.metrics["field_repairs" if self.free_repair else "auto_cells"] += 1

    def drone_bonus(self, enemy, base, module=None):
        """Post-mitigation bonus for direct offensive drone hits only."""
        if self.roles.get("fleet") != "nova" or not enemy.is_boss or base <= 0:
            return 0.
        if self.nova_until is None:
            self.nova_until = self.clock + 20.
            self.nova_limit = .20 * max(0., float(enemy.max_hp))
        if self.clock >= self.nova_until - 1e-9:
            return 0.
        bonus = base
        if module is not None:
            key = (id(enemy), module.component_id)
            if key not in self.nova_modules and len(self.nova_modules) < 2:
                self.nova_modules.add(key)
                bonus += .20 * max(0., float(module.max_hp))
        bonus = min(bonus, max(0., self.nova_limit - self.nova_used))
        self.nova_used += bonus
        self.metrics["nova_bonus"] += bonus
        return bonus
