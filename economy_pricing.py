"""Listenpreise für Rümpfe und gezielte Anpassungen früher Modulpreise.

Zielstufen sind einsbasiert. Rabatte werden im Werftsystem anschließend
wie bisher angewandt. C2 ergänzt die Core-Kosten der Zielstufen 5–10.
"""

HULL_UPGRADE_PRICES = {
    2: 300, 3: 2000, 4: 4500, 5: 10000, 6: 21000, 7: 50000,
    8: 105000, 9: 140000, 10: 175000, 11: 350000, 12: 900000,
}

# C2: Zusatzbedarf gegenüber den bisherigen Rumpf-Voraussetzungen.
# R11/R12 bleiben vorerst unverändert.
HULL_EXTRA_CORES = {5: 1, 6: 2, 7: 3, 8: 5, 9: 7, 10: 10}
ACTIVE_CREDIT_SCALE = 0.85
REPEAT_CREDIT_SCALE = 0.80
REGULAR_CORE_DROP_SCALE = 0.12

# Auf die bisherige Modulkostenkurve, nach Zielstufe. Spätere Stufen
# und insbesondere die zusätzlichen Panzerungsstufen bleiben unverändert.
MODULE_PRICE_MULTIPLIERS = {2: 1.5, 3: 1.8, 4: 1.8, 5: 1.2, 6: 1.1}
MODULE_PRICE_BY_KEY = {"kanonen": {2: 1.0}}


def module_list_price(key, previous_price, source_level):
    target = int(source_level) + 1
    factor = MODULE_PRICE_BY_KEY.get(key, {}).get(target, MODULE_PRICE_MULTIPLIERS.get(target, 1))
    return max(1, round(previous_price * factor))
