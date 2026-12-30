# -*- coding: utf-8 -*-
"""Data catalog for campaign destinations and playable-ship campaign tracks.

The catalog deliberately contains no Pygame or save-system dependencies.
Planet IDs match the established sector IDs so existing saves and map links
remain valid. Add new campaign content by adding a profile here.
"""

PLANETS = {
    1: {"id": "earth", "name": "ERDE", "kind": "planet",
        "story": "Heimatwelt der Flotte. Erste Verteidigungslinie gegen die Invasionsflotte.",
        "roster": ("skitter", "lancer", "interceptor", "shard"),
        "arcs": ((1, 4, "VERTEIDIGUNG"), (5, 10, "VORSTOSS"), (11, 14, "GEGENANGRIFF")),
        "bosses": {5: None, 10: None, 15: "dragon"},
        "final_boss": "dragon", "recommended_hull": 1,
        "reward_profile": 1.0},
    2: {"id": "orbital_station", "name": "RAUMSTATION", "kind": "station",
        "story": "Verlassene Orbitalstation. Feindliche Truppen haben die Ringe besetzt.",
        "roster": ("eye", "husk", "carrier", "interceptor"),
        "arcs": ((1, 4, "DOCKRINGE"), (5, 10, "REAKTOR"), (11, 14, "KOMMANDODECK")),
        "bosses": {5: None, 10: "dragon", 15: "astral_centaur"},
        "final_boss": "astral_centaur", "recommended_hull": 2,
        "reward_profile": 1.03},
    3: {"id": "asteroid_belt", "name": "ASTEROIDENGÜRTEL", "kind": "region",
        "story": "Verdeckte Feindbasis zwischen den Felsen. Vorsicht: Hinterhalte.",
        "roster": ("stalker", "medusa", "eye", "crystal"),
        "arcs": ((1, 4, "FELSSCHATTEN"), (5, 10, "MINENFELD"), (11, 14, "FEINDBASIS")),
        "bosses": {5: "dragon", 10: "astral_centaur", 15: "colossal_armadillo"},
        "final_boss": "colossal_armadillo", "recommended_hull": 3,
        "reward_profile": 1.06},
    4: {"id": "mars", "name": "MARS", "kind": "planet",
        "story": "Die Bergungswerke der Marskolonie Kaime stehen unter Beschuss.",
        "roster": ("husk", "hive", "wraith", "skitter"),
        "arcs": ((1, 4, "KOLONIE"), (5, 10, "BERGUNGSWERKE"), (11, 14, "POLKAPPE")),
        "bosses": {5: "dragon", 10: "astral_centaur", 15: "corrupted_gryphon"},
        "final_boss": "corrupted_gryphon", "recommended_hull": 4,
        "reward_profile": 1.09},
    5: {"id": "dark_sector", "name": "DUNKLER SEKTOR", "kind": "region",
        "story": "Im Dunklen Sektor sichert die Invasionsflotte den Zugang zum Riss.",
        "roster": ("shard", "wraith", "hive", "stalker"),
        "arcs": ((1, 4, "RANDZONE"), (5, 10, "SCHLACHTLINIE"), (11, 14, "FLAGGSCHIFF")),
        "bosses": {5: "colossal_armadillo", 10: "corrupted_gryphon", 15: "dreadmaw_behemoth"},
        "final_boss": "dreadmaw_behemoth", "recommended_hull": 5,
        "reward_profile": 1.12},
    6: {"id": "rift", "name": "DER RISS", "kind": "rift",
        "story": "Der Sprung durch den Riss ist gelungen. Dahinter koordinierte Flotten.",
        "roster": ("interceptor", "crystal", "wraith", "shard"),
        "arcs": ((1, 4, "RISSRAND"), (5, 10, "GRAVITATIONSSTROM"), (11, 14, "NULLZONE")),
        "bosses": {5: "astral_centaur", 10: "colossal_armadillo", 15: "obsidian_mantis"},
        "final_boss": "obsidian_mantis", "recommended_hull": 7,
        "reward_profile": 1.16},
    7: {"id": "nebula_core", "name": "NEBELKERN", "kind": "nebula",
        "story": "Ein Sternennebel voller Werft-Schleusen. Hier baut der Feind seine Schiffe.",
        "roster": ("carrier", "medusa", "hive", "eye"),
        "arcs": ((1, 4, "NEBELFELD"), (5, 10, "WERFTSCHLEUSEN"), (11, 14, "KERNWERFT")),
        "bosses": {5: "dreadmaw_behemoth", 10: "obsidian_mantis", 15: "primordial_serpent"},
        "final_boss": "primordial_serpent", "recommended_hull": 9,
        "reward_profile": 1.20},
    8: {"id": "coreworld", "name": "KERNWELT", "kind": "planet",
        "story": "Der Kern fällt. Ein Notsignal aus Karthax ruft die Flotte weiter.",
        "roster": ("eye", "wraith", "husk", "crystal"),
        "arcs": ((1, 4, "AUSSENRING"), (5, 10, "KERNMANTEL"), (11, 14, "KERN")),
        "bosses": {5: "corrupted_gryphon", 10: "obsidian_mantis", 15: "void_lurker"},
        "final_boss": "void_lurker", "recommended_hull": 10,
        "reward_profile": 1.25},
    9: {"id": "karthax", "name": "KARTHAX", "kind": "planet",
        "story": "Im Trümmerring von Karthax formiert sich eine neue Invasionsflotte.",
        "roster": ("stalker", "medusa", "carrier", "shard"),
        "arcs": ((1, 4, "TRÜMMERRING"), (5, 10, "SINKENDER MOND"), (11, 14, "SCHIFFSGRÄBER")),
        "bosses": {5: "obsidian_mantis", 10: "dreadmaw_behemoth", 15: "shadow_weave"},
        "final_boss": "shadow_weave", "recommended_hull": 11,
        "reward_profile": 1.28},
    10: {"id": "nyx", "name": "NYX-MOND", "kind": "moon",
         "story": "Unter der ewigen Nacht von Nyx liegt ein besetzter Militärkomplex.",
         "roster": ("wraith", "husk", "interceptor", "eye"),
         "arcs": ((1, 4, "NACHTSEITE"), (5, 10, "MONDBASIS"), (11, 14, "KOMMANDOBUNKER")),
         "bosses": {5: "void_lurker", 10: "astral_centaur", 15: "spire_walker"},
         "final_boss": "spire_walker", "recommended_hull": 11,
         "reward_profile": 1.31},
    11: {"id": "ashen_array", "name": "ASHEN ARRAY", "kind": "station",
         "story": "Die ausgebrannte Werft sendet noch immer feindliche Signaturen.",
         "roster": ("crystal", "eye", "medusa", "carrier"),
         "arcs": ((1, 4, "WERFTSCHROTT"), (5, 10, "SCHMELZDOCKS"), (11, 14, "KONTROLLTURM")),
        "bosses": {5: "colossal_armadillo", 10: "shadow_weave", 15: "brute"},
         "final_boss": "brute", "recommended_hull": 12,
         "reward_profile": 1.34},
    12: {"id": "vesper", "name": "VESPER", "kind": "planet",
         "story": "Vespers Kolonien halten die letzte sichere Nachschublinie.",
         "roster": ("lancer", "skitter", "crystal", "hive"),
         "arcs": ((1, 4, "KOLONIEN"), (5, 10, "SANDMEER"), (11, 14, "ORBITALRING")),
        "bosses": {5: "corrupted_gryphon", 10: "primordial_serpent", 15: "interceptor"},
        "final_boss": "interceptor", "recommended_hull": 12,
         "reward_profile": 1.37},
    13: {"id": "cinder_ring", "name": "CINDER RING", "kind": "region",
         "story": "Zwischen den glühenden Brocken wird ein schwerer Kreuzer eskortiert.",
        "roster": ("shard", "stalker", "eye", "medusa"),
         "arcs": ((1, 4, "GLUTFELD"), (5, 10, "BROCKENKETTE"), (11, 14, "KREUZERWRACK")),
         "bosses": {5: "astral_centaur", 10: "obsidian_mantis", 15: "colossal_armadillo"},
         "final_boss": "colossal_armadillo", "recommended_hull": 12,
         "reward_profile": 1.40},
    14: {"id": "orpheus_lab", "name": "ORPHEUS LABOR", "kind": "station",
         "story": "Das verlassene Orpheus-Labor wurde von einem Schwarm übernommen.",
         "roster": ("eye", "hive", "wraith", "lancer"),
         "arcs": ((1, 4, "FORSCHUNGSMODUL"), (5, 10, "QUARANTÄNE"), (11, 14, "REAKTORKERN")),
         "bosses": {5: "shadow_weave", 10: "spire_walker", 15: "obsidian_mantis"},
         "final_boss": "obsidian_mantis", "recommended_hull": 12,
         "reward_profile": 1.43},
    15: {"id": "throneworld", "name": "THRONMOND", "kind": "moon",
         "story": "Der Astralkentaur bewacht den Thronmond. Hinter ihm öffnet sich ein zweiter Riss.",
         "roster": ("carrier", "crystal", "husk", "interceptor"),
         "arcs": ((1, 4, "AUSSENVERTEIDIGUNG"), (5, 10, "KRONSTADT"), (11, 14, "THRONKERN")),
         "bosses": {5: "primordial_serpent", 10: "dreadmaw_behemoth", 15: "astral_centaur"},
         "final_boss": "astral_centaur", "recommended_hull": 12,
         "reward_profile": 1.50},
}

