"""Gemeinsame Hüllenwerte für Kampf, Werft und Simulationen."""

BASE_HP = 1000
HULL_MAX_LEVEL = 12
ARMOR_MAX_LEVEL = 27
HULL_FIRST_GAIN = 80
HULL_GROWTH = 1.65
ARMOR_FIRST_GAIN = 100
ARMOR_GROWTH = 1.60


def _bonus(level, maximum, first_gain, growth):
    purchases = min(maximum, max(1, int(level))) - 1
    return round(first_gain * (growth ** purchases - 1) / (growth - 1))


def hull_bonus(level):
    return _bonus(level, HULL_MAX_LEVEL, HULL_FIRST_GAIN, HULL_GROWTH)


def armor_bonus(level):
    return _bonus(level, ARMOR_MAX_LEVEL, ARMOR_FIRST_GAIN, ARMOR_GROWTH)


def maximum_hp(hull, armor, hp_pct=0.0, flat=0.0, champion_hp=0.0):
    """Prozentboni additiv, danach einmal auf die gesamte flache Hülle."""
    return (BASE_HP + hull_bonus(hull) + armor_bonus(armor) + flat + champion_hp) * (1 + hp_pct)
