from __future__ import annotations

from datetime import datetime

import discord
from discord.ext import commands, tasks

from database.connection import get_connection
from services.event_service import EventService


class ReminderService(commands.Cog):
    """Automaticky posílá připomínky k aktivním akcím."""

    def __init__(self, bot: commands.Bot, event_service: EventService | None = None):
        self.bot = bot
        self.event_service = event_service or EventService()
        self.check_reminders.start()

    def cog_unload(self):
        self.check_reminders.cancel()

    @tasks.loop(minutes=1)
    async def check_reminders(self):
        """Každou minutu najde akce, kterým je čas poslat připomínku."""
        now = datetime.now().astimezone()

        for event in self._get_active_events():
            starts_at = self._parse_datetime(event["starts_at"])
            minutes_left = (starts_at - now).total_seconds() / 60

            if 29 <= minutes_left <= 30:
                await self._send_reminder(event, "not_going", "30 minut")
            elif 14 <= minutes_left <= 15:
                await self._send_reminder(event, "going", "15 minut")
            elif minutes_left <= 0:
                self._mark_event_finished(event["id"])

    @check_reminders.before_loop
    async def before_check_reminders(self):
        await self.bot.wait_until_ready()

    async def _send_reminder(
        self,
        event,
        reminder_type: str,
        time_text: str,
    ) -> None:
        # Kontrola je v databázi, ne pouze v paměti. Připomínka se tedy
        # neposílá znovu ani po restartu procesu.
        if self._reminder_was_sent(event["id"], reminder_type):
            return

        channel = self.bot.get_channel(event["channel_id"])
        if channel is None:
            try:
                channel = await self.bot.fetch_channel(event["channel_id"])
            except (discord.NotFound, discord.Forbidden, discord.HTTPException):
                return

        target_member_ids = self._get_target_member_ids(event)

        if reminder_type == "not_going":
            text = (
                f"**Připomínka:** akce **{event['title']}** začíná za {time_text}.\n"
                "Přihlas se pomocí tlačítek u původní zprávy akce."
            )
            registered_ids = set(self._get_all_participant_ids(event["id"]))
            mention_ids = sorted(target_member_ids - registered_ids)
        else:
            text = (
                f"**Připomínka:** akce **{event['title']}** začíná za {time_text}."
            )
            going_ids = set(self._get_participant_ids(event["id"], "going"))
            mention_ids = sorted(going_ids & target_member_ids)

        mentions = " ".join(f"<@{user_id}>" for user_id in mention_ids)
        message_content = f"{mentions}\n{text}" if mentions else text

        try:
            message = await channel.send(
                message_content,
                allowed_mentions=discord.AllowedMentions(users=True),
            )
        except (discord.Forbidden, discord.HTTPException):
            return

        self._mark_reminder_sent(event["id"], reminder_type, message.id)

    def _get_active_events(self):
        connection = get_connection()
        try:
            return connection.execute(
                """
                SELECT id, guild_id, channel_id, message_id, title, starts_at,
                       capacity, target_role_id
                FROM events
                WHERE status = 'active'
                """
            ).fetchall()
        finally:
            connection.close()

    def _get_target_member_ids(self, event) -> set[int]:
        """Vrátí neboty z cílové role; bez role nikoho hromadně nepingá."""
        role_id = event["target_role_id"]
        if role_id is None:
            return set()

        guild = self.bot.get_guild(event["guild_id"])
        if guild is None:
            return set()

        role = guild.get_role(int(role_id))
        if role is None:
            return set()

        return {member.id for member in role.members if not member.bot}

    def _get_participant_ids(self, event_id: int, response: str) -> list[int]:
        connection = get_connection()
        try:
            rows = connection.execute(
                """
                SELECT user_id
                FROM event_participants
                WHERE event_id = ? AND response = ?
                """,
                (event_id, response),
            ).fetchall()
            return [int(row["user_id"]) for row in rows]
        finally:
            connection.close()

    def _get_all_participant_ids(self, event_id: int) -> list[int]:
        connection = get_connection()
        try:
            rows = connection.execute(
                """
                SELECT user_id
                FROM event_participants
                WHERE event_id = ?
                """,
                (event_id,),
            ).fetchall()
            return [int(row["user_id"]) for row in rows]
        finally:
            connection.close()

    def _reminder_was_sent(self, event_id: int, reminder_type: str) -> bool:
        connection = get_connection()
        try:
            row = connection.execute(
                """
                SELECT 1
                FROM reminder_deliveries
                WHERE event_id = ? AND reminder_type = ?
                """,
                (event_id, reminder_type),
            ).fetchone()
            return row is not None
        finally:
            connection.close()

    def _mark_reminder_sent(
        self,
        event_id: int,
        reminder_type: str,
        message_id: int | None = None,
    ) -> None:
        connection = get_connection()
        try:
            connection.execute(
                """
                INSERT OR IGNORE INTO reminder_deliveries
                    (event_id, reminder_type, message_id)
                VALUES (?, ?, ?)
                """,
                (event_id, reminder_type, message_id),
            )
            connection.commit()
        finally:
            connection.close()

    def _mark_event_finished(self, event_id: int) -> None:
        connection = get_connection()
        try:
            connection.execute(
                "UPDATE events SET status = 'finished' WHERE id = ?",
                (event_id,),
            )
            connection.commit()
        finally:
            connection.close()

    @staticmethod
    def _parse_datetime(value: str) -> datetime:
        parsed = datetime.fromisoformat(value)
        if parsed.tzinfo is None:
            parsed = parsed.astimezone()
        return parsed


async def setup(bot: commands.Bot):
    await bot.add_cog(ReminderService(bot))
