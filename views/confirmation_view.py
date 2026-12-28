from __future__ import annotations

from collections.abc import Awaitable, Callable

import discord


class DeleteConfirmationView(discord.ui.View):
    """Jednorázové potvrzení mazání dostupné pouze jeho vyvolavateli."""

    def __init__(
        self,
        owner_id: int,
        on_confirm: Callable[[], Awaitable[str]],
    ):
        super().__init__(timeout=60)
        self.owner_id = owner_id
        self.on_confirm = on_confirm

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if interaction.user.id != self.owner_id:
            await interaction.response.send_message(
                "Toto potvrzení může použít pouze uživatel, který mazání spustil.",
                ephemeral=True,
            )
            return False
        return True

    async def on_timeout(self) -> None:
        for child in self.children:
            if isinstance(child, discord.ui.Button):
                child.disabled = True

    @discord.ui.button(
        label="Ano, smazat",
        style=discord.ButtonStyle.danger,
        emoji="🗑️",
    )
    async def confirm(
        self,
        interaction: discord.Interaction,
        button: discord.ui.Button,
    ) -> None:
        message = await self.on_confirm()
        for child in self.children:
            if isinstance(child, discord.ui.Button):
                child.disabled = True
        await interaction.response.edit_message(content=message, view=self)
        self.stop()

    @discord.ui.button(
        label="Zrušit",
        style=discord.ButtonStyle.secondary,
        emoji="↩️",
    )
    async def cancel(
        self,
        interaction: discord.Interaction,
        button: discord.ui.Button,
    ) -> None:
        await interaction.response.edit_message(
            content="Mazání akce bylo zrušeno.",
            view=None,
        )
        self.stop()
