from __future__ import annotations

import logging
import os

import discord
from discord.ext import commands
from dotenv import load_dotenv

from database.connection import initialize_database


# Načíst .env ještě před dynamickým načtením cogů. Triton service čte
# TRITON_FIREBASE_URL při importu modulu.
load_dotenv()

LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()
logging.basicConfig(
    level=getattr(logging, LOG_LEVEL, logging.INFO),
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger("tritonbot")


EXTENSIONS = (
    "cogs.birthday",
    "cogs.command_panel",
    "cogs.events",
    "services.reminder_service",
    "cogs.game_event_timers",
    "cogs.game_guide",
    "cogs.guild_records",
    "cogs.triton",
    "cogs.welcome",
)


class TritonBot(commands.Bot):
    def __init__(self) -> None:
        intents = discord.Intents.default()
        # Welcome cog používá on_member_join a potřebuje seznam členů.
        intents.members = True
        super().__init__(
            command_prefix="!",
            intents=intents,
            help_command=None,
        )

    async def setup_hook(self) -> None:
        initialize_database()

        for extension in EXTENSIONS:
            try:
                await self.load_extension(extension)
                logger.info("Načten cog: %s", extension)
            except Exception:
                logger.exception("Nepodařilo se načíst cog: %s", extension)
                raise

        guild_id = os.getenv("DISCORD_GUILD_ID", "").strip()
        if guild_id:
            # Serverová synchronizace je vhodná pro testování, protože příkazy
            # se objeví téměř okamžitě. Pro produkci lze proměnnou vynechat.
            guild = discord.Object(id=int(guild_id))
            self.tree.copy_global_to(guild=guild)
            synced = await self.tree.sync(guild=guild)
            logger.info("Synchronizováno %d příkazů pro guild %s", len(synced), guild_id)
        else:
            synced = await self.tree.sync()
            logger.info("Globálně synchronizováno %d příkazů", len(synced))

    async def on_ready(self) -> None:
        if self.user is not None:
            logger.info("Bot je online jako %s (ID %s)", self.user, self.user.id)


def create_bot() -> TritonBot:
    return TritonBot()


def main() -> None:
    token = os.getenv("DISCORD_TOKEN", "").strip()
    if not token or token == "put_your_bot_token":
        raise RuntimeError(
            "Chybí DISCORD_TOKEN v .env. Zkopíruj .env.example do .env a doplň token."
        )

    bot = create_bot()
    bot.run(token, log_handler=None)


if __name__ == "__main__":
    main()
