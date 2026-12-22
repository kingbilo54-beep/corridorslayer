"""The arena editor's purchase rules with a real, slot-bound point budget."""
from dataclasses import replace

from . import SkillService, load_catalog
from .arena_editor import ArenaBuildEditor


class LiveBuildEditor(ArenaBuildEditor):
    live = True

    def __init__(self, profile):
        self.catalog = load_catalog()
        self.service = SkillService(self.catalog)
        self.profile = profile
        self.empty = replace(profile, ranks=(), reset_receipts=())
        self.draft = dict(profile.ranks)
        self.budget = self.service.earned(profile.progress)
        self.tree = self.catalog.trees[0]
        self.selected = self.catalog.tree_skills(self.tree)[0].id
        self.scroll = 0
        self.confirm_reset = False
        self.message = ""

    def refresh(self, profile):
        self.profile = profile
        self.empty = replace(profile, ranks=(), reset_receipts=())
        self.budget = self.service.earned(profile.progress)

    def set_budget(self, budget):
        return False

    def reset(self):
        raise RuntimeError("Reset requires a confirmed, persisted wallet transaction")
