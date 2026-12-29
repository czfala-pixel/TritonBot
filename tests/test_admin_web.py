from __future__ import annotations

import os
import io
import json
import unittest
from unittest.mock import patch

from admin_web.server import (
    LOGIN_MAX_ATTEMPTS,
    AdminHandler,
    _LOGIN_ATTEMPTS,
    _login_allowed,
    _record_login_failure,
    csrf_for_session,
    json_bytes,
    make_session,
    valid_session,
)


class AdminWebSessionTests(unittest.TestCase):
    def test_session_round_trip(self):
        with patch.dict(os.environ, {"WEB_SESSION_SECRET": "a-secure-test-secret-with-24-chars"}, clear=False):
            value = make_session()
            self.assertTrue(valid_session(value))
            self.assertFalse(valid_session(value + "x"))

    def test_missing_or_short_secret_is_rejected(self):
        with patch.dict(os.environ, {"WEB_SESSION_SECRET": "short"}, clear=False):
            with self.assertRaises(RuntimeError):
                make_session()

    def test_csrf_token_is_session_bound(self):
        with patch.dict(os.environ, {"WEB_SESSION_SECRET": "a-secure-test-secret-with-24-chars"}, clear=False):
            value = make_session()
            token = csrf_for_session(value)
            self.assertIsNotNone(token)
            self.assertNotEqual(token, csrf_for_session(value + "x"))
            self.assertIsNone(csrf_for_session(None))

    def test_discord_ids_are_serialized_as_exact_strings(self):
        payload = json.loads(json_bytes({"guild_id": 9007199254740993}))
        self.assertEqual(payload["guild_id"], "9007199254740993")

    def test_read_json_rejects_non_positive_content_length(self):
        for length in ("0", "-1"):
            handler = object.__new__(AdminHandler)
            handler.headers = {"Content-Length": length}
            handler.rfile = io.BytesIO(b"")
            with self.subTest(length=length), self.assertRaises(ValueError):
                handler.read_json()

    def test_login_failure_limit_is_enforced(self):
        key = "unit-test-login-limit"
        _LOGIN_ATTEMPTS.pop(key, None)
        try:
            for _ in range(LOGIN_MAX_ATTEMPTS):
                self.assertTrue(_login_allowed(key))
                self.assertTrue(_record_login_failure(key))
            self.assertFalse(_login_allowed(key))
            self.assertFalse(_record_login_failure(key))
        finally:
            _LOGIN_ATTEMPTS.pop(key, None)


if __name__ == "__main__":
    unittest.main()
