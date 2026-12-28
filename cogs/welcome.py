from __future__ import annotations

import discord
from discord import app_commands
from discord.ext import commands

from services.welcome_service import WelcomeConfig, WelcomeService


class WelcomeCog(commands.Cog):
    """Automatické uvítání nových členů, pravidla a úvodní role."""

    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.welcome_service = WelcomeService()

    @app_commands.command(
        name="uvitani-nastavit",
        description="Nastaví uvítací kanál, pravidla, zprávu a volitelnou roli.",
    )
    @app_commands.describe(
        kanal="Kanál, kam se odešle uvítací zpráva",
        pravidla="Volitelný kanál s pravidly",
        role="Volitelná role přiřazená novému členovi",
        zprava="Text zprávy; {member} se nahradí mentionem nového člena",
    )
    @app_commands.default_permissions(manage_guild=True)
    async def configure_welcome(
        self,
        interaction: discord.Interaction,
        kanal: discord.TextChannel,
        pravidla: discord.TextChannel | None = None,
        role: discord.Role | None = None,
        zprava: str = "Vítej na serveru, {member}!",
    ) -> None:
        if interaction.guild is None:
            await interaction.response.send_message(
                "Tento příkaz lze použít pouze na Discord serveru.", ephemeral=True
            )
            return
        if not isinstance(interaction.user, discord.Member) or not interaction.user.guild_permissions.manage_guild:
            await interaction.response.send_message(
                "Tento příkaz vyžaduje oprávnění Spravovat server.", ephemeral=True
            )
            return
        if not 1 <= len(zprava.strip()) <= 1000:
            await interaction.response.send_message(
                "Uvítací zpráva musí mít 1 až 1000 znaků.", ephemeral=True
            )
            return
        bot_member = interaction.guild.me
        if role is not None and (bot_member is None or role >= bot_member.top_role):
            await interaction.response.send_message(
                "Bot nemůže přiřadit tuto roli. Vyber roli pod nejvyšší rolí bota.",
                ephemeral=True,
            )
            return

        config = self.welcome_service.save_config(
            guild_id=interaction.guild.id,
            channel_id=kanal.id,
            rules_channel_id=pravidla.id if pravidla else None,
            role_id=role.id if role else None,
            message=zprava,
        )
        await interaction.response.send_message(
            self._configuration_summary(config), ephemeral=True
        )

    @app_commands.command(
        name="uvitani-vypnout",
        description="Vypne automatické uvítací zprávy na tomto serveru.",
    )
    @app_commands.default_permissions(manage_guild=True)
    async def disable_welcome(self, interaction: discord.Interaction) -> None:
        if interaction.guild is None:
            await interaction.response.send_message(
                "Tento příkaz lze použít pouze na Discord serveru.", ephemeral=True
            )
            return
        if not isinstance(interaction.user, discord.Member) or not interaction.user.guild_permissions.manage_guild:
            await interaction.response.send_message(
                "Tento příkaz vyžaduje oprávnění Spravovat server.", ephemeral=True
            )
            return
        if self.welcome_service.disable(interaction.guild.id):
            text = "Automatické uvítání bylo vypnuto."
        else:
            text = "Uvítání pro tento server zatím není nastavené."
        await interaction.response.send_message(text, ephemeral=True)

    @commands.Cog.listener()
    async def on_member_join(self, member: discord.Member) -> None:
        config = self.welcome_service.get_config(member.guild.id)
        if config is None or not config.enabled:
            return

        if config.role_id is not None:
            role = member.guild.get_role(config.role_id)
            if role is not None and member.guild.me is not None and role < member.guild.me.top_role:
                try:
                    await member.add_roles(role, reason="Automatické uvítání nového člena")
                except (discord.Forbidden, discord.HTTPException):
                    pass

        channel = member.guild.get_channel(config.channel_id)
        if not isinstance(channel, discord.TextChannel):
            return

        description = config.message.replace("{member}", member.mention)
        if config.rules_channel_id is not None:
            description += f"\n\nPravidla serveru: <#{config.rules_channel_id}>"
        embed = discord.Embed(
            title=f"Vítej na serveru, {member.display_name}!",
            description=description,
            color=discord.Color.green(),
        )
        embed.set_thumbnail(url=member.display_avatar.url)
        try:
            await channel.send(
                embed=embed,
                allowed_mentions=discord.AllowedMentions(users=True),
            )
        except (discord.Forbidden, discord.HTTPException):
            pass

    @staticmethod
    def _configuration_summary(config: WelcomeConfig) -> str:
        role = f"<@&{config.role_id}>" if config.role_id else "bez role"
        rules = f"<#{config.rules_channel_id}>" if config.rules_channel_id else "bez kanálu pravidel"
        return (
            f"Uvítání je zapnuté v <#{config.channel_id}> ({rules}, {role}).\n"
            "Noví členové dostanou zprávu a případně nastavenou roli."
        )


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(WelcomeCog(bot))
