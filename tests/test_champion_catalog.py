import unittest
from champion_catalog import catalog, production_ids, preview_entries
from champion_assets import load_sheets


class ChampionCatalogTests(unittest.TestCase):
    def test_six_identities_and_production_boundary(self):
        entries = catalog()
        self.assertEqual(len(entries), 6)
        self.assertEqual(production_ids(), {"ingenieur", "lyra", "nova", "kuroi", "lunara", "solaris"})
        self.assertEqual(sum(e["playable"] for e in preview_entries()), 6)
        for key, entry in entries.items():
            self.assertTrue(set(entry["sequences"]) <= load_sheets(key).keys())
            if entry["balance"] == "pending":
                self.assertNotIn("rarity", entry)
                self.assertNotIn("stats", entry)
