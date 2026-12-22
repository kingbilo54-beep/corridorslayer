"""Exhaustive per-tree reachability and exact budget-limited profile counts."""
from __future__ import annotations

from collections import Counter, deque
from dataclasses import dataclass

from .service import SkillService


@dataclass(frozen=True)
class TreeVerification:
    tree: str
    states: int
    max_sp: int
    earliest_capstone_sp: int | None
    all_ranks_reachable: bool


@dataclass(frozen=True)
class CatalogVerification:
    trees: tuple[TreeVerification, ...]
    # Number of distinct profiles at each total SP, capped at the profile budget.
    profiles_by_sp: tuple[int, ...]

    @property
    def profile_count(self):
        return sum(self.profiles_by_sp)


def _tree_states(service, tree):
    skills = service.catalog.tree_skills(tree)
    initial = (0,) * len(skills)
    seen, queue = {initial}, deque([initial])
    totals = Counter()
    earliest = None
    capstone_index = next(i for i, skill in enumerate(skills) if skill.capstone)
    while queue:
        state = queue.popleft()
        ranks = {skill.id: rank for skill, rank in zip(skills, state) if rank}
        spent = service._spent(ranks, tree)
        totals[spent] += 1
        if state[capstone_index]:
            earliest = spent if earliest is None else min(earliest, spent)
        for index, skill in enumerate(skills):
            if state[index] >= skill.max_rank or service._gate(skill, ranks):
                continue
            next_state = state[:index] + (state[index] + 1,) + state[index + 1:]
            if next_state not in seen:
                seen.add(next_state)
                queue.append(next_state)
    maximum = tuple(skill.max_rank for skill in skills)
    result = TreeVerification(tree, len(seen), max(totals), earliest, maximum in seen)
    return result, totals


def verify_catalog(catalog):
    """Enumerate each independent tree. Combine counts exactly up to the profile cap."""
    service = SkillService(catalog)
    cap = catalog.awards.max_sp
    counts = [0] * (cap + 1)
    counts[0] = 1
    trees = []
    for tree in catalog.trees:
        result, costs = _tree_states(service, tree)
        trees.append(result)
        combined = [0] * (cap + 1)
        for prior, count in enumerate(counts):
            if count:
                for local_sp, local_count in costs.items():
                    if prior + local_sp <= cap:
                        combined[prior + local_sp] += count * local_count
        counts = combined
    return CatalogVerification(tuple(trees), tuple(counts))

