"""Inventory phase-two body art used or requested by the current controllers."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from PIL import Image
from boss_phases import BOSS_PHASES
from boss_attack_sequences import BOSS_SEQUENCES, SUPPORT_CLIPS
from enemy_animation_system import NEW_ENEMY_ANIMATIONS

# Dedicated movement and special-action sheets that would replace the current
# phase-two idle fallback. These are suggested names, not generated assets.
EXTRA = {
    "astral_centaur": ("walk", "gallop", "anticipation"),
    "colossal_armadillo": ("walk", "anticipation", "recovery"),
    "corrupted_gryphon": ("fly", "glide", "landing", "anticipation"),
    "dreadmaw_behemoth": ("walk", "charge_run", "life_drain_prepare",
                          "life_drain_loop", "life_drain_recovery", "recovery"),
    "obsidian_mantis": ("walk", "dash", "recovery"),
    "primordial_serpent": ("walk", "dash", "recovery"),
    "shadow_weave": ("walk", "sprint", "recovery"),
    "spire_walker": ("walk", "beam_charge", "beam_attack", "beam_recovery", "recovery"),
    "void_lurker": ("move", "teleport_out", "teleport_in", "recovery"),
    "lich_dragon": ("fly", "recovery"),
}
ACTION_NAMES = {
    "astral_lances": "ranged_attack", "centaur_charge": "charge_attack",
    "centaur_sweep": "melee_attack", "talon_dive": "dive_attack",
    "wing_sweep": "wing_sweep", "talon_sweep": "talon_sweep",
}


def build_report():
    lines = ["# Fehlende Phasen-2-Körperanimationen", "",
             "Die Liste vergleicht die Phase-2-Registrierung mit den aktiven Controllern. "
             "Vorgeschlagene Namen sind nicht vorhandene Dateien. Eigene Sheets für "
             "Vorbereitung und Erholung sind optional, wenn ein vorhandenes "
             "Angriffsblatt den Abschnitt bereits abdeckt. Bis dahin bleibt die "
             "Phase-2-Körpergrafik sichtbar. Es werden keine Bilder erzeugt.", "",
             "`lich_dragon` ist ein Testarena-Archetyp. `brute`, `interceptor` und "
             "`dragon` haben keine zweite Form in `BOSS_PHASES`.", "",
             "| Boss | Kategorie | Dateiname | Status |", "| --- | --- | --- | --- |"]
    for kind in BOSS_PHASES:
        config = NEW_ENEMY_ANIMATIONS.get(kind, {})
        states = config.get("states", {})
        categories = {"transform", "idle", "anticipation", "recovery", "hurt", "death",
                      *EXTRA.get(kind, ())}
        categories.update(name.removeprefix("phase2_") for name, spec in states.items()
                          if spec.phase == 2 and name.startswith("phase2_"))
        for action in BOSS_SEQUENCES.get(kind, {}).get(2, ()):
            spec = states.get(action.clip)
            if not spec or spec.phase != 2:
                categories.add(ACTION_NAMES.get(action.key, action.clip))
            for support in SUPPORT_CLIPS.get(action.key, ()):
                if support and not support.startswith("phase2_"):
                    categories.add(support)
        for category in sorted(categories):
            name = "phase2_" + category
            spec = states.get(name)
            proposed = "phase2_damage_taken" if category == "hurt" else name
            filename = spec.file if spec and spec.phase == 2 else proposed + ".png"
            path = ROOT / "new_enemy_asstes" / config.get("folder", kind) / filename
            if spec and spec.phase == 2:
                try:
                    with Image.open(path) as image:
                        image.verify()
                    status = "registriert, Datei lesbar"
                except (OSError, ValueError):
                    status = "registriert, Datei fehlt oder ist unlesbar"
            elif path.is_file():
                status = "Datei vorhanden, nicht als Phase 2 registriert"
            else:
                status = "fehlt, vorgeschlagener Name"
            lines.append(f"| {kind} | {category} | `{filename}` | {status} |")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    destination = ROOT / "reports" / "BOSS_PHASE2_ANIMATION_GAPS.md"
    destination.parent.mkdir(exist_ok=True)
    destination.write_text(build_report(), encoding="utf-8")
    print(destination)
