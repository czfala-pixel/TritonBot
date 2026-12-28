from __future__ import annotations

import discord
from discord import app_commands
from discord.ext import commands

from services.triton_service import TritonSyncService


class TritonCog(commands.Cog):
    """Správa mapování členů Discordu na jména v TRITON-Lobby."""

    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.triton = TritonSyncService()

    @staticmethod
    def _is_manager(interaction: discord.Interaction) -> bool:
        return (
            isinstance(interaction.user, discord.Member)
            and interaction.user.guild_permissions.manage_guild
        )

    @app_commands.command(
        name="triton-propojit",
        description="Propojí Discord člena s jeho jménem v TRITON-Lobby.",
    )
    @app_commands.describe(
        clen="Discord člen",
        jmeno="Jméno přesně tak, jak je uložené v TRITON-Lobby",
    )
    @app_commands.default_permissions(manage_guild=True)
    async def link_member(
        self,
        interaction: discord.Interaction,
        clen: discord.Member,
        jmeno: str,
    ) -> None:
        if interaction.guild is None or not self._is_manager(interaction):
            await interaction.response.send_message(
                "Tento příkaz vyžaduje oprávnění Spravovat server.", ephemeral=True
            )
            return
        success, message = self.triton.link_member(
            interaction.guild.id, clen.id, jmeno
        )
        await interaction.response.send_message(message, ephemeral=True)

    @app_commands.command(
        name="triton-odpojit",
        description="Odpojí Discord člena od TRITON-Lobby.",
    )
    @app_commands.describe(clen="Discord člen")
    @app_commands.default_permissions(manage_guild=True)
    async def unlink_member(
        self,
        interaction: discord.Interaction,
        clen: discord.Member,
    ) -> None:
        if interaction.guild is None or not self._is_manager(interaction):
            await interaction.response.send_message(
                "Tento příkaz vyžaduje oprávnění Spravovat server.", ephemeral=True
            )
            return
        success, message = self.triton.unlink_member(
            interaction.guild.id, clen.id
        )
        await interaction.response.send_message(message, ephemeral=True)


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(TritonCog(bot))
