from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

from database.connection import get_connection
from services.game_event_schedule import ScheduledGameEvent


@dataclass(frozen=True)
class GameEventTimerConfig:
    guild_id: int
    channel_id: int
    enabled: bool
    notify_before_minutes: int
    cleanup_after_days: int


class GameEventTimerService:
    """SQLite persistence pro týdenní herní eventové timery."""

    def get_config(self, guild_id: int) -> GameEventTimerConfig | None:
        connection = get_connection()
        try:
            row = connection.execute(
                "SELECT * FROM game_event_timer_configs WHERE guild_id = ?",
                (guild_id,),
            ).fetchone()
        finally:
            connection.close()
        if row is None:
            return None
        return GameEventTimerConfig(
            guild_id=row["guild_id"],
            channel_id=row["channel_id"],
            enabled=bool(row["enabled"]),
            notify_before_minutes=row["notify_before_minutes"],
            cleanup_after_days=row["cleanup_after_days"],
        )

    def save_config(
        self,
        guild_id: int,
        channel_id: int,
        notify_before_minutes: int = 15,
        cleanup_after_days: int = 7,
    ) -> GameEventTimerConfig:
        if not 0 <= notify_before_minutes <= 60:
            raise ValueError("Předstih upozornění musí být mezi 0 a 60 minutami.")
        if not 1 <= cleanup_after_days <= 365:
            raise ValueError("Úklid starých zpráv musí být mezi 1 a 365 dny.")
        connection = get_connection()
        try:
            connection.execute(
                """
                INSERT INTO game_event_timer_configs
                    (guild_id, channel_id, enabled, notify_before_minutes, cleanup_after_days)
                VALUES (?, ?, 1, ?, ?)
                ON CONFLICT(guild_id) DO UPDATE SET
                    channel_id = excluded.channel_id,
                    enabled = 1,
                    notify_before_minutes = excluded.notify_before_minutes,
                    cleanup_after_days = excluded.cleanup_after_days,
                    updated_at = CURRENT_TIMESTAMP
                """,
                (guild_id, channel_id, notify_before_minutes, cleanup_after_days),
            )
            connection.commit()
        finally:
            connection.close()
        return self.get_config(guild_id)  # type: ignore[return-value]

    def disable(self, guild_id: int) -> bool:
        connection = get_connection()
        try:
            cursor = connection.execute(
                "UPDATE game_event_timer_configs SET enabled = 0, updated_at = CURRENT_TIMESTAMP "
                "WHERE guild_id = ?",
                (guild_id,),
            )
            connection.commit()
            return cursor.rowcount > 0
        finally:
            connection.close()

    def set_preference(
        self, guild_id: int, user_id: int, event_title: str, enabled: bool
    ) -> None:
        connection = get_connection()
        try:
            connection.execute(
                """
                INSERT INTO game_event_preferences (guild_id, user_id, event_title, enabled)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(guild_id, user_id, event_title) DO UPDATE SET
                    enabled = excluded.enabled,
                    updated_at = CURRENT_TIMESTAMP
                """,
                (guild_id, user_id, event_title, int(enabled)),
            )
            connection.commit()
        finally:
            connection.close()

    def get_user_preferences(self, guild_id: int, user_id: int) -> list[str]:
        connection = get_connection()
        try:
            rows = connection.execute(
                """
                SELECT event_title FROM game_event_preferences
                WHERE guild_id = ? AND user_id = ? AND enabled = 1
                ORDER BY event_title
                """,
                (guild_id, user_id),
            ).fetchall()
        finally:
            connection.close()
        return [row["event_title"] for row in rows]

    def get_subscriber_ids(self, guild_id: int, event_title: str) -> list[int]:
        connection = get_connection()
        try:
            rows = connection.execute(
                """
                SELECT user_id FROM game_event_preferences
                WHERE guild_id = ? AND event_title = ? AND enabled = 1
                ORDER BY user_id
                """,
                (guild_id, event_title),
            ).fetchall()
        finally:
            connection.close()
        return [int(row["user_id"]) for row in rows]

    def claim_delivery(
        self,
        guild_id: int,
        event_date: str,
        event: ScheduledGameEvent,
        phase: str,
        message_id: int | None,
    ) -> bool:
        """Zaregistruje odeslání. False znamená, že zpráva už byla zpracována."""
        connection = get_connection()
        try:
            cursor = connection.execute(
                """
                INSERT OR IGNORE INTO game_event_timer_deliveries
                    (guild_id, event_date, weekday, start_minute, phase, message_id)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (guild_id, event_date, event.weekday, event.start_minute, phase, message_id),
            )
            connection.commit()
            return cursor.rowcount == 1
        finally:
            connection.close()

    def get_delivery(self, guild_id: int, event_date: str, event: ScheduledGameEvent, phase: str):
        connection = get_connection()
        try:
            return connection.execute(
                """
                SELECT * FROM game_event_timer_deliveries
                WHERE guild_id = ? AND event_date = ? AND weekday = ?
                  AND start_minute = ? AND phase = ?
                """,
                (guild_id, event_date, event.weekday, event.start_minute, phase),
            ).fetchone()
        finally:
            connection.close()

    def get_message_ids_older_than(self, guild_id: int, before: datetime) -> list[int]:
        connection = get_connection()
        try:
            rows = connection.execute(
                """
                SELECT message_id FROM game_event_timer_deliveries
                WHERE guild_id = ? AND sent_at < ? AND message_id IS NOT NULL
                """,
                (
                    guild_id,
                    before.astimezone(timezone.utc).strftime("%Y-%m-%d %H:%M:%S"),
                ),
            ).fetchall()
            return [int(row["message_id"]) for row in rows]
        finally:
            connection.close()

    def delete_delivery_records(self, message_ids: list[int]) -> None:
        if not message_ids:
            return
        connection = get_connection()
        try:
            placeholders = ",".join("?" for _ in message_ids)
            connection.execute(
                f"DELETE FROM game_event_timer_deliveries WHERE message_id IN ({placeholders})",
                message_ids,
            )
            connection.commit()
        finally:
            connection.close()

    @staticmethod
    def cleanup_cutoff(days: int) -> datetime:
        return datetime.now().astimezone() - timedelta(days=days)
