from __future__ import annotations

import hashlib
import hmac
import json
import os
import secrets
import sqlite3
import sys
import threading
import time
from datetime import datetime
from http import HTTPStatus
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse
from zoneinfo import ZoneInfo

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")
STATIC_INDEX = Path(__file__).resolve().parent / "static" / "index.html"

sys.path.insert(0, str(ROOT))
from database.connection import DATABASE_PATH, get_connection, initialize_database  # noqa: E402
from deploy.backup_sqlite import backup  # noqa: E402
from services.birthday_service import BirthdayService  # noqa: E402
from services.event_service import EventService  # noqa: E402
from services.game_event_timer_service import GameEventTimerService  # noqa: E402

COOKIE_NAME = "tritonbot_admin"
CSRF_HEADER = "X-CSRF-Token"
SESSION_TTL = 8 * 60 * 60
MAX_BODY_BYTES = 64 * 1024
LOGIN_WINDOW_SECONDS = 15 * 60
LOGIN_MAX_ATTEMPTS = 8
_LOGIN_ATTEMPTS: dict[str, list[float]] = {}
_LOGIN_LOCK = threading.Lock()


def session_secret() -> bytes:
    value = os.getenv("WEB_SESSION_SECRET", "")
    if len(value) < 24:
        raise RuntimeError("WEB_SESSION_SECRET musí mít alespoň 24 znaků.")
    return value.encode("utf-8")


def make_session() -> str:
    payload = f"{int(time.time())}.{secrets.token_urlsafe(18)}"
    signature = hmac.new(session_secret(), payload.encode(), hashlib.sha256).hexdigest()
    return f"{payload}.{signature}"


