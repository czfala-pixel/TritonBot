from __future__ import annotations

from dataclasses import dataclass

from database.connection import get_connection


@dataclass(frozen=True)
class WelcomeConfig:
    guild_id: int
    channel_id: int
    rules_channel_id: int | None
    role_id: int | None
    message: str
    enabled: bool


class WelcomeService:
    """Persistence konfigurace uvítacích zpráv pro jednotlivé servery."""

    def get_config(self, guild_id: int) -> WelcomeConfig | None:
        connection = get_connection()
        try:
            row = connection.execute(
                "SELECT * FROM welcome_configs WHERE guild_id = ?", (guild_id,)
            ).fetchone()
        finally:
            connection.close()
        return self._to_config(row) if row else None

    def save_config(
        self,
        guild_id: int,
        channel_id: int,
        rules_channel_id: int | None,
        role_id: int | None,
        message: str,
    ) -> WelcomeConfig:
        message = message.strip()
        if not 1 <= len(message) <= 1000:
            raise ValueError("Uvítací zpráva musí mít 1 až 1000 znaků.")

        connection = get_connection()
        try:
            connection.execute(
                """
                INSERT INTO welcome_configs
                    (guild_id, channel_id, rules_channel_id, role_id, message, enabled)
                VALUES (?, ?, ?, ?, ?, 1)
                ON CONFLICT(guild_id) DO UPDATE SET
                    channel_id = excluded.channel_id,
                    rules_channel_id = excluded.rules_channel_id,
                    role_id = excluded.role_id,
                    message = excluded.message,
                    enabled = 1,
                    updated_at = CURRENT_TIMESTAMP
                """,
                (guild_id, channel_id, rules_channel_id, role_id, message),
            )
            connection.commit()
        finally:
            connection.close()
        return self.get_config(guild_id)  # type: ignore[return-value]

    def disable(self, guild_id: int) -> bool:
        connection = get_connection()
        try:
            cursor = connection.execute(
                "UPDATE welcome_configs SET enabled = 0, updated_at = CURRENT_TIMESTAMP "
                "WHERE guild_id = ?",
                (guild_id,),
            )
            connection.commit()
            return cursor.rowcount > 0
        finally:
            connection.close()

    @staticmethod
    def _to_config(row) -> WelcomeConfig:
        return WelcomeConfig(
            guild_id=row["guild_id"],
            channel_id=row["channel_id"],
            rules_channel_id=row["rules_channel_id"],
            role_id=row["role_id"],
            message=row["message"],
            enabled=bool(row["enabled"]),
        )
