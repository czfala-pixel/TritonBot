from __future__ import annotations

from datetime import datetime

import discord
from discord import app_commands
from discord.ext import commands

from services.event_service import EventService
from views.confirmation_view import DeleteConfirmationView
from views.event_view import EventView, restore_event_views


class EventsCog(commands.Cog):
    """Slash příkazy pro vytváření a správu cechovních akcí."""

    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.event_service = EventService()

    async def cog_load(self) -> None:
        """Obnoví tlačítka aktivních akcí při načtení cogu."""
        restored_count = await restore_event_views(
            self.bot,
            self.event_service,
        )
        print(f"Obnoveno registračních view: {restored_count}")

    @app_commands.command(
        name="akce",
        description="Vytvoří novou akci s registračními tlačítky.",
    )
    @app_commands.describe(
        nazev="Název dungeonu nebo jiné akce",
        cas="Začátek ve formátu YYYY-MM-DD HH:MM",
        limit="Maximální počet hráčů",
        role="Volitelná role, které se mají posílat připomínky",
    )
    async def create_event(
        self,
        interaction: discord.Interaction,
        nazev: str,
        cas: str,
        limit: app_commands.Range[int, 1, 100],
        role: discord.Role | None = None,
    ) -> None:
        """Vytvoří akci a odešle k ní persistentní registrační view."""
        if not self._is_guild_interaction(interaction):
            await interaction.response.send_message(
                "Tento příkaz lze použít pouze na Discord serveru.",
                ephemeral=True,
            )
            return

        nazev = nazev.strip()
        if not 1 <= len(nazev) <= 100:
            await interaction.response.send_message(
                "Název akce musí mít 1 až 100 znaků.",
                ephemeral=True,
            )
            return

        starts_at = self._parse_start_time(cas)
        if starts_at is None:
            await interaction.response.send_message(
                "Neplatný formát času. Použij například `2027-01-03 19:00`.",
                ephemeral=True,
            )
            return

        if starts_at <= datetime.now().astimezone():
            await interaction.response.send_message(
                "Začátek akce musí být v budoucnosti.",
                ephemeral=True,
            )
            return

        event_id = self.event_service.create_event(
            guild_id=interaction.guild_id,
            channel_id=interaction.channel_id,
            title=nazev,
            starts_at=starts_at,
            capacity=limit,
            created_by=interaction.user.id,
            target_role_id=role.id if role else None,
        )

        embed = self.event_service.build_event_embed(event_id)
        view = EventView(event_id, self.event_service)

        await interaction.response.send_message(
            embed=embed,
            view=view,
        )

        message = await interaction.original_response()
        self.event_service.set_message_id(event_id, message.id)

    @app_commands.command(
        name="akce-upravit",
        description="Upraví název, čas nebo kapacitu existující akce.",
    )
    @app_commands.describe(
        event_id="ID akce z patičky embedu",
        nazev="Nový název akce",
        cas="Nový začátek ve formátu YYYY-MM-DD HH:MM",
        limit="Nová maximální kapacita",
        role="Nová cílová role; vynecháním se role odstraní",
    )
    async def edit_event(
        self,
        interaction: discord.Interaction,
        event_id: int,
        nazev: str,
        cas: str,
        limit: app_commands.Range[int, 1, 100],
        role: discord.Role | None = None,
    ) -> None:
        """Upraví existující akci a obnoví její embed."""
        event = self.event_service.get_event(event_id)
        authorization_error = self._check_event_access(interaction, event)
        if authorization_error:
            await interaction.response.send_message(
                authorization_error,
                ephemeral=True,
            )
            return

        starts_at = self._parse_start_time(cas)
        if starts_at is None:
            await interaction.response.send_message(
                "Neplatný formát času. Použij `YYYY-MM-DD HH:MM`.",
                ephemeral=True,
            )
            return

        result = self.event_service.update_event(
            event_id=event_id,
            title=nazev,
            starts_at=starts_at,
            capacity=limit,
            target_role_id=role.id if role else None,
        )
        if not result.success:
            await interaction.response.send_message(
                result.message,
                ephemeral=True,
            )
            return

        message_updated = await self._refresh_event_message(event_id)
        suffix = ""
        if not message_updated:
            suffix = (
                " Databáze byla aktualizována, ale původní Discord zprávu se "
                "nepodařilo upravit."
            )

        await interaction.response.send_message(
            f"Akce **{event_id}** byla upravena.{suffix}",
            ephemeral=True,
        )

    @app_commands.command(
        name="akce-zrusit",
        description="Zruší akci a zachová její historii a registrace.",
    )
    @app_commands.describe(
        event_id="ID akce z patičky embedu",
    )
    async def cancel_event(
        self,
        interaction: discord.Interaction,
        event_id: int,
    ) -> None:
        """Označí akci jako cancelled a deaktivuje její tlačítka."""
        event = self.event_service.get_event(event_id)
        authorization_error = self._check_event_access(interaction, event)
        if authorization_error:
            await interaction.response.send_message(
                authorization_error,
                ephemeral=True,
            )
            return

        result = self.event_service.cancel_event(event_id)
        if not result.success:
            await interaction.response.send_message(
                result.message,
                ephemeral=True,
            )
            return

        message_updated = await self._refresh_event_message(
            event_id,
            disabled=True,
        )
        suffix = ""
        if not message_updated:
            suffix = " Původní Discord zprávu se nepodařilo aktualizovat."

        await interaction.response.send_message(
            f"Akce **{event_id}** byla zrušena, historie zůstává zachována.{suffix}",
            ephemeral=True,
        )

    @app_commands.command(
        name="akce-seznam",
        description="Zobrazí aktivní a nadcházející akce na serveru.",
    )
    @app_commands.describe(
        pocet="Maximální počet zobrazených akcí",
    )
    async def list_events(
        self,
        interaction: discord.Interaction,
        pocet: app_commands.Range[int, 1, 10] = 10,
    ) -> None:
        """Zobrazí přehled aktivních budoucích akcí aktuálního serveru."""
        if not self._is_guild_interaction(interaction):
            await interaction.response.send_message(
                "Tento příkaz lze použít pouze na Discord serveru.",
                ephemeral=True,
            )
            return

        events = self.event_service.get_upcoming_events(
            interaction.guild_id,
            limit=pocet,
        )
        embed = discord.Embed(
            title="Nadcházející akce",
            color=discord.Color.blurple(),
        )

        if not events:
            embed.description = "Na serveru nejsou žádné aktivní nadcházející akce."
        else:
            for event in events:
                starts_at = self.event_service._parse_datetime(event["starts_at"])
                start_text = discord.utils.format_dt(starts_at, style="F")
                relative_text = discord.utils.format_dt(starts_at, style="R")
                role_text = (
                    f" • Role: <@&{event['target_role_id']}>"
                    if event["target_role_id"]
                    else ""
                )
                embed.add_field(
                    name=f"#{event['id']} — {event['title']}",
                    value=(
                        f"**Začátek:** {start_text} ({relative_text})\n"
                        f"**Kapacita:** {event['going_count']}/{event['capacity']}"
                        f"{role_text}"
                    ),
                    inline=False,
                )

        await interaction.response.send_message(embed=embed)

    @app_commands.command(
        name="akce-ucastnici",
        description="Zobrazí účastníky akce a volitelně upozorní přihlášené hráče.",
    )
    @app_commands.describe(
        event_id="ID akce z patičky embedu",
        ping="Upozorní mentionem účastníky se stavem Jdu",
    )
    async def event_participants(
        self,
        interaction: discord.Interaction,
        event_id: int,
        ping: bool = False,
    ) -> None:
        """Zobrazí účastníky akce a na požádání pingne přihlášené hráče."""
        event = self.event_service.get_event(event_id)
        authorization_error = self._check_event_access(interaction, event)
        if authorization_error:
            await interaction.response.send_message(
                authorization_error,
                ephemeral=True,
            )
            return

        participants = self.event_service.get_event_participants(event_id)
        grouped = {"going": [], "maybe": [], "not_going": []}
        for participant in participants:
            grouped[participant["response"]].append(participant)

        embed = discord.Embed(
            title=f"Účastníci: {event['title']}",
            description=f"Akce **{event_id}** • celkem {len(participants)} odpovědí",
            color=discord.Color.blurple(),
        )
        embed.add_field(
            name=f"Jdu ({len(grouped['going'])})",
            value=self._format_participant_names(grouped["going"]),
            inline=False,
        )
        embed.add_field(
            name=f"Možná ({len(grouped['maybe'])})",
            value=self._format_participant_names(grouped["maybe"]),
            inline=False,
        )
        embed.add_field(
            name=f"Nejdu ({len(grouped['not_going'])})",
            value=self._format_participant_names(grouped["not_going"]),
            inline=False,
        )

        mentions = [
            f"<@{participant['user_id']}>" for participant in grouped["going"]
        ]
        if not ping or not mentions:
            await interaction.response.send_message(embed=embed)
            return

        mention_chunks = self._chunk_mentions(mentions)
        await interaction.response.send_message(
            content=(
                f"Upozornění účastníků akce **{event['title']}**:\n"
                f"{mention_chunks[0]}"
            ),
            embed=embed,
            allowed_mentions=discord.AllowedMentions(users=True),
        )
        for chunk in mention_chunks[1:]:
            await interaction.followup.send(
                chunk,
                allowed_mentions=discord.AllowedMentions(users=True),
            )

    @app_commands.command(
        name="akce-smazat",
        description="Trvale smaže existující akci a její registrace.",
    )
    @app_commands.describe(
        event_id="ID akce z patičky embedu",
    )
    async def delete_event(
        self,
        interaction: discord.Interaction,
        event_id: int,
    ) -> None:
        """Smaže Discord zprávu i databázový záznam akce."""
        event = self.event_service.get_event(event_id)
        authorization_error = self._check_event_access(interaction, event)
        if authorization_error:
            await interaction.response.send_message(
                authorization_error,
                ephemeral=True,
            )
            return

        await interaction.response.send_message(
            f"Opravdu chceš trvale smazat akci **{event_id}: {event['title']}**? "
            "Smažou se také všechny registrace účastníků.",
            view=DeleteConfirmationView(
                owner_id=interaction.user.id,
                on_confirm=lambda: self._confirm_delete_event(event_id),
            ),
            ephemeral=True,
        )

    async def _confirm_delete_event(self, event_id: int) -> str:
        """Provede mazání až po potvrzení uživatelem."""
        event = self.event_service.get_event(event_id)
        if event is None:
            return "Akce už neexistuje."

        message_deleted = await self._delete_event_message(event)
        if not message_deleted and event["message_id"] is not None:
            return "Akci nelze smazat, protože bot nemá přístup k její Discord zprávě."

        result = self.event_service.delete_event(event_id)
        return result.message or "Akce byla smazána."

    async def _refresh_event_message(
        self,
        event_id: int,
        disabled: bool = False,
    ) -> bool:
        """Načte původní zprávu a aktualizuje její embed a view."""
        event = self.event_service.get_event(event_id)
        if event is None or event["message_id"] is None:
            return False

        try:
            channel = self.bot.get_channel(event["channel_id"])
            if channel is None:
                channel = await self.bot.fetch_channel(event["channel_id"])

            message = await channel.fetch_message(event["message_id"])
            await message.edit(
                embed=self.event_service.build_event_embed(event_id),
                view=EventView(
                    event_id,
                    self.event_service,
                    disabled=disabled,
                ),
            )
            return True
        except (discord.NotFound, discord.Forbidden, discord.HTTPException):
            return False

    async def _delete_event_message(self, event) -> bool:
        """Smaže Discord zprávu; NotFound považuje za úspěch."""
        if event["message_id"] is None:
            return True

        try:
            channel = self.bot.get_channel(event["channel_id"])
            if channel is None:
                channel = await self.bot.fetch_channel(event["channel_id"])

            message = await channel.fetch_message(event["message_id"])
            await message.delete()
            return True
        except discord.NotFound:
            return True
        except (discord.Forbidden, discord.HTTPException):
            return False

    @staticmethod
    def _check_event_access(interaction: discord.Interaction, event) -> str | None:
        """Povolí autora akce nebo člena s oprávněním Manage Server."""
        if event is None:
            return "Tato akce neexistuje."
        if interaction.guild_id != event["guild_id"]:
            return "Tato akce patří jinému Discord serveru."

        member = interaction.user
        is_manager = isinstance(member, discord.Member) and member.guild_permissions.manage_guild
        is_creator = member.id == event["created_by"]
        if not is_creator and not is_manager:
            return "Akci může upravit nebo smazat pouze její autor nebo vedení serveru."
        return None

    @staticmethod
    def _is_guild_interaction(interaction: discord.Interaction) -> bool:
        return interaction.guild_id is not None and interaction.channel_id is not None

    @staticmethod
    def _format_participant_names(participants) -> str:
        """Naformátuje jména do Discord fieldu s bezpečným limitem délky."""
        if not participants:
            return "— zatím nikdo —"

        lines: list[str] = []
        current_length = 0
        for participant in participants:
            line = f"• {participant['username']}"
            if current_length + len(line) + 1 > 1000:
                lines.append("• … a další")
                break
            lines.append(line)
            current_length += len(line) + 1
        return "\n".join(lines)

    @staticmethod
    def _chunk_mentions(mentions: list[str], max_length: int = 1900) -> list[str]:
        """Rozdělí mentiony do zpráv pod limitem délky obsahu Discordu."""
        chunks: list[str] = []
        current: list[str] = []
        current_length = 0
        for mention in mentions:
            if current and current_length + len(mention) + 1 > max_length:
                chunks.append(" ".join(current))
                current = []
                current_length = 0
            current.append(mention)
            current_length += len(mention) + 1
        if current:
            chunks.append(" ".join(current))
        return chunks

    @staticmethod
    def _parse_start_time(value: str) -> datetime | None:
        """Převede lokální čas z formuláře na timezone-aware datetime."""
        try:
            parsed = datetime.strptime(value.strip(), "%Y-%m-%d %H:%M")
        except ValueError:
            return None

        local_timezone = datetime.now().astimezone().tzinfo
        return parsed.replace(tzinfo=local_timezone)


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(EventsCog(bot))
