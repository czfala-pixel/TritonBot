from __future__ import annotations

import discord

from services.event_service import EventService
from services.triton_service import TritonSyncService


class EventView(discord.ui.View):
    """Persistentní tlačítka pro registraci uživatele na jednu akci."""

    def __init__(
        self,
        event_id: int,
        event_service: EventService | None = None,
        disabled: bool = False,
    ):
        # timeout=None znamená, že view nezanikne po několika minutách.
        super().__init__(timeout=None)
        self.event_id = event_id
        self.event_service = event_service or EventService()
        self.triton_service = TritonSyncService()

        # Custom ID je unikátní pro každou akci. To je důležité hlavně při
        # registraci persistentních view po restartu bota.
        self.going.custom_id = f"event:{event_id}:going"
        self.maybe.custom_id = f"event:{event_id}:maybe"
        self.not_going.custom_id = f"event:{event_id}:not_going"

        if disabled:
            for child in self.children:
                if isinstance(child, discord.ui.Button):
                    child.disabled = True

    async def _save_response(
        self,
        interaction: discord.Interaction,
        response: str,
    ) -> None:
        """Uloží volbu uživatele a překreslí embed akce."""
        result = self.event_service.set_participant_response(
            event_id=self.event_id,
            user_id=interaction.user.id,
            username=interaction.user.display_name,
            response=response,
        )

        if not result.success:
            await interaction.response.send_message(
                result.message,
                ephemeral=True,
            )
            return

        event = self.event_service.get_event(self.event_id)
        sync_ok = False
        sync_message = ""
        if event is not None:
            sync_ok, sync_message = self.triton_service.sync_event_response(
                guild_id=event["guild_id"],
                discord_user_id=interaction.user.id,
                starts_at=event["starts_at"],
                response=response,
            )

        # Po úspěšném zápisu se aktualizuje původní embed i view.
        await interaction.response.edit_message(
            embed=self.event_service.build_event_embed(self.event_id),
            view=self,
        )
        if not sync_ok:
            await interaction.followup.send(
                f"Registrace na Discordu proběhla, ale TRITON-Lobby se neaktualizovalo.\n{sync_message}",
                ephemeral=True,
            )

    @discord.ui.button(
        label="Jdu",
        style=discord.ButtonStyle.success,
        emoji="✅",
    )
    async def going(
        self,
        interaction: discord.Interaction,
        button: discord.ui.Button,
    ) -> None:
        await self._save_response(interaction, "going")

    @discord.ui.button(
        label="Možná",
        style=discord.ButtonStyle.primary,
        emoji="❔",
    )
    async def maybe(
        self,
        interaction: discord.Interaction,
        button: discord.ui.Button,
    ) -> None:
        await self._save_response(interaction, "maybe")

    @discord.ui.button(
        label="Nejdu",
        style=discord.ButtonStyle.danger,
        emoji="❌",
    )
    async def not_going(
        self,
        interaction: discord.Interaction,
        button: discord.ui.Button,
    ) -> None:
        await self._save_response(interaction, "not_going")


async def restore_event_views(
    bot: discord.Client,
    event_service: EventService | None = None,
) -> int:
    """Obnoví tlačítka aktivních akcí po restartu bota.

    Discord View není automaticky dostupná po restartu procesu. Proto je nutné
    znovu načíst aktivní event_id z databáze a každou view zaregistrovat pomocí
    bot.add_view().
    """
    from database.connection import get_connection

    connection = get_connection()
    try:
        rows = connection.execute(
            "SELECT id FROM events WHERE status = 'active'"
        ).fetchall()
    finally:
        connection.close()

    for row in rows:
        bot.add_view(EventView(int(row["id"]), event_service))

    return len(rows)
