from __future__ import annotations

import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

import database.connection as database
from services.game_event_schedule import WEEKLY_SCHEDULE, get_upcoming_events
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

    def test_user_event_preferences_filter_subscribers(self):
        title = WEEKLY_SCHEDULE[0].title
        self.service.set_preference(1, 42, title, True)
        self.service.set_preference(1, 43, title, False)
        self.service.set_preference(1, 42, "Jiný event", True)

        self.assertEqual(self.service.get_subscriber_ids(1, title), [42])
        self.assertEqual(
            set(self.service.get_user_preferences(1, 42)),
            {"Jiný event", title},
        )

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
        self.assertEqual(
            GameEventTimersCog._matching_phase(
                event, event.start_minute, config, current_weekday=event.weekday
            ),
            "start",
        )
        self.assertEqual(
            GameEventTimersCog._matching_phase(
                event,
                event.start_minute - 15,
                config,
                current_weekday=event.weekday,
            ),
            "before",
        )
        self.assertIsNone(
            GameEventTimersCog._matching_phase(
                event,
                event.start_minute + 1,
                config,
                current_weekday=event.weekday,
            )
        )

    def test_matching_phase_ignores_event_from_another_weekday(self):
        event = WEEKLY_SCHEDULE[0]
        config = GameEventTimerConfig(1, 123, True, 15, 7)

        self.assertIsNone(
            GameEventTimersCog._matching_phase(
                event,
                event.start_minute,
                config,
                current_weekday=(event.weekday + 1) % 7,
            )
        )

    def test_upcoming_events_continue_to_following_days(self):
        now = datetime(2026, 12, 28, 23, 59)  # pondělí, po posledním eventu dne
        events = get_upcoming_events(now, limit=3)
        self.assertEqual(len(events), 3)
        self.assertTrue(all(event.weekday == 1 for event in events))
        self.assertEqual(events[0].start_time, "09:30")

    def test_upcoming_events_include_event_at_current_minute(self):
        event = next(event for event in WEEKLY_SCHEDULE if event.weekday == 0)
        now = datetime(2026, 12, 28, event.start_minute // 60, event.start_minute % 60)
        self.assertEqual(get_upcoming_events(now, limit=1)[0], event)

    def test_upcoming_events_reject_non_positive_limit(self):
        self.assertEqual(get_upcoming_events(datetime.now(), limit=0), ())


if __name__ == "__main__":
    unittest.main()
