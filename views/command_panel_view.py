from __future__ import annotations

from datetime import date, datetime

import discord

from services.event_service import EventService
from services.game_event_schedule import WEEKLY_SCHEDULE
from services.game_guide_service import GUIDE_ENTRIES, get_entry, search_entries
from services.guild_records_service import GuildRecordsService
from views.event_view import EventView


async def replace_panel_message(interaction: discord.Interaction, **kwargs) -> None:
    """Smaže původní panelovou zprávu a odešle místo ní novou odpověď."""
    if interaction.message is not None:
        try:
            await interaction.message.delete()
        except discord.NotFound:
            # Zpráva mohla být mezitím odstraněna ručně; odpověď stále odešli.
            pass
    await interaction.response.send_message(**kwargs)


class GuideSelect(discord.ui.Select):
    def __init__(self) -> None:
        super().__init__(
            placeholder="Vyber téma nápovědy…",
            min_values=1,
            max_values=1,
            options=[
                discord.SelectOption(
                    label=entry.title[:100],
                    value=entry.slug,
                    description=entry.summary[:100],
                )
                for entry in GUIDE_ENTRIES[:25]
            ],
        )

    async def callback(self, interaction: discord.Interaction) -> None:
        entry = get_entry(self.values[0])
        if entry is None:
            await interaction.response.send_message(
                "Toto téma už není v průvodci dostupné.", ephemeral=True
            )
            return
        await interaction.response.send_message(
            embed=build_guide_embed(entry), ephemeral=True
        )


class GuideSelectView(discord.ui.View):
    def __init__(self) -> None:
        super().__init__(timeout=120)
        self.add_item(GuideSelect())


class GuideSearchModal(discord.ui.Modal, title="Vyhledat herní nápovědu"):
    query = discord.ui.TextInput(
        label="Hledaný výraz",
        placeholder="např. obsidian, mount nebo runy",
        max_length=100,
    )

    async def on_submit(self, interaction: discord.Interaction) -> None:
        matches = search_entries(self.query.value)
        if not matches:
            await interaction.response.send_message(
                f"Pro `{self.query.value}` jsem nic nenašel.", ephemeral=True
            )
            return
        embed = discord.Embed(
            title=f"Výsledky hledání: {self.query.value}",
            color=discord.Color.blurple(),
        )
        for entry in matches:
            embed.add_field(
                name=entry.title,
                value=entry.summary,
                inline=False,
            )
        await interaction.response.send_message(embed=embed, ephemeral=True)


class CreateEventModal(discord.ui.Modal, title="Vytvořit novou akci"):
    name = discord.ui.TextInput(
        label="Název akce", placeholder="Např. Beraní dungeon", max_length=100
    )
    start = discord.ui.TextInput(
        label="Začátek", placeholder="2027-01-03 19:00", max_length=16
    )
    capacity = discord.ui.TextInput(
        label="Kapacita hráčů", placeholder="8", max_length=3
    )

    async def on_submit(self, interaction: discord.Interaction) -> None:
        if interaction.guild_id is None or interaction.channel_id is None:
            await interaction.response.send_message(
                "Akci lze vytvořit pouze na Discord serveru.", ephemeral=True
            )
            return
        try:
            starts_at = datetime.strptime(self.start.value.strip(), "%Y-%m-%d %H:%M")
            starts_at = starts_at.replace(tzinfo=datetime.now().astimezone().tzinfo)
            capacity = int(self.capacity.value.strip())
        except ValueError:
            await interaction.response.send_message(
                "Čas musí mít formát `YYYY-MM-DD HH:MM` a kapacita musí být číslo.",
                ephemeral=True,
            )
            return
        if not 1 <= capacity <= 100:
            await interaction.response.send_message(
                "Kapacita musí být mezi 1 a 100.", ephemeral=True
            )
            return
        if starts_at <= datetime.now().astimezone():
            await interaction.response.send_message(
                "Začátek akce musí být v budoucnosti.", ephemeral=True
            )
            return

        service = EventService()
        try:
            event_id = service.create_event(
                guild_id=interaction.guild_id,
                channel_id=interaction.channel_id,
                title=self.name.value.strip(),
                starts_at=starts_at,
                capacity=capacity,
                created_by=interaction.user.id,
            )
        except ValueError as exc:
            await interaction.response.send_message(str(exc), ephemeral=True)
            return

        await interaction.response.send_message(
            embed=service.build_event_embed(event_id),
            view=EventView(event_id, service),
        )
        message = await interaction.original_response()
        service.set_message_id(event_id, message.id)