# Early encounters use existing normal-enemy archetypes as elites until a boss
# has been introduced. None in the boss schedule denotes one of these slots.
ELITE_ENCOUNTERS = {(1, 5): "lancer", (1, 10): "interceptor", (2, 5): "husk"}


def elite_type_for(planet_id, stage_id):
    return ELITE_ENCOUNTERS.get((int(planet_id), int(stage_id)))


# Area artwork is stored in the repository's existing bg/<set>_bg folders.
# Chapter 1 covers stages 1–5, chapter 2 stages 6–10, chapter 3 stages 11–15.
PLANET_BACKGROUND_SETS = {
    1: "kriegs_gebiet", 2: "verlassene_raumstation", 3: "kritsall_welt",
    4: "vulkanischer_planet", 5: "feindliches_imperium", 6: "dimensions_riss",
    7: "nebel_sektor", 8: "der_kern", 9: "nekropole", 10: "eis_planet",
    11: "maschinen_welt", 12: "wüsten_planet",
    13: "ozean_welt", 14: "toxischer_planet", 15: "alien_dschungel_welt",
}

CAMPAIGN_GIF_NAMES = {
    1: ("Aschefall_1", "Glutfront_2", "Sternenbruch_3"),
    2: ("Orbitalbruch_1", "Plasmakammern_2", "Truemmerfeld_3"),
    3: ("Prismental_1", "Kristallgrotte_2", "Resonanzwerk_3"),
    4: ("Lavamine_1", "Kratersee_2", "Vulkanstrom_3"),
    5: ("Abendstadt_1", "Orbitalwerft_2", "Schildstadt_Himmelslicht_3"),
    6: ("Dimensionsbruch_1", "Weltenstrudel_2", "Risssturm_3"),
    7: ("Sternenstrom_V3_1", "Plasmasturm_V3_2", "Obeliskenpass_V3_3"),
    8: ("Sternenwirbel_1", "Reaktorkern_2", "Blitzportal_3"),
    9: ("Nekropole_01_Totenpfad_1", "Nekropole_02_Grabkammern_2", "Nekropole_03_Seelentempel_3"),
    10: ("Froststation_1", "Sturmpass_2", "Eisschlucht_3"),
    11: ("Hochofenviertel_V2_1", "Nachtschicht_V2_2", "Ringreaktor_V2_3"),
    12: ("Duenenmeer_1", "Sandruinen_2", "Sturmstation_3"),
    13: ("Sturmplattform_V2_1", "Brechersee_V4_2", "Tiefenriff_3"),
    14: ("Giftfabrik_1", "Saeurestrom_2", "Sporensumpf_3"),
    15: ("Nebelwald_1", "Runenruinen_2", "Sporenwald_3"),
}

