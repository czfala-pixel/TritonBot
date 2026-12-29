from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Any

import discord

from database.connection import get_connection


@dataclass
class EventResult:
    """Výsledek operace nad akcí."""

    success: bool
    message: str = ""


class EventService:
    """Databázová služba pro vytváření a správu Discord akcí."""

    VALID_RESPONSES = {"going", "maybe", "not_going"}
    VALID_STATUSES = {"active", "finished", "cancelled"}

    def create_event(
        self,
        guild_id: int,
        channel_id: int,
        title: str,
        starts_at: datetime,
        capacity: int,
        created_by: int,
        target_role_id: int | None = None,
    ) -> int:
        """Vytvoří aktivní akci a vrátí její ID."""
        title = title.strip()
        if not title:
            raise ValueError("Název akce nesmí být prázdný.")
        if len(title) > 100:
            raise ValueError("Název akce může mít nejvýše 100 znaků.")
        if not 1 <= capacity <= 100:
            raise ValueError("Kapacita musí být mezi 1 a 100.")
        if starts_at.tzinfo is None:
            raise ValueError("Začátek akce musí obsahovat časovou zónu.")
        if starts_at <= datetime.now().astimezone():
            raise ValueError("Začátek akce musí být v budoucnosti.")

        connection = get_connection()
        try:
            cursor = connection.execute(
                """
                INSERT INTO events
                    (guild_id, channel_id, title, starts_at, capacity,
                     created_by, target_role_id)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    guild_id,
                    channel_id,
                    title,
                    starts_at.isoformat(),
                    capacity,
                    created_by,
                    target_role_id,
                ),
            )
            connection.commit()
            return int(cursor.lastrowid)
        finally:
            connection.close()

    def get_event(self, event_id: int) -> Any | None:
        """Vrátí jeden event jako sqlite3.Row, nebo None."""
        connection = get_connection()
        try:
            return connection.execute(
                """
                SELECT id, guild_id, channel_id, message_id, title,
                       starts_at, capacity, created_by, target_role_id,
                       status, created_at
                FROM events
                WHERE id = ?
                """,
                (event_id,),
            ).fetchone()
        finally:
            connection.close()

    def get_event_participants(self, event_id: int) -> list[Any]:
        """Vrátí všechny účastníky akce seřazené podle odpovědi a jména."""
        connection = get_connection()
        try:
            return connection.execute(
                """
                SELECT user_id, username, response
                FROM event_participants
                WHERE event_id = ?
                ORDER BY
                    CASE response
                        WHEN 'going' THEN 1
                        WHEN 'maybe' THEN 2
                        WHEN 'not_going' THEN 3
                    END,
                    username COLLATE NOCASE
                """,
                (event_id,),
            ).fetchall()
        finally:
            connection.close()

    def get_active_event_ids(self) -> list[int]:
        """Vrátí ID všech aktivních akcí pro obnovu persistentních view."""
        connection = get_connection()
        try:
            rows = connection.execute(
                "SELECT id FROM events WHERE status = 'active' ORDER BY id"
            ).fetchall()
            return [int(row["id"]) for row in rows]
        finally:
            connection.close()

    def set_message_id(self, event_id: int, message_id: int) -> EventResult:
        """Uloží ID Discord zprávy obsahující embed akce."""
        connection = get_connection()
        try:
            cursor = connection.execute(
                "UPDATE events SET message_id = ? WHERE id = ?",
                (message_id, event_id),
            )
            connection.commit()
            if cursor.rowcount == 0:
                return EventResult(False, "Tato akce neexistuje.")
            return EventResult(True)
        finally:
            connection.close()

    def update_event(
        self,
        event_id: int,
        title: str,
        starts_at: datetime,
        capacity: int,
        target_role_id: int | None = None,
    ) -> EventResult:
        """Upraví aktivní akci bez ztráty účastníků."""
        title = title.strip()
        if not title:
            return EventResult(False, "Název akce nesmí být prázdný.")
        if len(title) > 100:
            return EventResult(False, "Název akce může mít nejvýše 100 znaků.")
        if not 1 <= capacity <= 100:
            return EventResult(False, "Kapacita musí být mezi 1 a 100.")
        if starts_at.tzinfo is None:
            return EventResult(False, "Začátek akce musí obsahovat časovou zónu.")
        if starts_at <= datetime.now().astimezone():
            return EventResult(False, "Začátek akce musí být v budoucnosti.")

        connection = get_connection()
        try:
            event = connection.execute(
                "SELECT status FROM events WHERE id = ?",
                (event_id,),
            ).fetchone()
            if event is None:
                return EventResult(False, "Tato akce neexistuje.")
            if event["status"] != "active":
                return EventResult(False, "Upravit lze pouze aktivní akci.")

            going_count = connection.execute(
                """
                SELECT COUNT(*)
                FROM event_participants
                WHERE event_id = ? AND response = 'going'
                """,
                (event_id,),
            ).fetchone()[0]
            if capacity < going_count:
                return EventResult(
                    False,
                    f"Nová kapacita ({capacity}) je menší než počet přihlášených "
                    f"účastníků ({going_count}).",
                )

            connection.execute(
                """
                UPDATE events
                SET title = ?, starts_at = ?, capacity = ?, target_role_id = ?
                WHERE id = ?
                """,
                (title, starts_at.isoformat(), capacity, target_role_id, event_id),
            )
            connection.commit()
            return EventResult(True, "Akce byla upravena.")
        finally:
            connection.close()

    def delete_event(self, event_id: int) -> EventResult:
        """Trvale smaže akci a její účastníky přes ON DELETE CASCADE."""
        connection = get_connection()
        try:
            cursor = connection.execute(
                "DELETE FROM events WHERE id = ?",
                (event_id,),
            )
            connection.commit()
            if cursor.rowcount == 0:
                return EventResult(False, "Tato akce neexistuje.")
            return EventResult(True, "Akce byla smazána.")
        finally:
            connection.close()

    def set_status(self, event_id: int, status: str) -> EventResult:
        """Nastaví stav akce na active, finished nebo cancelled."""
        if status not in self.VALID_STATUSES:
            return EventResult(False, "Neplatný stav akce.")

        connection = get_connection()
        try:
            cursor = connection.execute(
                "UPDATE events SET status = ? WHERE id = ?",
                (status, event_id),
            )
            connection.commit()
            if cursor.rowcount == 0:
                return EventResult(False, "Tato akce neexistuje.")
            return EventResult(True)
        finally:
            connection.close()

    def cancel_event(self, event_id: int) -> EventResult:
        """Zruší aktivní akci bez odstranění její historie a registrací."""
        connection = get_connection()
        try:
            event = connection.execute(
                "SELECT status FROM events WHERE id = ?",
                (event_id,),
            ).fetchone()
            if event is None:
                return EventResult(False, "Tato akce neexistuje.")
            if event["status"] == "cancelled":
                return EventResult(False, "Akce už je zrušená.")
            if event["status"] == "finished":
                return EventResult(False, "Ukončenou akci už nelze zrušit.")

            connection.execute(
                "UPDATE events SET status = 'cancelled' WHERE id = ?",
                (event_id,),
            )
            connection.commit()
            return EventResult(True, "Akce byla zrušena.")
        finally:
            connection.close()

    def get_upcoming_events(
        self,
        guild_id: int,
        limit: int = 10,
    ) -> list[Any]:
        """Vrátí aktivní budoucí akce daného serveru seřazené podle času."""
        now = datetime.now().astimezone()
        connection = get_connection()
        try:
            rows = connection.execute(
                """
                SELECT id, title, starts_at, capacity, created_by,
                       target_role_id, status,
                       (
                           SELECT COUNT(*)
                           FROM event_participants AS participants
                           WHERE participants.event_id = events.id
                             AND participants.response = 'going'
                       ) AS going_count
                FROM events
                WHERE guild_id = ? AND status = 'active'
                ORDER BY starts_at ASC
                """,
                (guild_id,),
            ).fetchall()
        finally:
            connection.close()

        upcoming = sorted(
            (
                row
                for row in rows
                if self._parse_datetime(row["starts_at"]) > now
            ),
            key=lambda row: self._parse_datetime(row["starts_at"]),
        )
        return upcoming[: max(1, min(limit, 25))]

    def set_participant_response(
        self,
        event_id: int,
        user_id: int,
        username: str,
        response: str,
    ) -> EventResult:
        """Vloží nebo aktualizuje odpověď uživatele a zkontroluje kapacitu."""
        if response not in self.VALID_RESPONSES:
            return EventResult(False, "Neplatný typ odpovědi.")

        connection = get_connection()
        try:
            # Získat zápisový zámek ještě před kontrolou kapacity, aby dvě
            # souběžná RSVP nemohla obě obsadit poslední volné místo.
            connection.execute("BEGIN IMMEDIATE")
            event = connection.execute(
                "SELECT capacity, status FROM events WHERE id = ?",
                (event_id,),
            ).fetchone()

            if event is None:
                return EventResult(False, "Tato akce už neexistuje.")
            if event["status"] != "active":
                return EventResult(False, "Tato akce již není aktivní.")

            if response == "going":
                going_count = connection.execute(
                    """
                    SELECT COUNT(*)
                    FROM event_participants
                    WHERE event_id = ? AND response = 'going'
                    """,
                    (event_id,),
                ).fetchone()[0]

                already_going = connection.execute(
                    """
                    SELECT 1
                    FROM event_participants
                    WHERE event_id = ? AND user_id = ? AND response = 'going'
                    """,
                    (event_id, user_id),
                ).fetchone()

                if going_count >= event["capacity"] and already_going is None:
                    return EventResult(False, "Akce je již plně obsazená.")

            connection.execute(
                """
                INSERT INTO event_participants
                    (event_id, user_id, username, response)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(event_id, user_id)
                DO UPDATE SET
                    username = excluded.username,
                    response = excluded.response,
                    updated_at = CURRENT_TIMESTAMP
                """,
                (event_id, user_id, username, response),
            )
            connection.commit()
            return EventResult(True)
        finally:
            connection.close()

    def build_event_embed(self, event_id: int) -> discord.Embed:
        """Vytvoří embed akce včetně počtů a seznamů účastníků."""
        connection = get_connection()
        try:
            event = connection.execute(
                """
                SELECT id, title, starts_at, capacity, status, created_by
                FROM events
                WHERE id = ?
                """,
                (event_id,),
            ).fetchone()

            if event is None:
                return discord.Embed(
                    title="Akce nenalezena",
                    description="Požadovaná akce v databázi neexistuje.",
                    color=discord.Color.red(),
                )

            participants = connection.execute(
                """
                SELECT user_id, username, response
                FROM event_participants
                WHERE event_id = ?
                ORDER BY username COLLATE NOCASE
                """,
                (event_id,),
            ).fetchall()
        finally:
            connection.close()

        grouped = {"going": [], "maybe": [], "not_going": []}
        for participant in participants:
            response = participant["response"]
            if response in grouped:
                grouped[response].append(participant["username"])

        starts_at = self._parse_datetime(event["starts_at"])
        formatted_start = discord.utils.format_dt(starts_at, style="F")
        relative_start = discord.utils.format_dt(starts_at, style="R")

        going_count = len(grouped["going"])
        maybe_count = len(grouped["maybe"])
        not_going_count = len(grouped["not_going"])
        status = event["status"]

        embed = discord.Embed(
            title=event["title"],
            description=(
                f"**Začátek:** {formatted_start} ({relative_start})\n"
                f"**Kapacita:** {going_count}/{event['capacity']} hráčů\n"
                f"**Stav:** {self._format_status(status)}"
            ),
            color=self._get_embed_color(status, going_count, event["capacity"]),
        )
        embed.add_field(
            name=f"Jdu ({going_count})",
            value=self._format_user_list(grouped["going"]),
            inline=False,
        )
        embed.add_field(
            name=f"Možná ({maybe_count})",
            value=self._format_user_list(grouped["maybe"]),
            inline=False,
        )
        embed.add_field(
            name=f"Nejdu ({not_going_count})",
            value=self._format_user_list(grouped["not_going"]),
            inline=False,
        )
        embed.set_footer(text=f"ID akce: {event_id}")
        return embed

    @staticmethod
    def _parse_datetime(value: str) -> datetime:
        parsed = datetime.fromisoformat(value)
        if parsed.tzinfo is None:
            parsed = parsed.astimezone()
        return parsed

    @staticmethod
    def _format_user_list(users: list[str]) -> str:
        if not users:
            return "— zatím nikdo —"

        lines: list[str] = []
        current_length = 0
        for username in users:
            line = f"• {username}"
            if current_length + len(line) + 1 > 1000:
                lines.append("• … a další")
                break
            lines.append(line)
            current_length += len(line) + 1
        return "\n".join(lines)

    @staticmethod
    def _format_status(status: str) -> str:
        return {
            "active": "Aktivní",
            "finished": "Ukončená",
            "cancelled": "Zrušená",
        }.get(status, status.capitalize())

    @staticmethod
    def _get_embed_color(
        status: str,
        going_count: int,
        capacity: int,
    ) -> discord.Color:
        if status == "cancelled":
            return discord.Color.red()
        if status == "finished":
            return discord.Color.dark_grey()
        if going_count >= capacity:
            return discord.Color.orange()
        return discord.Color.blurple()
