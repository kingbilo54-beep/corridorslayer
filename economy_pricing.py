"""Listenpreise für Rümpfe und gezielte Anpassungen früher Modulpreise.

Zielstufen sind einsbasiert. Rabatte werden im Werftsystem anschließend
wie bisher angewandt. Die Tabelle ändert keine Kaufvoraussetzungen.
"""

HULL_UPGRADE_PRICES = {
    2: 300, 3: 1200, 4: 2500, 5: 5200, 6: 9500, 7: 15500,
    8: 26000, 9: 42000, 10: 65000, 11: 350000, 12: 900000,
}

# Auf die bisherige Modulkostenkurve, nach Zielstufe. Spätere Stufen
# und insbesondere die zusätzlichen Panzerungsstufen bleiben unverändert.
MODULE_PRICE_MULTIPLIERS = {2: 1.5, 3: 1.8, 4: 1.8, 5: 1.2, 6: 1.1}
MODULE_PRICE_BY_KEY = {"kanonen": {2: 1.0}}


def module_list_price(key, previous_price, source_level):
    target = int(source_level) + 1
    factor = MODULE_PRICE_BY_KEY.get(key, {}).get(target, MODULE_PRICE_MULTIPLIERS.get(target, 1))
    return max(1, round(previous_price * factor))