def background_chapter(stage_id):
    stage = int(stage_id)
    if not 1 <= stage <= 15:
        return None
    return (stage - 1) // 5 + 1


def planet_background_path(planet_id, stage_id, root="bg"):
    """Return the original animated background for a campaign stage."""
    import os
    sector = int(planet_id)
    chapter = background_chapter(stage_id)
    set_name = PLANET_BACKGROUND_SETS.get(sector)
    if not set_name or chapter is None:
        return None
    # The Riss GIFs were delivered inside der_kern_bg/gifs/gifs.
    folder = (os.path.join(root, "der_kern_bg", "gifs", "gifs") if sector == 6
              else os.path.join(root, f"{set_name}_bg", "gifs"))
    return os.path.join(folder, CAMPAIGN_GIF_NAMES[sector][chapter - 1] + ".gif")


def planet_static_background_path(planet_id, stage_id, root="bg"):
    import os
    set_name = PLANET_BACKGROUND_SETS.get(int(planet_id))
    chapter = background_chapter(stage_id)
    if not set_name or chapter is None:
        return None
    return os.path.join(root, f"{set_name}_bg", f"{chapter}.jpg")


def planet_background_pack_path(planet_id, stage_id, root="bg"):
    import os
    sector = int(planet_id)
    chapter = background_chapter(stage_id)
    if sector not in CAMPAIGN_GIF_NAMES or chapter is None:
        return None
    return os.path.join(root, "compiled", "v1", f"sector_{sector:02d}_{chapter}.bgpack")

