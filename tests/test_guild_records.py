from __future__ import annotations

import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest.mock import patch

import database.connection as database
from services.guild_records_service import GuildRecordsService


class GuildRecordsServiceTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.database_path = Path(self.temp_dir.name) / "test.sqlite3"
        self.path_patch = patch.object(database, "DATABASE_PATH", self.database_path)
        self.path_patch.start()
        database.initialize_database()
        self.service = GuildRecordsService()

    def tearDown(self):
        self.path_patch.stop()
        self.temp_dir.cleanup()

    def test_attendance_and_summary(self):
        self.assertTrue(self.service.add_attendance(1, 10, date(2027, 1, 2), 5, "Raid", 99).success)
        self.assertTrue(self.service.add_attendance(1, 10, date(2027, 1, 3), -1, "", 99).success)
        attendance, fees = self.service.get_summary(1, 10)
        self.assertEqual(attendance["points"], 4)
        self.assertEqual(attendance["records"], 2)
        self.assertEqual(fees["total"], 0)

    def test_fee_is_upserted_for_same_period(self):
        self.assertTrue(self.service.add_fee(1, 10, "2027-01", 15000, False, "", 99).success)
        self.assertTrue(self.service.add_fee(1, 10, "2027-01", 16000, True, "uhrazeno", 99).success)
        attendance, fees = self.service.get_summary(1, 10)
        self.assertEqual(fees["total"], 1)
        self.assertEqual(fees["paid"], 1)
        self.assertEqual(fees["debt"], 0)

    def test_vacation_is_active_today(self):
        self.assertTrue(self.service.add_vacation(1, 10, 3).success)
        vacation = self.service.get_active_vacation(1, 10)
        self.assertIsNotNone(vacation)
        self.assertGreaterEqual(vacation["ends_on"], date.today().isoformat())

    def test_invalid_values_are_rejected(self):
        self.assertFalse(self.service.add_attendance(1, 10, date.today(), 101, "", 99).success)
        self.assertFalse(self.service.add_fee(1, 10, "", 100, False, "", 99).success)
        self.assertFalse(self.service.add_vacation(1, 10, 0).success)


if __name__ == "__main__":
    unittest.main()
