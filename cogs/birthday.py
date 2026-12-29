from __future__ import annotations

from datetime import datetime, time
from zoneinfo import ZoneInfo

import discord
from discord import app_commands
from discord.ext import commands, tasks

from services.birthday_service import BirthdayService


BIRTHDAY_TIMEZONE = ZoneInfo("Europe/Prague")
BIRTHDAY_SEND_TIME = time(hour=9, minute=0, tzinfo=BIRTHDAY_TIMEZONE)


class BirthdayCog(commands.Cog):
    """Narozeniny uživatelů a automatická denní přání."""

    birthday = app_commands.Group(
        name="birthday",
        description="Nastavení narozenin a narozeninových přání",
    )

    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot
        self.service = BirthdayService()
        self.send_daily_birthdays.start()

    def cog_unload(self) -> None:
        self.send_daily_birthdays.cancel()

    @birthday.command(name="set", description="Nastaví tvůj den a měsíc narození.")
    @app_commands.describe(
        day="Den narození (1 až 31)",
        month="Měsíc narození (1 až 12)",
    )
    @app_commands.guild_only()
    async def set_birthday(
        self,
        interaction: discord.Interaction,
        day: app_commands.Range[int, 1, 31],
        month: app_commands.Range[int, 1, 12],
    ) -> None:
        try:
            record = self.service.set_birthday(
                interaction.guild_id,
                interaction.user.id,
                month,
                day,
                getattr(interaction.user, "display_name", str(interaction.user)),
            )
        except ValueError as exc:
            await interaction.response.send_message(str(exc), ephemeral=True)
            return
        await interaction.response.send_message(
            f"Narozeniny mám uložené na **{record.day}. {record.month}.** "
            "Přání se odešle do nastaveného narozeninového kanálu.",
            ephemeral=True,
        )

    @birthday.command(name="remove", description="Odstraní tvoje uložené narozeniny.")
    @app_commands.guild_only()
    async def remove_birthday(self, interaction: discord.Interaction) -> None:
        removed = self.service.remove_birthday(interaction.guild_id, interaction.user.id)
        await interaction.response.send_message(
            "Tvoje narozeniny byly odstraněny."
            if removed
            else "Žádné uložené narozeniny jsem nenašel.",
            ephemeral=True,
        )

    @birthday.command(name="channel", description="Nastaví kanál pro narozeninová přání.")
    @app_commands.describe(channel="Kanál, kam se mají posílat narozeninová přání")
    @app_commands.default_permissions(manage_guild=True)
    @app_commands.guild_only()
    async def set_channel(
        self,
        interaction: discord.Interaction,
        channel: discord.TextChannel,
    ) -> None:
        if not self._is_manager(interaction):
            await interaction.response.send_message(
                "Tento příkaz vyžaduje oprávnění Spravovat server.", ephemeral=True
            )
            return
        config = self.service.set_channel(interaction.guild_id, channel.id)
        await interaction.response.send_message(
            f"Narozeninová přání se budou posílat do <#{config.channel_id}> "
            "každý den v 9:00 českého času.",
            ephemeral=True,
        )

    @birthday.command(name="disable", description="Vypne automatická narozeninová přání.")
    @app_commands.default_permissions(manage_guild=True)
    @app_commands.guild_only()
    async def disable_channel(self, interaction: discord.Interaction) -> None:
        if not self._is_manager(interaction):
            await interaction.response.send_message(
                "Tento příkaz vyžaduje oprávnění Spravovat server.", ephemeral=True
            )
            return
        disabled = self.service.disable_channel(interaction.guild_id)
        await interaction.response.send_message(
            "Automatická narozeninová přání byla vypnuta."
            if disabled
            else "Narozeninová přání zatím nejsou nastavená.",
            ephemeral=True,
        )

    @tasks.loop(minutes=1)
    async def send_daily_birthdays(self) -> None:
        now = datetime.now(BIRTHDAY_TIMEZONE)
        birthday_date = self.service.delivery_date(now)
        if now.hour == BIRTHDAY_SEND_TIME.hour and now.minute == BIRTHDAY_SEND_TIME.minute:
            for config in self.service.get_enabled_configs():
                await self._send_for_config(config, now, birthday_date)

        for request in self.service.get_pending_manual_deliveries():
            config = self.service.get_config(request["guild_id"])
            if config is None or not config.enabled:
                self.service.complete_manual_delivery(request["id"])
                continue
            delivered = await self._send_for_config(
                config, now, request["birthday_date"]
            )
            if delivered:
                self.service.complete_manual_delivery(request["id"])

    async def _send_for_config(
        self, config, now: datetime, birthday_date: str
    ) -> bool:
        if self.service.get_delivery(config.guild_id, birthday_date) is not None:
            return True
        users = self.service.get_birthdays(config.guild_id, now.month, now.day)
        channel = self.bot.get_channel(config.channel_id)
        if channel is None:
            try:
                channel = await self.bot.fetch_channel(config.channel_id)
            except (discord.NotFound, discord.Forbidden, discord.HTTPException):
                return False
        if not hasattr(channel, "send"):
            return False
        if not users:
            self.service.claim_delivery(config.guild_id, birthday_date, None)
            return True
        mentions = ", ".join(f"<@{record.user_id}>" for record in users)
        content = (
            f"🎉 Všechno nejlepší k narozeninám, {mentions}! "
            f"Přejeme ti hodně štěstí, zdraví a radosti."
        )
        try:
            message = await channel.send(
                content=content,
                allowed_mentions=discord.AllowedMentions(
                    users=True, roles=False, everyone=False
                ),
            )
        except (discord.Forbidden, discord.HTTPException):
            return False
        self.service.claim_delivery(config.guild_id, birthday_date, message.id)
        return True

    @send_daily_birthdays.before_loop
    async def before_send_daily_birthdays(self) -> None:
        await self.bot.wait_until_ready()

    @staticmethod
    def _is_manager(interaction: discord.Interaction) -> bool:
        return (
            interaction.guild_id is not None
            and isinstance(interaction.user, discord.Member)
            and interaction.user.guild_permissions.manage_guild
        )


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(BirthdayCog(bot))
