from __future__ import annotations

import discord
from discord import app_commands
from discord.ext import commands

from views.command_panel_view import CommandPanelView


class CommandPanelCog(commands.Cog):
    """Centrální tlačítkový panel pro běžné používání bota."""

    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    async def cog_load(self) -> None:
        # Custom IDs jsou pevné, takže Discord interakce fungují i po restartu.
        self.bot.add_view(CommandPanelView())

    @app_commands.command(
        name="panel",
        description="Odešle tlačítkový panel s nejčastějšími funkcemi bota.",
    )
    @app_commands.guild_only()
    async def panel(self, interaction: discord.Interaction) -> None:
        embed = discord.Embed(
            title="TritonBot — rychlé ovládání",
            description=(
                "Vyber akci tlačítkem. Registrace na akce, rozpis eventů a herní "
                "nápověda se zobrazí soukromě jen tobě."
            ),
            color=discord.Color.blurple(),
        )
        embed.add_field(
            name="Pro hráče",
            value="Nadcházející akce • Dnešní eventy • Herní nápověda",
            inline=False,
        )
        embed.add_field(
            name="Pro organizátory",
            value="Vytvořit akci otevře krátký formulář místo dlouhého příkazu.",
            inline=False,
        )
        embed.set_footer(text="Panel můžeš kdykoliv znovu odeslat příkazem /panel")
        await interaction.response.send_message(embed=embed, view=CommandPanelView())


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(CommandPanelCog(bot))
