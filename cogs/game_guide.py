from __future__ import annotations

import discord
from discord import app_commands
from discord.ext import commands

from services.game_guide_service import GUIDE_ENTRIES, get_entry, search_entries


TOPIC_CHOICES = [
    app_commands.Choice(name=entry.title, value=entry.slug)
    for entry in GUIDE_ENTRIES
]


class GameGuideCog(commands.Cog):
    """Rychlé herní rady z průvodce Metin2 Stellaria."""

    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @app_commands.command(
        name="pomoc",
        description="Zobrazí rychlou radu k tématu ve hře.",
    )
    @app_commands.describe(tema="Téma, ke kterému chceš zobrazit radu")
    @app_commands.choices(tema=TOPIC_CHOICES)
    async def help_topic(
        self, interaction: discord.Interaction, tema: app_commands.Choice[str]
    ) -> None:
        entry = get_entry(tema.value)
        if entry is None:
            await interaction.response.send_message(
                "Toto téma už není v průvodci dostupné.", ephemeral=True
            )
            return

        embed = discord.Embed(
            title=f"Nápověda: {entry.title}",
            description=entry.summary,
            color=discord.Color.green(),
        )
        embed.add_field(
            name="Rychlé body",
            value="\n".join(f"• {detail}" for detail in entry.details),
            inline=False,
        )
        if entry.links:
            embed.add_field(
                name="Užitečné odkazy",
                value="\n".join(entry.links),
                inline=False,
            )
        embed.set_footer(text="Zdroj: průvodce Metin2 Stellaria")
        await interaction.response.send_message(embed=embed)

    @app_commands.command(
        name="pomoc-hledat",
        description="Vyhledá herní radu podle slova nebo tématu.",
    )
    @app_commands.describe(dotaz="Například runy, obsidian, mount nebo mazlíček")
    async def search_help(self, interaction: discord.Interaction, dotaz: str) -> None:
        matches = search_entries(dotaz)
        if not matches:
            await interaction.response.send_message(
                f"Pro dotaz `{dotaz}` jsem nic nenašel. Zkus například `runy`, `mount`, "
                "`obsidian`, `battlepass` nebo `mazlíček`.",
                ephemeral=True,
            )
            return

        embed = discord.Embed(
            title=f"Výsledky hledání: {dotaz}",
            color=discord.Color.blurple(),
        )
        for entry in matches:
            embed.add_field(
                name=entry.title,
                value=f"{entry.summary}\nPoužij `/pomoc tema:{entry.slug}`.",
                inline=False,
            )
        embed.set_footer(text="Zdroj: průvodce Metin2 Stellaria")
        await interaction.response.send_message(embed=embed)


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(GameGuideCog(bot))
