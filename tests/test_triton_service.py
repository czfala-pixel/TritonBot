from __future__ import annotations

import json
import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

import database.connection as database
from services import triton_service
from services.triton_service import TritonSyncService


class FakeResponse:
    def __init__(self, payload):
        self.payload = json.dumps(payload).encode("utf-8")

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self):
        return self.payload


class TritonSyncServiceTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.database_path = Path(self.temp_dir.name) / "test.sqlite3"
        self.path_patch = patch.object(database, "DATABASE_PATH", self.database_path)
        self.path_patch.start()
        database.initialize_database()
        self.service = TritonSyncService()

    def tearDown(self):
        self.path_patch.stop()
        self.temp_dir.cleanup()

    def test_link_member_is_stored_per_guild(self):
        success, _ = self.service.link_member(1, 10, "Karel")
        self.assertTrue(success)
        self.assertEqual(self.service.get_linked_name(1, 10), "Karel")
        self.assertIsNone(self.service.get_linked_name(2, 10))

    @patch.object(triton_service, "urlopen")
    def test_going_writes_medium_to_correct_weekday(self, urlopen):
        urlopen.side_effect = [
            FakeResponse({"Karel": {"dny": [0, 0, 0, 0, 0, 0, 0], "zaplaceno": False}}),
            FakeResponse({"ok": True}),
        ]
        self.service.link_member(1, 10, "Karel")

        success, message = self.service.sync_event_response(
            1, 10, "2027-01-06T19:00:00+01:00", "going"
        )

        self.assertTrue(success)
        self.assertIn("Střední", message)
        put_request = urlopen.call_args_list[1].args[0]
        payload = json.loads(put_request.data.decode("utf-8"))
        self.assertEqual(payload["Karel"]["dny"], [0, 0, 2, 0, 0, 0, 0])
        self.assertIn("2027-01-04.json", put_request.full_url)

    @patch.object(triton_service, "urlopen")
    def test_not_going_clears_existing_attendance(self, urlopen):
        urlopen.side_effect = [
            FakeResponse({"Karel": {"dny": [2, 2, 2, 0, 0, 0, 0], "zaplaceno": True}}),
            FakeResponse({"ok": True}),
        ]
        self.service.link_member(1, 10, "Karel")

        success, _ = self.service.sync_event_response(
            1, 10, datetime(2027, 1, 5, 19, 0), "not_going"
        )

        self.assertTrue(success)
        put_request = urlopen.call_args_list[1].args[0]
        payload = json.loads(put_request.data.decode("utf-8"))
        self.assertEqual(payload["Karel"]["dny"], [2, 0, 2, 0, 0, 0, 0])

    def test_unlinked_member_is_not_synced(self):
        success, message = self.service.sync_event_response(
            1, 10, "2027-01-06T19:00:00+01:00", "going"
        )
        self.assertFalse(success)
        self.assertIn("triton-propojit", message)


if __name__ == "__main__":
    unittest.main()
