from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import database.connection as database
from deploy.health_check import check_database, run_checks


class HealthCheckTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.path_patch = patch.object(database, "DATABASE_PATH", Path(self.temp_dir.name) / "test.sqlite3")
        self.path_patch.start()
        database.initialize_database()

    def tearDown(self):
        self.path_patch.stop()
        self.temp_dir.cleanup()

    def test_health_check_passes_with_valid_configuration_and_database(self):
        with patch.dict(os.environ, {"DISCORD_TOKEN": "test-token"}, clear=False):
            checks = run_checks()
        self.assertTrue(checks["configuration"]["ok"])
        self.assertTrue(checks["database"]["ok"])
        self.assertTrue(checks["imports"]["ok"])

    def test_health_check_rejects_placeholder_token(self):
        with patch.dict(os.environ, {"DISCORD_TOKEN": "put_your_bot_token"}, clear=False):
            checks = run_checks()
        self.assertFalse(checks["configuration"]["ok"])

    def test_health_check_does_not_create_missing_database(self):
        missing_path = Path(self.temp_dir.name) / "missing.sqlite3"
        with patch.object(database, "DATABASE_PATH", missing_path):
            ok, message = check_database()

        self.assertFalse(ok)
        self.assertIn("neexistuje", message)
        self.assertFalse(missing_path.exists())


if __name__ == "__main__":
    unittest.main()