# A ship campaign is a challenge overlay on real planet missions. It records
# its own completions without owning or rewriting planet-stage progress.
# Fortress is currently the only player-controlled hull in the runtime.
SHIP_CAMPAIGNS = {
    "fortress": {
        "name": "FORTRESS · BELAGERUNGSKAMPAGNE",
        "trait": "Schwere Hülle: Überleben und kontrollierter Vorstoß",
        "missions": (
            {"id": "earth_guard", "planet": 1, "stage": 5, "hull": 1,
             "title": "ERSTER SCHUTZWALL", "objective": "Elite-Verband auf der Erde abfangen."},
            {"id": "station_breaker", "planet": 2, "stage": 10, "hull": 3,
             "title": "DOCKBRECHER", "objective": "Den Stationskommandanten ausschalten."},
            {"id": "mars_siege", "planet": 4, "stage": 10, "hull": 5,
             "title": "MARS-BELAGERUNG", "objective": "Die Bergungswerke gegen den Elite-Boss halten."},
            {"id": "rift_anchor", "planet": 6, "stage": 15, "hull": 7,
             "title": "ANKER IM RISS", "objective": "Den Riss-Boss im direkten Vorstoß besiegen."},
            {"id": "coreworld_last_stand", "planet": 8, "stage": 15, "hull": 10,
             "title": "LETZTE BASTION", "objective": "Den Kernwelt-Endboss bezwingen."},
        ),
    },
}


def planet_profile(planet_id):
    return PLANETS.get(int(planet_id))


def final_boss_type(planet_id):
    profile = planet_profile(planet_id)
    return profile["final_boss"] if profile else None


def boss_type_for(planet_id, stage_id):
    profile = planet_profile(planet_id)
    return profile.get("bosses", {}).get(int(stage_id)) if profile else None


def ship_profile(ship_id):
    return SHIP_CAMPAIGNS.get(str(ship_id))


def next_ship_mission(progress, ship_id="fortress"):
    profile = ship_profile(ship_id)
    if not profile:
        return None
    completed = set(progress.get(ship_id, ())) if isinstance(progress, dict) else set()
    return next((m for m in profile["missions"] if m["id"] not in completed), None)
