from __future__ import annotations

import os
import unittest
from unittest.mock import patch

from admin_web.server import csrf_for_session, make_session, valid_session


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


if __name__ == "__main__":
    unittest.main()
