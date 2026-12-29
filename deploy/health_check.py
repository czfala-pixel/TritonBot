from __future__ import annotations

import argparse
import json
import os
import sqlite3
import sys
from pathlib import Path

from dotenv import load_dotenv


ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
load_dotenv(ROOT / ".env")


def check_database() -> tuple[bool, str]:
    from database.connection import DATABASE_PATH

    if not DATABASE_PATH.is_file():
        return False, f"SQLite databáze neexistuje ({DATABASE_PATH})"
    connection = sqlite3.connect(DATABASE_PATH)
    try:
        result = connection.execute("PRAGMA integrity_check").fetchone()[0]
    finally:
        connection.close()
    if result != "ok":
        return False, f"SQLite integrity_check: {result}"
    return True, f"SQLite OK ({DATABASE_PATH})"


def run_checks() -> dict[str, dict[str, str | bool]]:
    checks: dict[str, dict[str, str | bool]] = {}
    token = os.getenv("DISCORD_TOKEN", "").strip()
    checks["configuration"] = {
        "ok": bool(token and token != "put_your_bot_token"),
        "message": "DISCORD_TOKEN je nastaven" if token and token != "put_your_bot_token" else "DISCORD_TOKEN chybí nebo je placeholder",
    }

    try:
        ok, message = check_database()
        checks["database"] = {"ok": ok, "message": message}
    except Exception as exc:  # pragma: no cover - defensive CLI boundary
        checks["database"] = {"ok": False, "message": f"SQLite chyba: {type(exc).__name__}: {exc}"}

    try:
        import discord  # noqa: F401
        import cogs.events  # noqa: F401
        import cogs.game_event_timers  # noqa: F401
        import views.event_view  # noqa: F401

        checks["imports"] = {"ok": True, "message": "discord.py, cogy a persistentní view lze importovat"}
    except Exception as exc:  # pragma: no cover - defensive CLI boundary
        checks["imports"] = {"ok": False, "message": f"Import chyba: {type(exc).__name__}: {exc}"}

    return checks


def main() -> int:
    parser = argparse.ArgumentParser(description="Lokální health check TritonBotu")
    parser.add_argument("--json", action="store_true", help="Výstup ve formátu JSON")
    args = parser.parse_args()

    checks = run_checks()
    healthy = all(bool(check["ok"]) for check in checks.values())
    payload = {"healthy": healthy, "checks": checks}
    if args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        for name, check in checks.items():
            state = "PASS" if check["ok"] else "FAIL"
            print(f"{state} {name}: {check['message']}")
        print("HEALTHY" if healthy else "UNHEALTHY")
    return 0 if healthy else 1


if __name__ == "__main__":
    sys.exit(main())
