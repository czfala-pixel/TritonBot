from __future__ import annotations

from datetime import datetime

import discord
from discord import app_commands
from discord.ext import commands, tasks

from database.connection import get_connection
from services.game_event_schedule import (
    WEEKLY_SCHEDULE,
    ScheduledGameEvent,
    get_upcoming_events,
)
from services.game_event_timer_service import (
    GameEventTimerConfig,
    GameEventTimerService,
)


TIMER_MARKER = "Automatický event timer"
EVENT_TITLES = tuple(sorted({event.title for event in WEEKLY_SCHEDULE}))


async def event_title_autocomplete(
    interaction: discord.Interaction, current: str
) -> list[app_commands.Choice[str]]:
    normalized = current.casefold().strip()
    matches = [title for title in EVENT_TITLES if normalized in title.casefold()]
    return [app_commands.Choice(name=title[:100], value=title) for title in matches[:25]]


class GameEventTimersCog(commands.Cog):
    """Týdenní herní eventy, upozornění do #eventy a úklid starých zpráv."""

    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.timer_service = GameEventTimerService()
        self._last_cleanup_date: str | None = None
        self.run_timers.start()

    def cog_unload(self) -> None:
        self.run_timers.cancel()

    event_notifications = app_commands.Group(
        name="eventy-upozorneni",
        description="Vyber pravidelné serverové eventy, na které chceš DM upozornění.",
    )

    @event_notifications.command(name="nastav", description="Zapne nebo vypne upozornění na konkrétní event.")
    @app_commands.describe(
        event="Název pravidelného eventu",
        zapnout="Ano = posílat DM, Ne = neposílat DM",
    )
    @app_commands.autocomplete(event=event_title_autocomplete)
    @app_commands.guild_only()
    async def set_event_preference(
        self,
        interaction: discord.Interaction,
        event: str,
        zapnout: bool,
    ) -> None:
        if event not in EVENT_TITLES:
            await interaction.response.send_message(
                "Tento pravidelný event není v aktuálním rozpisu.", ephemeral=True
            )
            return
        self.timer_service.set_preference(
            interaction.guild_id, interaction.user.id, event, zapnout
        )
        await interaction.response.send_message(
            f"Upozornění na **{event}** jsou nyní "
            f"{'zapnutá' if zapnout else 'vypnutá'}.",
            ephemeral=True,
        )

    @event_notifications.command(name="seznam", description="Zobrazí tvoje zapnutá eventová upozornění.")
    @app_commands.guild_only()
    async def list_event_preferences(self, interaction: discord.Interaction) -> None:
        titles = self.timer_service.get_user_preferences(
            interaction.guild_id, interaction.user.id
        )
        await interaction.response.send_message(
            "Na tyto eventy ti budu posílat DM:\n" + "\n".join(f"• {title}" for title in titles)
            if titles else "Nemáš zapnuté žádné pravidelné eventové upozornění.",
            ephemeral=True,
        )

    @event_notifications.command(name="vse", description="Zapne nebo vypne upozornění na všechny pravidelné eventy.")
    @app_commands.describe(zapnout="Ano = zapnout všechna, Ne = vypnout všechna")
    @app_commands.guild_only()
    async def set_all_event_preferences(
        self, interaction: discord.Interaction, zapnout: bool
    ) -> None:
        for title in EVENT_TITLES:
            self.timer_service.set_preference(
                interaction.guild_id, interaction.user.id, title, zapnout
            )
        await interaction.response.send_message(
            f"Všechna pravidelná eventová upozornění jsou nyní "
            f"{'zapnutá' if zapnout else 'vypnutá'}.",
            ephemeral=True,
        )

    @app_commands.command(
        name="eventy-nastavit",
        description="Zapne týdenní herní event timery v určeném kanálu.",
    )
    @app_commands.describe(
        kanal="Kanál pro upozornění, typicky #eventy",
        predstih="Kolik minut před začátkem upozornit (0 až 60)",
        uklid="Po kolika dnech mazat staré timerové zprávy (1 až 365)",
    )
    @app_commands.default_permissions(manage_guild=True)
    async def configure_timers(
        self,
        interaction: discord.Interaction,
        kanal: discord.TextChannel,
        predstih: app_commands.Range[int, 0, 60] = 15,
        uklid: app_commands.Range[int, 1, 365] = 7,
    ) -> None:
        if not self._is_manager(interaction):
            await interaction.response.send_message(
                "Tento příkaz vyžaduje oprávnění Spravovat server.", ephemeral=True
            )
            return
        config = self.timer_service.save_config(
            interaction.guild_id,
            kanal.id,
            predstih,
            uklid,
        )
        await interaction.response.send_message(
            f"Automatické eventy jsou zapnuté v <#{config.channel_id}>. "
            f"Upozornění chodí {config.notify_before_minutes} minut předem a "
            f"zprávy starší než {config.cleanup_after_days} dní se uklízejí.",
            ephemeral=True,
        )

    @app_commands.command(
        name="eventy-vypnout",
        description="Vypne automatické herní event timery na serveru.",
    )
    @app_commands.default_permissions(manage_guild=True)
    async def disable_timers(self, interaction: discord.Interaction) -> None:
        if not self._is_manager(interaction):
            await interaction.response.send_message(
                "Tento příkaz vyžaduje oprávnění Spravovat server.", ephemeral=True
            )
            return
        text = (
            "Automatické event timery byly vypnuty."
            if self.timer_service.disable(interaction.guild_id)
            else "Timery pro tento server zatím nejsou nastavené."
        )
        await interaction.response.send_message(text, ephemeral=True)

    @app_commands.command(
        name="eventy-uklid",
        description="Nastaví, po kolika dnech se mají mazat staré zprávy v kanálu eventů.",
    )
    @app_commands.describe(
        dny="Počet dní uchování zpráv (1 až 365)",
    )
    @app_commands.default_permissions(manage_guild=True)
    async def configure_cleanup(
        self,
        interaction: discord.Interaction,
        dny: app_commands.Range[int, 1, 365],
    ) -> None:
        if not self._is_manager(interaction):
            await interaction.response.send_message(
                "Tento příkaz vyžaduje oprávnění Spravovat server.", ephemeral=True
            )
            return

        current = self.timer_service.get_config(interaction.guild_id)
        if current is None:
            await interaction.response.send_message(
                "Timery zatím nejsou nastavené. Nejprve použij "
                "`/eventy-nastavit kanal:#eventy`.",
                ephemeral=True,
            )
            return

        config = self.timer_service.save_config(
            guild_id=current.guild_id,
            channel_id=current.channel_id,
            notify_before_minutes=current.notify_before_minutes,
            cleanup_after_days=dny,
        )
        await interaction.response.send_message(
            f"Zprávy v <#{config.channel_id}> se nyní budou automaticky mazat "
            f"po **{config.cleanup_after_days} dnech**.",
            ephemeral=True,
        )

    @app_commands.command(
        name="eventy-rozpis",
        description="Zobrazí dnešní a nejbližší herní eventy.",
    )
    async def show_schedule(self, interaction: discord.Interaction) -> None:
        now = datetime.now().astimezone()
        today = [event for event in WEEKLY_SCHEDULE if event.weekday == now.weekday()]
        upcoming_today = [event for event in today if event.start_minute >= now.hour * 60 + now.minute]
        events = upcoming_today[:10]
        if not events:
            next_day = (now.weekday() + 1) % 7
            events = [event for event in WEEKLY_SCHEDULE if event.weekday == next_day][:10]
            heading = "Nejbližší eventy zítra"
        else:
            heading = "Dnešní eventy"

        embed = discord.Embed(title=heading, color=discord.Color.blurple())
        if not events:
            embed.description = "Rozpis eventů je prázdný."
        else:
            lines = []
            for event in events:
                day_offset = (event.weekday - now.weekday()) % 7
                day_label = "dnes" if day_offset == 0 else f"za {day_offset} d."
                lines.append(
                    f"`{day_label}, {event.start_time}–{event.end_time}` — {event.title}"
                )
            embed.description = "\n".join(lines)
        await interaction.response.send_message(embed=embed)

    @app_commands.command(
        name="eventy-dnes",
        description="Ruční vypíše kompletní dnešní rozpis herních eventů.",
    )
    async def show_today_schedule(self, interaction: discord.Interaction) -> None:
        """Vypíše celý dnešní rozpis bez ohledu na aktuální čas."""
        now = datetime.now().astimezone()
        events = [event for event in WEEKLY_SCHEDULE if event.weekday == now.weekday()]
        embed = discord.Embed(
            title=f"Dnešní eventy — {now.strftime('%d.%m.%Y')}",
            color=discord.Color.blurple(),
        )
        if not events:
            embed.description = "Na dnešek není v rozpisu žádný event."
        else:
            embed.description = "\n".join(
                f"`{event.start_time}–{event.end_time}` — {event.title}"
                for event in events
            )
        embed.set_footer(text="Ruční výpis týdenního rozpisu")
        await interaction.response.send_message(embed=embed)

    @tasks.loop(minutes=1)
    async def run_timers(self) -> None:
        now = datetime.now().astimezone()
        current_minute = now.hour * 60 + now.minute
        event_date = now.date().isoformat()

        for config in self._get_enabled_configs():
            for event in WEEKLY_SCHEDULE:
                phase = self._matching_phase(
                    event,
                    current_minute,
                    config,
                    current_weekday=now.weekday(),
                )
                if phase is not None:
                    await self._send_event_notice(config, event, phase, now, event_date)
            if self._last_cleanup_date != event_date:
                await self._cleanup_old_messages(config)
        self._last_cleanup_date = event_date

    @run_timers.before_loop
    async def before_run_timers(self) -> None:
        await self.bot.wait_until_ready()

    async def _send_event_notice(
        self,
        config: GameEventTimerConfig,
        event: ScheduledGameEvent,
        phase: str,
        now: datetime,
        event_date: str,
    ) -> None:
        if self.timer_service.get_delivery(config.guild_id, event_date, event, phase):
            return
        subscriber_ids = self.timer_service.get_subscriber_ids(config.guild_id, event.title)
        if not subscriber_ids:
            self.timer_service.claim_delivery(config.guild_id, event_date, event, phase, None)
            return

        if phase == "before":
            title = f"Event za {config.notify_before_minutes} minut"
            description = (
                f"**{event.title}**\n"
                f"Dnes od **{event.start_time} do {event.end_time}**."
            )
        else:
            title = "Event právě začíná"
            description = f"**{event.title}**\nProbíhá od **{event.start_time} do {event.end_time}**."

        embed = discord.Embed(title=title, description=description, color=discord.Color.gold())
        embed.set_footer(text=TIMER_MARKER)
        for user_id in subscriber_ids:
            user = self.bot.get_user(user_id)
            if user is None:
                try:
                    user = await self.bot.fetch_user(user_id)
                except (discord.NotFound, discord.Forbidden, discord.HTTPException):
                    continue
            try:
                await user.send(embed=embed)
            except (discord.Forbidden, discord.HTTPException):
                continue
        self.timer_service.claim_delivery(
            config.guild_id,
            event_date,
            event,
            phase,
            None,
        )

    async def _cleanup_old_messages(self, config: GameEventTimerConfig) -> None:
        cutoff = self.timer_service.cleanup_cutoff(config.cleanup_after_days)
        message_ids = self.timer_service.get_message_ids_older_than(config.guild_id, cutoff)
        channel = self.bot.get_channel(config.channel_id)
        if channel is None:
            try:
                channel = await self.bot.fetch_channel(config.channel_id)
            except (discord.NotFound, discord.Forbidden, discord.HTTPException):
                return

        # Nejprve smažeme evidované timerové zprávy. Poté projdeme historii
        # kanálu a smažeme i staré běžné zprávy, aby #eventy nezarůstal.
        deleted_timer_ids: list[int] = []
        for message_id in message_ids:
            try:
                message = await channel.fetch_message(message_id)
                await message.delete()
                deleted_timer_ids.append(message_id)
            except discord.NotFound:
                deleted_timer_ids.append(message_id)
            except (discord.Forbidden, discord.HTTPException):
                continue
        self.timer_service.delete_delivery_records(deleted_timer_ids)

        if not hasattr(channel, "history"):
            return
        try:
            async for message in channel.history(limit=None, before=cutoff):
                if message.pinned:
                    continue
                try:
                    await message.delete()
                except (discord.NotFound, discord.Forbidden, discord.HTTPException):
                    continue
        except (discord.Forbidden, discord.HTTPException):
            return

    def _get_enabled_configs(self) -> list[GameEventTimerConfig]:
        connection = get_connection()
        try:
            rows = connection.execute(
                "SELECT * FROM game_event_timer_configs WHERE enabled = 1"
            ).fetchall()
        finally:
            connection.close()
        return [
            GameEventTimerConfig(
                guild_id=row["guild_id"],
                channel_id=row["channel_id"],
                enabled=True,
                notify_before_minutes=row["notify_before_minutes"],
                cleanup_after_days=row["cleanup_after_days"],
            )
            for row in rows
        ]

    @staticmethod
    def _matching_phase(
        event: ScheduledGameEvent,
        current_minute: int,
        config: GameEventTimerConfig,
        current_weekday: int,
    ) -> str | None:
        if event.weekday != current_weekday:
            return None
        if current_minute == event.start_minute:
            return "start"
        if config.notify_before_minutes and current_minute == event.start_minute - config.notify_before_minutes:
            return "before"
        return None

    @staticmethod
    def _is_manager(interaction: discord.Interaction) -> bool:
        return (
            interaction.guild_id is not None
            and isinstance(interaction.user, discord.Member)
            and interaction.user.guild_permissions.manage_guild
        )


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(GameEventTimersCog(bot))
