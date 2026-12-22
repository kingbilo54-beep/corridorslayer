"""Validated, data-only Skilltree v2 catalog."""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType
from typing import Mapping


def integer(value, minimum=0):
    return type(value) is int and value >= minimum


@dataclass(frozen=True)
class Requirement:
    skill: str
    rank: int


@dataclass(frozen=True)
class Skill:
    id: str
    name: str
    tree: str
    path: str
    tier: int
    costs: tuple[int, ...]
    min_tree_sp: int
    requires_all: tuple[Requirement, ...]
    requires_any: tuple[Requirement, ...]
    capstone: bool
    concept: Mapping[str, str]

    @property
    def max_rank(self):
        return len(self.costs)


@dataclass(frozen=True)
class Awards:
    levels: frozenset[int]
    sectors: frozenset[int]
    sector_sp: int
    bosses: frozenset[tuple[int, int]]
    boss_sp: int
    ng_grades: frozenset[int]
    ng_sp: int
    max_sp: int


@dataclass(frozen=True)
class ResetCost:
    base_cores: int
    cores_per_invested_sp: int


@dataclass(frozen=True)
class Catalog:
    version: int
    trees: tuple[str, ...]
    skills: Mapping[str, Skill]
    awards: Awards
    reset: ResetCost

    def tree_skills(self, tree):
        if tree not in self.trees:
            raise ValueError("Unknown tree")
        return tuple(skill for skill in self.skills.values() if skill.tree == tree)


def _requirement(raw):
    if not isinstance(raw, dict) or not isinstance(raw.get("id"), str) or not integer(raw.get("rank"), 1):
        raise ValueError("Invalid skill requirement")
    return Requirement(raw["id"], raw["rank"])


def load_catalog(path=None):
    """Load catalog data only. It never imports or activates combat modifiers."""
    path = Path(path) if path is not None else Path(__file__).with_name("catalog.json")
    raw = json.loads(path.read_text(encoding="utf-8-sig"))
    if raw.get("schema_version") != 2:
        raise ValueError("Unsupported catalog version")
    trees = tuple(raw["trees"])
    if len(trees) != 6 or len(set(trees)) != 6:
        raise ValueError("Expected six distinct trees")
    skills = {}
    for item in raw["skills"]:
        sid = item["id"]
        costs = tuple(item["costs"])
        if (not isinstance(sid, str) or not sid or sid in skills
                or item["tree"] not in trees or not costs
                or not all(integer(c, 1) for c in costs)
                or not integer(item["min_tree_sp"]) or not integer(item["tier"], 1)
                or type(item["capstone"]) is not bool):
            raise ValueError("Invalid skill: " + str(sid))
        skills[sid] = Skill(sid, item["name"], item["tree"], item["path"], item["tier"],
                           costs, item["min_tree_sp"],
                           tuple(map(_requirement, item["requires_all"])),
                           tuple(map(_requirement, item["requires_any"])),
                           item["capstone"], MappingProxyType(dict(item["concept"])))
    if len(skills) != 60 or sum(s.max_rank for s in skills.values()) != 114:
        raise ValueError("Unexpected skill or rank count")
    for tree in trees:
        members = [s for s in skills.values() if s.tree == tree]
        if (len(members) != 10 or sum(sum(s.costs) for s in members) != 36
                or sum(s.capstone for s in members) != 1):
            raise ValueError("Invalid tree budget: " + tree)
        for skill in members:
            for req in skill.requires_all + skill.requires_any:
                target = skills.get(req.skill)
                if (target is None or target.tree != tree or req.rank > target.max_rank
                        or req.skill == skill.id):
                    raise ValueError("Invalid prerequisite for " + skill.id)
    a = raw["awards"]
    awards = Awards(frozenset(a["levels"]), frozenset(a["sectors"]), a["sector_sp"],
                    frozenset(tuple(x) for x in a["bosses"]), a["boss_sp"],
                    frozenset(a["ng_grades"]), a["ng_sp"], a["max_sp"])
    if (len(awards.levels) != 30 or not all(integer(x, 1) and x <= 60 for x in awards.levels)
            or awards.sectors != frozenset(range(1, 16))
            or len(awards.bosses) != 6
            or not all(len(x) == 2 and integer(x[0], 1) and x[0] <= 15
                       and x[1] in (5, 10, 15) for x in awards.bosses)
            or awards.ng_grades != frozenset((1, 2, 3))
            or (awards.sector_sp, awards.boss_sp, awards.ng_sp, awards.max_sp) != (2, 3, 4, 90)
            or len(awards.levels) + len(awards.sectors)*awards.sector_sp
               + len(awards.bosses)*awards.boss_sp + len(awards.ng_grades)*awards.ng_sp != awards.max_sp):
        raise ValueError("Invalid award policy")
    reset = ResetCost(**raw["reset"])
    if not integer(reset.base_cores, 1) or not integer(reset.cores_per_invested_sp):
        raise ValueError("Invalid reset policy")
    return Catalog(2, trees, MappingProxyType(skills), awards, reset)

