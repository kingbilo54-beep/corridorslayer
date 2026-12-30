"""Gemeinsame Hüllenwerte für Kampf, Werft und Simulationen."""

BASE_HP = 1000
HULL_MAX_LEVEL = 12
ARMOR_MAX_LEVEL = 27
HULL_FIRST_GAIN = 80
HULL_GROWTH = 1.65
ARMOR_FIRST_GAIN = 100
ARMOR_GROWTH = 1.60
ARMOR_FIRST_BREAK = 15
ARMOR_SECOND_BREAK = 18
ARMOR_MID_GROWTH = 1.20
ARMOR_END_GROWTH = 1.10


def _bonus(level, maximum, first_gain, growth):
    purchases = min(maximum, max(1, int(level))) - 1
    return round(first_gain * (growth ** purchases - 1) / (growth - 1))


def hull_bonus(level):
    return _bonus(level, HULL_MAX_LEVEL, HULL_FIRST_GAIN, HULL_GROWTH)


def armor_bonus(level):
    level = min(ARMOR_MAX_LEVEL, max(1, int(level)))
    early = _bonus(min(level, ARMOR_FIRST_BREAK), ARMOR_MAX_LEVEL, ARMOR_FIRST_GAIN, ARMOR_GROWTH)
    mid = round(early * ARMOR_MID_GROWTH ** max(0, min(level, ARMOR_SECOND_BREAK) - ARMOR_FIRST_BREAK))
    return round(mid * ARMOR_END_GROWTH ** max(0, level - ARMOR_SECOND_BREAK))


def legacy_checkpoint_hp(current_hp, hull, armor, champion_hp):
    """Recover the old maximum for checkpoints saved before the maximum was recorded."""
    current_base = BASE_HP + hull_bonus(hull) + armor_bonus(armor) + champion_hp
    old_armor = _bonus(armor, ARMOR_MAX_LEVEL, ARMOR_FIRST_GAIN, ARMOR_GROWTH)
    return current_hp * (current_base - armor_bonus(armor) + old_armor) / current_base


def maximum_hp(hull, armor, hp_pct=0.0, flat=0.0, champion_hp=0.0):
    """Prozentboni additiv, danach einmal auf die gesamte flache Hülle."""
    return (BASE_HP + hull_bonus(hull) + armor_bonus(armor) + flat + champion_hp) * (1 + hp_pct)
