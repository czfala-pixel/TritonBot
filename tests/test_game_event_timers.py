from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import database.connection as database
from services.game_event_schedule import WEEKLY_SCHEDULE
from services.game_event_timer_service import GameEventTimerConfig, GameEventTimerService
from cogs.game_event_timers import GameEventTimersCog


class GameEventTimerTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.database_path = Path(self.temp_dir.name) / "test.sqlite3"
        self.path_patch = patch.object(database, "DATABASE_PATH", self.database_path)
        self.path_patch.start()
        database.initialize_database()
        self.service = GameEventTimerService()

    def tearDown(self):
        self.path_patch.stop()
        self.temp_dir.cleanup()

    def test_schedule_contains_all_weekdays_and_expected_entries(self):
        self.assertEqual({event.weekday for event in WEEKLY_SCHEDULE}, set(range(7)))
        self.assertEqual(len(WEEKLY_SCHEDULE), 85)
        self.assertTrue(any(event.title == "Dvojnásobný drop z bossů" for event in WEEKLY_SCHEDULE))

    def test_save_and_disable_config(self):
        config = self.service.save_config(1, 123, 15, 7)
        self.assertEqual(config.channel_id, 123)
        self.assertTrue(config.enabled)
        self.assertTrue(self.service.disable(1))
        self.assertFalse(self.service.get_config(1).enabled)

    def test_delivery_is_deduplicated(self):
        event = WEEKLY_SCHEDULE[0]
        self.service.save_config(1, 123)
        self.assertTrue(self.service.claim_delivery(1, "2026-12-28", event, "before", 555))
        self.assertFalse(self.service.claim_delivery(1, "2026-12-28", event, "before", 556))
        self.assertEqual(
            self.service.get_delivery(1, "2026-12-28", event, "before")["message_id"],
            555,
        )

    def test_matching_phase(self):
        event = WEEKLY_SCHEDULE[0]
        config = GameEventTimerConfig(1, 123, True, 15, 7)
        self.assertEqual(GameEventTimersCog._matching_phase(event, event.start_minute, config), "start")
        self.assertEqual(
            GameEventTimersCog._matching_phase(event, event.start_minute - 15, config),
            "before",
        )
        self.assertIsNone(GameEventTimersCog._matching_phase(event, event.start_minute + 1, config))


if __name__ == "__main__":
    unittest.main()
