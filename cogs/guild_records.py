from __future__ import annotations

from datetime import date, datetime

import discord
from discord import app_commands
from discord.ext import commands

from services.guild_records_service import GuildRecordsService


class GuildRecordsCog(commands.Cog):
    """Příkazy pro docházku, poplatky, přehled a dovolenou."""

    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.records = GuildRecordsService()

    @staticmethod
    def _manager(interaction: discord.Interaction) -> bool:
        return (
            isinstance(interaction.user, discord.Member)
            and interaction.user.guild_permissions.manage_guild
        )

    @staticmethod
    def _date(value: str) -> date | None:
        try:
            return datetime.strptime(value.strip(), "%Y-%m-%d").date()
        except ValueError:
            return None

    @app_commands.command(name="dochazka", description="Zapíše body docházky člena.")
    @app_commands.describe(
        clen="Člen cechu", body="Počet bodů od -100 do 100",
        datum="Datum ve formátu YYYY-MM-DD; výchozí je dnes",
        poznamka="Volitelná poznámka",
    )
    async def attendance(
        self, interaction: discord.Interaction, clen: discord.Member,
        body: int, datum: str = "", poznamka: str = "",
    ) -> None:
        if interaction.guild is None or not self._manager(interaction):
            await interaction.response.send_message("Tento příkaz vyžaduje oprávnění Spravovat server.", ephemeral=True)
            return
        attendance_date = date.today() if not datum.strip() else self._date(datum)
        if attendance_date is None:
            await interaction.response.send_message("Datum musí být ve formátu `YYYY-MM-DD`.", ephemeral=True)
            return
        result = self.records.add_attendance(
            interaction.guild.id, clen.id, attendance_date, body, poznamka, interaction.user.id
        )
        await interaction.response.send_message(result.message, ephemeral=True)

    @app_commands.command(name="poplatek", description="Zapíše nebo aktualizuje cechovní poplatek.")
    @app_commands.describe(
        clen="Člen cechu", obdobi="Období, například 2027-01",
        castka="Částka v celých Kč", zaplaceno="Zda je poplatek zaplacený",
        poznamka="Volitelná poznámka",
    )
    async def fee(
        self, interaction: discord.Interaction, clen: discord.Member,
        obdobi: str, castka: app_commands.Range[int, 0, 1_000_000],
        zaplaceno: bool = False, poznamka: str = "",
    ) -> None:
        if interaction.guild is None or not self._manager(interaction):
            await interaction.response.send_message("Tento příkaz vyžaduje oprávnění Spravovat server.", ephemeral=True)
            return
        result = self.records.add_fee(
            interaction.guild.id, clen.id, obdobi, castka * 100,
            zaplaceno, poznamka, interaction.user.id,
        )
        await interaction.response.send_message(result.message, ephemeral=True)

    @app_commands.command(name="prehled", description="Zobrazí docházku a poplatky člena.")
    @app_commands.describe(clen="Člen; při vynechání se zobrazí tvůj přehled")
    async def summary(
        self, interaction: discord.Interaction, clen: discord.Member | None = None
    ) -> None:
        if interaction.guild is None:
            await interaction.response.send_message("Tento příkaz lze použít jen na serveru.", ephemeral=True)
            return
        member = clen or interaction.user
        if clen is not None and member.id != interaction.user.id and not self._manager(interaction):
            await interaction.response.send_message("Přehled jiného člena může zobrazit pouze vedení serveru.", ephemeral=True)
            return
        attendance, fees = self.records.get_summary(interaction.guild.id, member.id)
        vacation = self.records.get_active_vacation(interaction.guild.id, member.id)
        embed = discord.Embed(title=f"Přehled: {member.display_name}", color=discord.Color.blurple())
        embed.add_field(name="Docházka", value=f"**{attendance['points']} bodů** ({attendance['records']} záznamů)", inline=False)
        debt = fees["debt"] / 100
        embed.add_field(name="Poplatky", value=f"Zaplaceno: {fees['paid']}/{fees['total']}\nDluh: {debt:.2f} Kč", inline=False)
        vacation_text = "Ne"
        if vacation:
            vacation_text = f"Ano, do {vacation['ends_on']}"
        embed.add_field(name="Dovolená", value=vacation_text, inline=False)
        await interaction.response.send_message(embed=embed, ephemeral=True)

    @app_commands.command(name="dovolena", description="Nastaví členovi dovolenou na zadaný počet dní.")
    @app_commands.describe(dnu="Počet dní od dneška", clen="Volitelně jiný člen; to vyžaduje vedení", duvod="Volitelný důvod")
    async def vacation(
        self, interaction: discord.Interaction,
        dnu: app_commands.Range[int, 1, 365],
        clen: discord.Member | None = None,
        duvod: str = "",
    ) -> None:
        if interaction.guild is None:
            await interaction.response.send_message("Tento příkaz lze použít jen na serveru.", ephemeral=True)
            return
        member = clen or interaction.user
        if clen is not None and member.id != interaction.user.id and not self._manager(interaction):
            await interaction.response.send_message("Dovolenou jinému členu může nastavit pouze vedení serveru.", ephemeral=True)
            return
        result = self.records.add_vacation(interaction.guild.id, member.id, dnu, duvod)
        await interaction.response.send_message(result.message, ephemeral=True)


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(GuildRecordsCog(bot))