def _session_payload(value: str | None) -> tuple[str, int] | None:
    if not value:
        return None
    parts = value.split(".", 2)
    if len(parts) != 3:
        return None
    payload, timestamp_text, signature = ".".join(parts[:2]), parts[0], parts[2]
    try:
        timestamp = int(timestamp_text)
    except ValueError:
        return None
    if timestamp + SESSION_TTL < int(time.time()):
        return None
    expected = hmac.new(session_secret(), payload.encode(), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(signature, expected):
        return None
    return payload, timestamp


def valid_session(value: str | None) -> bool:
    if len(os.getenv("WEB_SESSION_SECRET", "")) < 24:
        return False
    try:
        return _session_payload(value) is not None
    except RuntimeError:
        return False


def csrf_for_session(value: str | None) -> str | None:
    if not valid_session(value):
        return None
    payload, _ = _session_payload(value)  # type: ignore[misc]
    return hmac.new(session_secret(), f"csrf:{payload}".encode(), hashlib.sha256).hexdigest()


def row_dict(row: sqlite3.Row) -> dict:
    return {key: row[key] for key in row.keys()}


_DISCORD_ID_KEYS = {
    "guild_id",
    "channel_id",
    "message_id",
    "user_id",
    "created_by",
    "target_role_id",
    "discord_user_id",
    "role_id",
    "rules_channel_id",
}


def _json_safe(value: object) -> object:
    if isinstance(value, dict):
        return {
            key: str(item)
            if key in _DISCORD_ID_KEYS and item is not None
            else _json_safe(item)
            for key, item in value.items()
        }
    if isinstance(value, (list, tuple)):
        return [_json_safe(item) for item in value]
    return value


def json_bytes(value: object) -> bytes:
    return json.dumps(_json_safe(value), ensure_ascii=False).encode("utf-8")


def _client_key(handler: BaseHTTPRequestHandler) -> str:
    return handler.client_address[0] if handler.client_address else "unknown"


def _login_allowed(key: str) -> bool:
    now = time.time()
    with _LOGIN_LOCK:
        for candidate, stamps in list(_LOGIN_ATTEMPTS.items()):
            active = [stamp for stamp in stamps if stamp > now - LOGIN_WINDOW_SECONDS]
            if active:
                _LOGIN_ATTEMPTS[candidate] = active
            else:
                _LOGIN_ATTEMPTS.pop(candidate, None)
        attempts = [stamp for stamp in _LOGIN_ATTEMPTS.get(key, []) if stamp > now - LOGIN_WINDOW_SECONDS]
        _LOGIN_ATTEMPTS[key] = attempts
        return len(attempts) < LOGIN_MAX_ATTEMPTS


def _record_login_failure(key: str) -> bool:
    with _LOGIN_LOCK:
        now = time.time()
        attempts = [
            stamp
            for stamp in _LOGIN_ATTEMPTS.get(key, [])
            if stamp > now - LOGIN_WINDOW_SECONDS
        ]
        if len(attempts) >= LOGIN_MAX_ATTEMPTS:
            _LOGIN_ATTEMPTS[key] = attempts
            return False
        attempts.append(now)
        _LOGIN_ATTEMPTS[key] = attempts
        return True


class AdminHandler(BaseHTTPRequestHandler):
    server_version = "TritonBotAdmin/2.0"

    def log_message(self, format: str, *args) -> None:
        print(f"[admin] {self.address_string()} - {format % args}")

    def _security_headers(self) -> None:
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Content-Security-Policy", "default-src 'self'; style-src 'self' 'unsafe-inline'; script-src 'self' 'unsafe-inline'; connect-src 'self'; frame-ancestors 'none'")

    def send_json(self, value: object, status: int = HTTPStatus.OK, headers: dict[str, str] | None = None) -> None:
        body = json_bytes(value)
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self._security_headers()
        self.send_header("Content-Length", str(len(body)))
        for key, item in (headers or {}).items():
            self.send_header(key, item)
        self.end_headers()
        self.wfile.write(body)

    def send_error_json(self, status: int, message: str) -> None:
        self.send_json({"detail": message}, status)

    def read_json(self) -> dict:
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError as exc:
            raise ValueError("Neplatná velikost požadavku.") from exc
        if length <= 0:
            raise ValueError("Požadavek neobsahuje JSON tělo.")
        if length > MAX_BODY_BYTES:
            raise ValueError("Požadavek je příliš velký.")
        try:
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ValueError("Neplatné JSON tělo požadavku.") from exc
        if not isinstance(payload, dict):
            raise ValueError("JSON tělo musí být objekt.")
        return payload

    def _cookie_value(self, name: str) -> str | None:
        cookies = SimpleCookie(self.headers.get("Cookie", ""))
        return cookies.get(name).value if cookies.get(name) else None

    def authenticated(self) -> bool:
        return valid_session(self._cookie_value(COOKIE_NAME))

    def require_auth(self) -> bool:
        if not self.authenticated():
            self.send_error_json(HTTPStatus.UNAUTHORIZED, "Přihlášení je vyžadováno.")
            return False
        return True

    def require_csrf(self) -> bool:
        session = self._cookie_value(COOKIE_NAME)
        expected = csrf_for_session(session)
        supplied = self.headers.get(CSRF_HEADER, "")
        if not expected or not hmac.compare_digest(supplied, expected):
            self.send_error_json(HTTPStatus.FORBIDDEN, "Chybí nebo není platný CSRF token.")
            return False
        return True

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path == "/":
            body = STATIC_INDEX.read_bytes()
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self._security_headers()
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if parsed.path == "/api/session":
            session = self._cookie_value(COOKIE_NAME)
            self.send_json({"authenticated": valid_session(session), "csrf_token": csrf_for_session(session)})
            return
        if not parsed.path.startswith("/api/") or not self.require_auth():
            return
        try:
            if parsed.path == "/api/summary":
                self.summary()
            elif parsed.path == "/api/events":
                self.events(parse_qs(parsed.query))
            elif parsed.path.startswith("/api/events/"):
                self.event_detail(int(parsed.path.rsplit("/", 1)[1]))
            elif parsed.path == "/api/timers":
                self.timers()
            elif parsed.path == "/api/birthdays":
                self.birthdays(parse_qs(parsed.query))
            elif parsed.path == "/api/birthday-configs":
                self.birthday_configs()
            elif parsed.path == "/api/health":
                self.health()
            else:
                self.send_error_json(HTTPStatus.NOT_FOUND, "Endpoint neexistuje.")
        except (ValueError, KeyError) as exc:
            self.send_error_json(HTTPStatus.BAD_REQUEST, str(exc))
        except Exception as exc:
            self.send_error_json(HTTPStatus.INTERNAL_SERVER_ERROR, f"Interní chyba: {type(exc).__name__}")

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        try:
            if parsed.path == "/api/login":
                if not _login_allowed(_client_key(self)):
                    self.send_error_json(HTTPStatus.TOO_MANY_REQUESTS, "Příliš mnoho pokusů. Zkus to znovu později.")
                    return
                payload = self.read_json()
                expected_user = os.getenv("ADMIN_USERNAME", "admin")
                expected_password = os.getenv("ADMIN_PASSWORD", "")
                valid = bool(expected_password) and hmac.compare_digest(str(payload.get("username", "")), expected_user) and hmac.compare_digest(str(payload.get("password", "")), expected_password)
                if not valid:
                    if not _record_login_failure(_client_key(self)):
                        self.send_error_json(HTTPStatus.TOO_MANY_REQUESTS, "Příliš mnoho pokusů. Zkus to znovu později.")
                        return
                    self.send_error_json(HTTPStatus.UNAUTHORIZED, "Neplatné přihlašovací údaje.")
                    return
                session = make_session()
                secure = "; Secure" if os.getenv("WEB_COOKIE_SECURE", "0").lower() in {"1", "true", "yes"} else ""
                cookie = f"{COOKIE_NAME}={session}; Max-Age={SESSION_TTL}; HttpOnly; SameSite=Lax; Path=/{secure}"
                self.send_json({"authenticated": True, "csrf_token": csrf_for_session(session)}, headers={"Set-Cookie": cookie})
                return
            if parsed.path == "/api/logout":
                if not self.require_auth() or not self.require_csrf():
                    return
                self.send_json({"authenticated": False}, headers={"Set-Cookie": f"{COOKIE_NAME}=; Max-Age=0; HttpOnly; SameSite=Lax; Path=/"})
                return
            if not self.require_auth() or not self.require_csrf():
                return
            if parsed.path.startswith("/api/events/") and parsed.path.endswith("/cancel"):
                event_id = int(parsed.path.split("/")[-2])
                result = EventService().cancel_event(event_id)
                if not result.success:
                    self.send_error_json(HTTPStatus.BAD_REQUEST, result.message)
                else:
                    self.send_json({"success": True, "message": result.message})
            elif parsed.path == "/api/backup":
                destination = backup(DATABASE_PATH, ROOT / "backups")
                self.send_json({"path": str(destination), "message": "Záloha byla vytvořena a ověřena."})
            elif parsed.path.startswith("/api/timers/") and parsed.path.endswith("/disable"):
                guild_id = int(parsed.path.split("/")[-2])
                self.send_json({"disabled": GameEventTimerService().disable(guild_id)})
            elif parsed.path.startswith("/api/timers/") and parsed.path.endswith("/configure"):
                guild_id = int(parsed.path.split("/")[-2])
                payload = self.read_json()
                config = GameEventTimerService().save_config(
                    guild_id=guild_id,
                    channel_id=int(payload["channel_id"]),
                    notify_before_minutes=int(payload.get("notify_before_minutes", 15)),
                    cleanup_after_days=int(payload.get("cleanup_after_days", 7)),
                )
                self.send_json({
                    "guild_id": config.guild_id,
                    "channel_id": config.channel_id,
                    "enabled": config.enabled,
                    "notify_before_minutes": config.notify_before_minutes,
                    "cleanup_after_days": config.cleanup_after_days,
                })
            elif parsed.path.startswith("/api/birthday-configs/") and parsed.path.endswith("/configure"):
                guild_id = int(parsed.path.split("/")[-2])
                payload = self.read_json()
                config = BirthdayService().set_channel(guild_id, int(payload["channel_id"]))
                self.send_json({
                    "guild_id": config.guild_id,
                    "channel_id": config.channel_id,
                    "enabled": config.enabled,
                })
            elif parsed.path.startswith("/api/birthday-configs/") and parsed.path.endswith("/disable"):
                guild_id = int(parsed.path.split("/")[-2])
                self.send_json({"disabled": BirthdayService().disable_channel(guild_id)})
            elif parsed.path == "/api/birthdays/send-today":
                payload = self.read_json()
                value = str(payload.get("guild_id", "")).strip()
                guild_id = int(value) if value else None
                service = BirthdayService()
                date_text = datetime.now(ZoneInfo("Europe/Prague")).date().isoformat()
                configs = service.get_enabled_configs()
                if guild_id is not None:
                    configs = [config for config in configs if config.guild_id == guild_id]
                queued = sum(
                    service.queue_manual_delivery(config.guild_id, date_text)
                    for config in configs
                )
                self.send_json({
                    "queued": queued,
                    "message": (
                        "Požadavek byl předán botovi; přání se odešle během následující minuty."
                        if queued else "Pro zadaný server není nastavený aktivní narozeninový kanál."
                    ),
                })
            elif parsed.path.startswith("/api/birthdays/") and parsed.path.endswith("/update"):
                parts = parsed.path.strip("/").split("/")
                guild_id, user_id = int(parts[-3]), int(parts[-2])
                payload = self.read_json()
                record = BirthdayService().set_birthday(
                    guild_id=guild_id,
                    user_id=user_id,
                    month=int(payload["month"]),
                    day=int(payload["day"]),
                    username=str(payload.get("username", "")).strip() or None,
                )
                self.send_json({
                    "guild_id": record.guild_id,
                    "user_id": record.user_id,
                    "username": record.username,
                    "month": record.month,
                    "day": record.day,
                })
            elif parsed.path.startswith("/api/events/") and parsed.path.endswith("/finish"):
                event_id = int(parsed.path.split("/")[-2])
                result = EventService().set_status(event_id, "finished")
                if not result.success:
                    self.send_error_json(HTTPStatus.BAD_REQUEST, result.message)
                else:
                    self.send_json({"success": True, "message": "Akce byla ukončena."})
            else:
                self.send_error_json(HTTPStatus.NOT_FOUND, "Endpoint neexistuje.")
        except (ValueError, KeyError, json.JSONDecodeError) as exc:
            self.send_error_json(HTTPStatus.BAD_REQUEST, str(exc))
        except Exception as exc:
            self.send_error_json(HTTPStatus.INTERNAL_SERVER_ERROR, f"Interní chyba: {type(exc).__name__}")

    def do_DELETE(self) -> None:
        if not self.require_auth() or not self.require_csrf():
            return
        try:
            parts = urlparse(self.path).path.strip("/").split("/")
            if len(parts) == 3 and parts[:2] == ["api", "events"]:
                event_id = int(parts[2])
                result = EventService().delete_event(event_id)
                if not result.success:
                    self.send_error_json(HTTPStatus.NOT_FOUND, result.message)
                else:
                    self.send_json({"success": True, "message": result.message})
            elif len(parts) == 4 and parts[:2] == ["api", "birthdays"]:
                guild_id, user_id = int(parts[2]), int(parts[3])
                removed = BirthdayService().remove_birthday(guild_id, user_id)
                if not removed:
                    self.send_error_json(HTTPStatus.NOT_FOUND, "Narozeniny neexistují.")
                else:
                    self.send_json({"success": True, "message": "Narozeniny byly odstraněny."})
            else:
                self.send_error_json(HTTPStatus.NOT_FOUND, "Endpoint neexistuje.")
        except ValueError as exc:
            self.send_error_json(HTTPStatus.BAD_REQUEST, str(exc))

    def summary(self) -> None:
        connection = get_connection()
        try:
            result = {
                "active_events": connection.execute("SELECT COUNT(*) FROM events WHERE status = 'active'").fetchone()[0],
                "participants": connection.execute("SELECT COUNT(*) FROM event_participants").fetchone()[0],
                "timer_configs": connection.execute("SELECT COUNT(*) FROM game_event_timer_configs WHERE enabled = 1").fetchone()[0],
                "delivery_records": connection.execute("SELECT COUNT(*) FROM game_event_timer_deliveries").fetchone()[0],
                "birthday_users": connection.execute("SELECT COUNT(*) FROM birthdays").fetchone()[0],
                "birthday_channels": connection.execute("SELECT COUNT(*) FROM birthday_configs WHERE enabled = 1").fetchone()[0],
            }
        finally:
            connection.close()
        self.send_json(result)

    def events(self, query: dict[str, list[str]]) -> None:
        status_filter = query.get("status_filter", [""])[0]
        sql = """SELECT e.id, e.guild_id, e.channel_id, e.message_id, e.title, e.starts_at,
                  e.capacity, e.created_by, e.target_role_id, e.status, e.created_at,
                  (SELECT COUNT(*) FROM event_participants p WHERE p.event_id=e.id AND p.response='going') AS going_count
                  FROM events e WHERE 1=1"""
        params: list = []
        if status_filter:
            sql += " AND e.status = ?"
            params.append(status_filter)
        sql += " ORDER BY e.starts_at ASC, e.id ASC"
        connection = get_connection()
        try:
            self.send_json([row_dict(row) for row in connection.execute(sql, params).fetchall()])
        finally:
            connection.close()

    def event_detail(self, event_id: int) -> None:
        service = EventService()
        event = service.get_event(event_id)
        if event is None:
            self.send_error_json(HTTPStatus.NOT_FOUND, "Akce neexistuje.")
            return
        self.send_json({"event": row_dict(event), "participants": [row_dict(row) for row in service.get_event_participants(event_id)]})

    def timers(self) -> None:
        connection = get_connection()
        try:
            rows = connection.execute("SELECT guild_id, channel_id, enabled, notify_before_minutes, cleanup_after_days, updated_at FROM game_event_timer_configs ORDER BY guild_id").fetchall()
            self.send_json([row_dict(row) for row in rows])
        finally:
            connection.close()

    def birthdays(self, query: dict[str, list[str]]) -> None:
        value = query.get("guild_id", [""])[0].strip()
        guild_id = int(value) if value else None
        records = BirthdayService().list_birthdays(guild_id)
        self.send_json([
            {
                "guild_id": record.guild_id,
                "user_id": record.user_id,
                "username": record.username,
                "month": record.month,
                "day": record.day,
            }
            for record in records
        ])

    def birthday_configs(self) -> None:
        connection = get_connection()
        try:
            rows = connection.execute(
                "SELECT guild_id, channel_id, enabled, updated_at "
                "FROM birthday_configs ORDER BY guild_id"
            ).fetchall()
            self.send_json([row_dict(row) for row in rows])
        finally:
            connection.close()

    def health(self) -> None:
        connection = get_connection()
        try:
            integrity = connection.execute("PRAGMA integrity_check").fetchone()[0]
        finally:
            connection.close()
        self.send_json({"healthy": integrity == "ok", "database": {"path": str(DATABASE_PATH), "integrity": integrity}, "python_pid": os.getpid(), "checked_at": datetime.now().astimezone().isoformat()})


def main() -> None:
    initialize_database()
    host = os.getenv("WEB_HOST", "127.0.0.1")
    port = int(os.getenv("WEB_PORT", "8080"))
    server = ThreadingHTTPServer((host, port), AdminHandler)
    print(f"TritonBot Admin naslouchá na http://{host}:{port}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
