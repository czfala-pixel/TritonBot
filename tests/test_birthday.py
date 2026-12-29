from __future__ import annotations

import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

import database.connection as database
from cogs.birthday import BIRTHDAY_TIMEZONE
from services.birthday_service import BirthdayService


class BirthdayServiceTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.database_path = Path(self.temp_dir.name) / "test.sqlite3"
        self.path_patch = patch.object(database, "DATABASE_PATH", self.database_path)
        self.path_patch.start()
        database.initialize_database()
        self.service = BirthdayService()

    def tearDown(self):
        self.path_patch.stop()
        self.temp_dir.cleanup()

    def test_set_and_update_birthday(self):
        first = self.service.set_birthday(1, 42, 5, 17)
        self.assertEqual((first.month, first.day), (5, 17))

        updated = self.service.set_birthday(1, 42, 8, 2)
        self.assertEqual(self.service.get_birthdays(1, 8, 2)[0], updated)
        self.assertEqual(self.service.get_birthdays(1, 5, 17), [])

    def test_invalid_calendar_day_is_rejected(self):
        with self.assertRaises(ValueError):
            self.service.set_birthday(1, 42, 2, 30)

    def test_remove_birthday_is_idempotent(self):
        self.service.set_birthday(1, 42, 5, 17)
        self.assertTrue(self.service.remove_birthday(1, 42))
        self.assertFalse(self.service.remove_birthday(1, 42))

    def test_channel_and_delivery_are_persistent_and_deduplicated(self):
        config = self.service.set_channel(1, 123)
        self.assertEqual(config.channel_id, 123)
        self.assertEqual(self.service.get_config(1), config)

        self.assertTrue(self.service.claim_delivery(1, "2026-12-29", 555))
        self.assertFalse(self.service.claim_delivery(1, "2026-12-29", 556))
        self.assertEqual(self.service.get_delivery(1, "2026-12-29")["message_id"], 555)

    def test_manual_delivery_is_queued_only_for_enabled_channels(self):
        self.assertFalse(self.service.queue_manual_delivery(1, "2026-12-29"))
        self.service.set_channel(1, 123)
        self.assertTrue(self.service.queue_manual_delivery(1, "2026-12-29"))
        requests = self.service.get_pending_manual_deliveries()
        self.assertEqual(len(requests), 1)
        self.service.complete_manual_delivery(requests[0]["id"])
        self.assertEqual(self.service.get_pending_manual_deliveries(), [])

    def test_delivery_date_uses_the_local_czech_date(self):
        now = datetime(2026, 12, 29, 23, 30, tzinfo=BIRTHDAY_TIMEZONE)
        self.assertEqual(self.service.delivery_date(now), "2026-12-29")


if __name__ == "__main__":
    unittest.main()
