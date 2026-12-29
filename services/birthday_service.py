from __future__ import annotations

import calendar
from dataclasses import dataclass
from datetime import datetime

from database.connection import get_connection


@dataclass(frozen=True)
class BirthdayRecord:
    guild_id: int
    user_id: int
    month: int
    day: int
    username: str | None = None


@dataclass(frozen=True)
class BirthdayChannelConfig:
    guild_id: int
    channel_id: int
    enabled: bool


class BirthdayService:
    """SQLite úložiště narozenin, kanálů a doručení přání."""

    @staticmethod
    def _validate_month_day(month: int, day: int) -> None:
        if not 1 <= month <= 12:
            raise ValueError("Měsíc musí být číslo od 1 do 12.")
        max_day = calendar.monthrange(2000, month)[1]
        if not 1 <= day <= max_day:
            raise ValueError(f"Tento měsíc nemá den {day}.")

    def set_birthday(
        self,
        guild_id: int,
        user_id: int,
        month: int,
        day: int,
        username: str | None = None,
    ) -> BirthdayRecord:
        self._validate_month_day(month, day)
        connection = get_connection()
        try:
            connection.execute(
                """
                INSERT INTO birthdays (guild_id, user_id, username, birth_month, birth_day)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(guild_id, user_id) DO UPDATE SET
                    username = excluded.username,
                    birth_month = excluded.birth_month,
                    birth_day = excluded.birth_day,
                    updated_at = CURRENT_TIMESTAMP
                """,
                (guild_id, user_id, username, month, day),
            )
            connection.commit()
        finally:
            connection.close()
        return BirthdayRecord(guild_id, user_id, month, day, username)

    def remove_birthday(self, guild_id: int, user_id: int) -> bool:
        connection = get_connection()
        try:
            cursor = connection.execute(
                "DELETE FROM birthdays WHERE guild_id = ? AND user_id = ?",
                (guild_id, user_id),
            )
            connection.commit()
            return cursor.rowcount > 0
        finally:
            connection.close()

    def get_birthdays(self, guild_id: int, month: int, day: int) -> list[BirthdayRecord]:
        connection = get_connection()
        try:
            rows = connection.execute(
                """
                SELECT guild_id, user_id, birth_month, birth_day, username
                FROM birthdays
                WHERE guild_id = ? AND birth_month = ? AND birth_day = ?
                ORDER BY user_id
                """,
                (guild_id, month, day),
            ).fetchall()
        finally:
            connection.close()
        return [
            BirthdayRecord(
                row["guild_id"], row["user_id"], row["birth_month"],
                row["birth_day"], row["username"]
            )
            for row in rows
        ]

    def list_birthdays(self, guild_id: int | None = None) -> list[BirthdayRecord]:
        connection = get_connection()
        try:
            if guild_id is None:
                rows = connection.execute(
                    """
                    SELECT guild_id, user_id, birth_month, birth_day, username
                    FROM birthdays
                    ORDER BY guild_id, birth_month, birth_day, user_id
                    """
                ).fetchall()
            else:
                rows = connection.execute(
                    """
                    SELECT guild_id, user_id, birth_month, birth_day, username
                    FROM birthdays
                    WHERE guild_id = ?
                    ORDER BY birth_month, birth_day, user_id
                    """,
                    (guild_id,),
                ).fetchall()
        finally:
            connection.close()
        return [
            BirthdayRecord(
                row["guild_id"], row["user_id"], row["birth_month"],
                row["birth_day"], row["username"]
            )
            for row in rows
        ]

    def set_channel(self, guild_id: int, channel_id: int) -> BirthdayChannelConfig:
        connection = get_connection()
        try:
            connection.execute(
                """
                INSERT INTO birthday_configs (guild_id, channel_id, enabled)
                VALUES (?, ?, 1)
                ON CONFLICT(guild_id) DO UPDATE SET
                    channel_id = excluded.channel_id,
                    enabled = 1,
                    updated_at = CURRENT_TIMESTAMP
                """,
                (guild_id, channel_id),
            )
            connection.commit()
        finally:
            connection.close()
        return BirthdayChannelConfig(guild_id, channel_id, True)

    def disable_channel(self, guild_id: int) -> bool:
        connection = get_connection()
        try:
            cursor = connection.execute(
                "UPDATE birthday_configs SET enabled = 0, updated_at = CURRENT_TIMESTAMP WHERE guild_id = ?",
                (guild_id,),
            )
            connection.commit()
            return cursor.rowcount > 0
        finally:
            connection.close()

    def get_config(self, guild_id: int) -> BirthdayChannelConfig | None:
        connection = get_connection()
        try:
            row = connection.execute(
                "SELECT guild_id, channel_id, enabled FROM birthday_configs WHERE guild_id = ?",
                (guild_id,),
            ).fetchone()
        finally:
            connection.close()
        if row is None:
            return None
        return BirthdayChannelConfig(row["guild_id"], row["channel_id"], bool(row["enabled"]))

    def get_enabled_configs(self) -> list[BirthdayChannelConfig]:
        connection = get_connection()
        try:
            rows = connection.execute(
                "SELECT guild_id, channel_id, enabled FROM birthday_configs WHERE enabled = 1"
            ).fetchall()
        finally:
            connection.close()
        return [BirthdayChannelConfig(row["guild_id"], row["channel_id"], True) for row in rows]

    def get_delivery(self, guild_id: int, birthday_date: str):
        connection = get_connection()
        try:
            return connection.execute(
                "SELECT * FROM birthday_deliveries WHERE guild_id = ? AND birthday_date = ?",
                (guild_id, birthday_date),
            ).fetchone()
        finally:
            connection.close()

    def claim_delivery(self, guild_id: int, birthday_date: str, message_id: int | None) -> bool:
        connection = get_connection()
        try:
            cursor = connection.execute(
                """
                INSERT OR IGNORE INTO birthday_deliveries (guild_id, birthday_date, message_id)
                VALUES (?, ?, ?)
                """,
                (guild_id, birthday_date, message_id),
            )
            connection.commit()
            return cursor.rowcount == 1
        finally:
            connection.close()

    def queue_manual_delivery(self, guild_id: int, birthday_date: str) -> bool:
        connection = get_connection()
        try:
            cursor = connection.execute(
                """
                INSERT INTO birthday_dispatch_requests (guild_id, birthday_date)
                SELECT ?, ?
                WHERE EXISTS (
                    SELECT 1 FROM birthday_configs
                    WHERE guild_id = ? AND enabled = 1
                )
                """,
                (guild_id, birthday_date, guild_id),
            )
            connection.commit()
            return cursor.rowcount == 1
        finally:
            connection.close()

    def get_pending_manual_deliveries(self) -> list[dict]:
        connection = get_connection()
        try:
            rows = connection.execute(
                """
                SELECT id, guild_id, birthday_date
                FROM birthday_dispatch_requests
                WHERE processed_at IS NULL
                ORDER BY id
                """
            ).fetchall()
        finally:
            connection.close()
        return [
            {"id": row["id"], "guild_id": row["guild_id"], "birthday_date": row["birthday_date"]}
            for row in rows
        ]

    def complete_manual_delivery(self, request_id: int) -> None:
        connection = get_connection()
        try:
            connection.execute(
                "UPDATE birthday_dispatch_requests SET processed_at = CURRENT_TIMESTAMP WHERE id = ?",
                (request_id,),
            )
            connection.commit()
        finally:
            connection.close()

    @staticmethod
    def delivery_date(now: datetime) -> str:
        return now.date().isoformat()


__all__ = ["BirthdayChannelConfig", "BirthdayRecord", "BirthdayService"]
