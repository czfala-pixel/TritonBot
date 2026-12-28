from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import database.connection as database
from services.welcome_service import WelcomeService


class WelcomeServiceTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.database_path = Path(self.temp_dir.name) / "test.sqlite3"
        self.path_patch = patch.object(database, "DATABASE_PATH", self.database_path)
        self.path_patch.start()
        database.initialize_database()
        self.service = WelcomeService()

    def tearDown(self):
        self.path_patch.stop()
        self.temp_dir.cleanup()

    def test_save_and_read_config(self):
        config = self.service.save_config(1, 10, 20, 30, "Vítej {member}!")
        self.assertTrue(config.enabled)
        self.assertEqual(config.channel_id, 10)
        self.assertEqual(config.rules_channel_id, 20)
        self.assertEqual(config.role_id, 30)
        self.assertEqual(self.service.get_config(1).message, "Vítej {member}!")

    def test_save_updates_existing_server_config_and_enables_it(self):
        self.service.save_config(1, 10, None, None, "Původní zpráva")
        self.service.disable(1)
        config = self.service.save_config(1, 11, 22, 33, "Nová zpráva")
        self.assertTrue(config.enabled)
        self.assertEqual(config.channel_id, 11)
        self.assertEqual(config.rules_channel_id, 22)

    def test_disable_is_idempotently_reported(self):
        self.assertFalse(self.service.disable(1))
        self.service.save_config(1, 10, None, None, "Vítej!")
        self.assertTrue(self.service.disable(1))
        self.assertFalse(self.service.get_config(1).enabled)

    def test_message_must_have_valid_length(self):
        with self.assertRaises(ValueError):
            self.service.save_config(1, 10, None, None, " ")
        with self.assertRaises(ValueError):
            self.service.save_config(1, 10, None, None, "x" * 1001)


if __name__ == "__main__":
    unittest.main()