class EventPaginationView(discord.ui.View):
    """Dočasné stránkování dlouhého seznamu akcí v ephemeral odpovědi."""

    def __init__(self, events: list, page_size: int = 5) -> None:
        super().__init__(timeout=180)
        self.events = events
        self.page_size = max(1, min(page_size, 10))
        self.page = 0
        self._update_buttons()

    @property
    def page_count(self) -> int:
        return max(1, (len(self.events) + self.page_size - 1) // self.page_size)

    def current_events(self) -> list:
        start = self.page * self.page_size
        return self.events[start : start + self.page_size]

    def _update_buttons(self) -> None:
        self.previous.disabled = self.page <= 0
        self.next.disabled = self.page >= self.page_count - 1

    def embed(self) -> discord.Embed:
        embed = discord.Embed(
            title="Nadcházející akce",
            description=(
                "Na serveru nejsou žádné aktivní nadcházející akce."
                if not self.events
                else f"Stránka {self.page + 1}/{self.page_count}"
            ),
            color=discord.Color.blurple(),
        )
        service = EventService()
        for event in self.current_events():
            starts_at = service._parse_datetime(event["starts_at"])
            embed.add_field(
                name=f"#{event['id']} — {event['title']}",
                value=(
                    f"**Začátek:** {discord.utils.format_dt(starts_at, style='F')} "
                    f"({discord.utils.format_dt(starts_at, style='R')})\n"
                    f"**Kapacita:** {event['going_count']}/{event['capacity']} hráčů"
                ),
                inline=False,
            )
        return embed

    async def _refresh(self, interaction: discord.Interaction) -> None:
        self._update_buttons()
        await interaction.response.edit_message(embed=self.embed(), view=self)

    @discord.ui.button(label="Předchozí", style=discord.ButtonStyle.secondary, emoji="◀️")
    async def previous(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        if self.page > 0:
            self.page -= 1
        await self._refresh(interaction)

    @discord.ui.button(label="Další", style=discord.ButtonStyle.primary, emoji="▶️")
    async def next(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        if self.page < self.page_count - 1:
            self.page += 1
        await self._refresh(interaction)

    @discord.ui.button(label="Zavřít", style=discord.ButtonStyle.danger, emoji="✖️")
    async def close(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        await interaction.response.edit_message(view=None)
        self.stop()


class VacationModal(discord.ui.Modal, title="Nastavit dovolenou"):
    days = discord.ui.TextInput(
        label="Počet dní", placeholder="Např. 7", max_length=3
    )
    reason = discord.ui.TextInput(
        label="Důvod (volitelné)", required=False, max_length=500
    )

    async def on_submit(self, interaction: discord.Interaction) -> None:
        if interaction.guild_id is None:
            await interaction.response.send_message(
                "Tuto funkci lze použít pouze na serveru.", ephemeral=True
            )
            return
        try:
            days = int(self.days.value.strip())
        except ValueError:
            await interaction.response.send_message(
                "Počet dní musí být celé číslo od 1 do 365.", ephemeral=True
            )
            return
        result = GuildRecordsService().add_vacation(
            interaction.guild_id, interaction.user.id, days, self.reason.value
        )
        await interaction.response.send_message(result.message, ephemeral=True)


class EventMenuView(discord.ui.View):
    def __init__(self) -> None:
        super().__init__(timeout=180)

    @discord.ui.button(label="Nadcházející akce", style=discord.ButtonStyle.primary, emoji="📅")
    async def upcoming(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        if interaction.guild_id is None:
            await interaction.response.send_message("Použij tlačítko na serveru.", ephemeral=True)
            return
        service = EventService()
        events = service.get_upcoming_events(interaction.guild_id, limit=25)
        pagination = EventPaginationView(events, page_size=5)
        await interaction.response.send_message(
            embed=pagination.embed(), view=pagination, ephemeral=True
        )

    @discord.ui.button(label="Vytvořit akci", style=discord.ButtonStyle.success, emoji="➕")
    async def create(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        if interaction.guild_id is None:
            await interaction.response.send_message("Akci lze vytvořit jen na serveru.", ephemeral=True)
            return
        await interaction.response.send_modal(CreateEventModal())

    @discord.ui.button(label="Zpět", style=discord.ButtonStyle.secondary, emoji="↩️")
    async def back(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        await interaction.response.edit_message(view=CommandPanelView())


class EventScheduleView(discord.ui.View):
    def __init__(self) -> None:
        super().__init__(timeout=180)

    @discord.ui.button(label="Dnešní eventy", style=discord.ButtonStyle.primary, emoji="📆")
    async def today(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        now = datetime.now().astimezone()
        events = [event for event in WEEKLY_SCHEDULE if event.weekday == now.weekday()]
        embed = discord.Embed(
            title=f"Dnešní eventy — {now.strftime('%d.%m.%Y')}",
            description=(
                "\n".join(f"`{event.start_time}–{event.end_time}` — {event.title}" for event in events)
                if events else "Na dnešek není v rozpisu žádný event."
            ),
            color=discord.Color.blurple(),
        )
        await interaction.response.send_message(embed=embed, ephemeral=True)

    @discord.ui.button(label="Nejbližší eventy", style=discord.ButtonStyle.primary, emoji="⏱️")
    async def upcoming(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        now = datetime.now().astimezone()
        current = now.hour * 60 + now.minute
        events = [
            event for event in WEEKLY_SCHEDULE
            if event.weekday == now.weekday() and event.start_minute >= current
        ][:10]
        if not events:
            next_day = (now.weekday() + 1) % 7
            events = [event for event in WEEKLY_SCHEDULE if event.weekday == next_day][:10]
        description = "\n".join(
            f"`{event.start_time}–{event.end_time}` — {event.title}" for event in events
        ) or "Rozpis eventů je prázdný."
        await interaction.response.send_message(
            embed=discord.Embed(title="Nejbližší eventy", description=description, color=discord.Color.blurple()),
            ephemeral=True,
        )

    @discord.ui.button(label="Zpět", style=discord.ButtonStyle.secondary, emoji="↩️")
    async def back(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        await interaction.response.edit_message(view=CommandPanelView())


class PersonalMenuView(discord.ui.View):
    def __init__(self) -> None:
        super().__init__(timeout=180)

    @discord.ui.button(label="Můj přehled", style=discord.ButtonStyle.primary, emoji="📊")
    async def summary(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        if interaction.guild_id is None:
            await interaction.response.send_message("Použij tlačítko na serveru.", ephemeral=True)
            return
        records = GuildRecordsService()
        attendance, fees = records.get_summary(interaction.guild_id, interaction.user.id)
        vacation = records.get_active_vacation(interaction.guild_id, interaction.user.id)
        vacation_text = f"Ano, do {vacation['ends_on']}" if vacation else "Ne"
        embed = discord.Embed(title=f"Přehled: {interaction.user.display_name}", color=discord.Color.blurple())
        embed.add_field(name="Docházka", value=f"**{attendance['points']} bodů** ({attendance['records']} záznamů)", inline=False)
        embed.add_field(name="Poplatky", value=f"Zaplaceno: {fees['paid']}/{fees['total']}\nDluh: {fees['debt'] / 100:.2f} Kč", inline=False)
        embed.add_field(name="Dovolená", value=vacation_text, inline=False)
        await interaction.response.send_message(embed=embed, ephemeral=True)

    @discord.ui.button(label="Nastavit dovolenou", style=discord.ButtonStyle.success, emoji="🏖️")
    async def vacation(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        await interaction.response.send_modal(VacationModal())

    @discord.ui.button(label="Zpět", style=discord.ButtonStyle.secondary, emoji="↩️")
    async def back(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        await interaction.response.edit_message(view=CommandPanelView())


class GuideMenuView(discord.ui.View):
    def __init__(self) -> None:
        super().__init__(timeout=180)

    @discord.ui.button(label="Vybrat téma", style=discord.ButtonStyle.success, emoji="📖")
    async def select_topic(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        await interaction.response.edit_message(
            content="Vyber téma, ke kterému chceš zobrazit rychlou radu:",
            embed=None,
            view=GuideSelectView(),
        )

    @discord.ui.button(label="Vyhledat téma", style=discord.ButtonStyle.primary, emoji="🔎")
    async def search_topic(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        await interaction.response.send_modal(GuideSearchModal())

    @discord.ui.button(label="Zpět", style=discord.ButtonStyle.secondary, emoji="↩️")
    async def back(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        await interaction.response.edit_message(view=CommandPanelView())


class CommandPanelView(discord.ui.View):
    """Trvalý hlavní panel pro běžné funkce TritonBota."""

    def __init__(self) -> None:
        super().__init__(timeout=None)

    @discord.ui.button(label="Akce", style=discord.ButtonStyle.primary, emoji="🎮", custom_id="panel:actions")
    async def actions(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        await replace_panel_message(
            interaction,
            content="Vyber, co chceš udělat s akcemi:", embed=None, view=EventMenuView()
        )

    @discord.ui.button(label="Eventy", style=discord.ButtonStyle.primary, emoji="⏱️", custom_id="panel:events")
    async def events(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        await replace_panel_message(
            interaction,
            content="Vyber přehled herních eventů:", embed=None, view=EventScheduleView()
        )

    @discord.ui.button(label="Moje údaje", style=discord.ButtonStyle.success, emoji="👤", custom_id="panel:personal")
    async def personal(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        await replace_panel_message(
            interaction,
            content="Správa tvých údajů:", embed=None, view=PersonalMenuView()
        )

    @discord.ui.button(label="Herní nápověda", style=discord.ButtonStyle.success, emoji="📖", custom_id="panel:guide")
    async def guide(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        await replace_panel_message(
            interaction,
            content="Vyber způsob hledání v herní nápovědě:", embed=None, view=GuideMenuView()
        )

    @discord.ui.button(label="Administrace", style=discord.ButtonStyle.secondary, emoji="⚙️", custom_id="panel:admin")
    async def admin(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        is_manager = isinstance(interaction.user, discord.Member) and interaction.user.guild_permissions.manage_guild
        if not is_manager:
            await interaction.response.send_message(
                "Tato část je pouze pro vedení serveru. Použij běžná tlačítka nebo slash příkazy.",
                ephemeral=True,
            )
            return
        embed = discord.Embed(
            title="Administrace",
            description=(
                "Citlivé operace zůstávají jako slash příkazy, aby měly jasná oprávnění a validaci.\n\n"
                "`/dochazka` • `/poplatek` • `/triton-propojit` • `/triton-odpojit`\n"
                "`/eventy-nastavit` • `/eventy-vypnout` • `/uvitani-nastavit` • `/uvitani-vypnout`"
            ),
            color=discord.Color.orange(),
        )
        await replace_panel_message(interaction, embed=embed, ephemeral=True)


def build_guide_embed(entry) -> discord.Embed:
    embed = discord.Embed(
        title=f"Nápověda: {entry.title}",
        description=entry.summary,
        color=discord.Color.green(),
    )
    embed.add_field(name="Rychlé body", value="\n".join(f"• {detail}" for detail in entry.details), inline=False)
    if entry.links:
        embed.add_field(name="Užitečné odkazy", value="\n".join(entry.links), inline=False)
    embed.set_footer(text="Zdroj: průvodce Metin2 Stellaria")
    return embed
