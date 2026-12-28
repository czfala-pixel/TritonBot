from __future__ import annotations

import json
import os
from datetime import date, datetime
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen

from database.connection import get_connection


TRITON_FIREBASE_URL = os.getenv(
    "TRITON_FIREBASE_URL",
    "https://triton-dungeon-default-rtdb.europe-west1.firebasedatabase.app",
).rstrip("/")


class TritonSyncService:
    """Synchronizace účasti Discord akcí do docházky TRITON-Lobby."""

    DEFAULT_DIFFICULTY = 2  # Střední: TRITON používá 1=Lehký, 2=Střední, 3=Těžký.

    def link_member(self, guild_id: int, discord_user_id: int, triton_name: str) -> tuple[bool, str]:
        triton_name = triton_name.strip()
        if not 1 <= len(triton_name) <= 100:
            return False, "Jméno v TRITON-Lobby musí mít 1 až 100 znaků."

        connection = get_connection()
        try:
            try:
                connection.execute(
                    """INSERT INTO triton_member_links
                       (guild_id, discord_user_id, triton_name)
                       VALUES (?, ?, ?)
                       ON CONFLICT(guild_id, discord_user_id) DO UPDATE SET
                         triton_name = excluded.triton_name,
                         updated_at = CURRENT_TIMESTAMP""",
                    (guild_id, discord_user_id, triton_name),
                )
                connection.commit()
            except Exception as error:
                if "UNIQUE constraint failed" in str(error):
                    return False, "Toto jméno TRITON-Lobby už je propojené s jiným členem."
                raise
            return True, f"Discord účet je propojený s TRITON jménem **{triton_name}**."
        finally:
            connection.close()

    def unlink_member(self, guild_id: int, discord_user_id: int) -> tuple[bool, str]:
        connection = get_connection()
        try:
            cursor = connection.execute(
                "DELETE FROM triton_member_links WHERE guild_id = ? AND discord_user_id = ?",
                (guild_id, discord_user_id),
            )
            connection.commit()
            if cursor.rowcount == 0:
                return False, "Tento Discord účet nemá TRITON propojení."
            return True, "TRITON propojení bylo odstraněno."
        finally:
            connection.close()

    def get_linked_name(self, guild_id: int, discord_user_id: int) -> str | None:
        connection = get_connection()
        try:
            row = connection.execute(
                """SELECT triton_name FROM triton_member_links
                   WHERE guild_id = ? AND discord_user_id = ?""",
                (guild_id, discord_user_id),
            ).fetchone()
            return str(row["triton_name"]) if row else None
        finally:
            connection.close()

    def sync_event_response(
        self,
        guild_id: int,
        discord_user_id: int,
        starts_at: str | datetime,
        response: str,
    ) -> tuple[bool, str]:
        """Zapíše nebo odebere účast v týdnu akce; response going zapisuje Střední."""
        triton_name = self.get_linked_name(guild_id, discord_user_id)
        if triton_name is None:
            return False, "Nemáš nastavené propojení s TRITON-Lobby. Použij `/triton-propojit`."

        try:
            event_date = self._event_date(starts_at)
            week_key = event_date.fromisocalendar(event_date.isocalendar().year, event_date.isocalendar().week, 1)
            day_index = event_date.isoweekday() - 1
            path = f"/tydny/{week_key.isoformat()}.json"
            data = self._request("GET", path)
            if data is None:
                data = {}
            if not isinstance(data, dict):
                return False, "TRITON vrátil neočekávaný formát docházky."

            member = data.get(triton_name)
            if not isinstance(member, dict):
                member = {"dny": [0] * 7, "zaplaceno": False}
            days = member.get("dny", [0] * 7)
            if not isinstance(days, list):
                days = [0] * 7
            days = [(int(value) if str(value).isdigit() else 0) for value in days[:7]]
            days += [0] * (7 - len(days))
            days[day_index] = self.DEFAULT_DIFFICULTY if response == "going" else 0
            member["dny"] = days
            member.setdefault("zaplaceno", False)
            data[triton_name] = member
            self._request("PUT", path, data)
            if response == "going":
                return True, f"Účast byla zapsána do TRITON-Lobby ({week_key.isoformat()}, den {day_index + 1}, Střední)."
            return True, "Účast byla z TRITON-Lobby odebrána."
        except (HTTPError, URLError, TimeoutError, ValueError, json.JSONDecodeError) as error:
            return False, f"Synchronizace s TRITON-Lobby selhala: {error}"

    @staticmethod
    def _event_date(value: str | datetime) -> date:
        if isinstance(value, datetime):
            return value.date()
        return datetime.fromisoformat(value).date()

    @staticmethod
    def _request(method: str, path: str, payload=None):
        url = f"{TRITON_FIREBASE_URL}{path}"
        body = None if payload is None else json.dumps(payload, ensure_ascii=False).encode("utf-8")
        request = Request(
            url,
            data=body,
            method=method,
            headers={"Content-Type": "application/json", "User-Agent": "discord-bot-triton-sync/1.0"},
        )
        with urlopen(request, timeout=10) as response:
            raw = response.read().decode("utf-8")
        if not raw or raw == "null":
            return None
        return json.loads(raw)
