from __future__ import annotations

import unittest

from services.game_guide_service import get_entry, search_entries


class GameGuideServiceTests(unittest.TestCase):
    def test_get_entry_ignores_case_and_diacritics(self):
        entry = get_entry("ŠERPY")
        self.assertIsNotNone(entry)
        self.assertEqual(entry.slug, "serpy")

    def test_search_finds_alias_and_detail_text(self):
        self.assertEqual(search_entries("obsidian")[0].slug, "obsidian")
        self.assertEqual(search_entries("Royal Switcher")[0].slug, "runy")

    def test_search_returns_empty_for_unknown_query(self):
        self.assertEqual(search_entries("neexistujici vec"), ())
        self.assertEqual(search_entries(""), ())

    def test_search_limit_is_respected(self):
        self.assertLessEqual(len(search_entries("level", limit=2)), 2)


if __name__ == "__main__":
    unittest.main()
