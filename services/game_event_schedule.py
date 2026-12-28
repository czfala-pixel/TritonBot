from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class ScheduledGameEvent:
    weekday: int  # Monday=0 ... Sunday=6
    start_minute: int
    end_minute: int
    title: str

    @property
    def start_time(self) -> str:
        return f"{self.start_minute // 60:02d}:{self.start_minute % 60:02d}"

    @property
    def end_time(self) -> str:
        return f"{self.end_minute // 60:02d}:{self.end_minute % 60:02d}"


# Rozpis převzatý z původního klienta hry. Časy jsou lokální serverové časy.
_RAW_SCHEDULE: dict[int, tuple[tuple[str, str, str], ...]] = {
    0: (
        ("09:30", "10:00", "Dvojnásobný drop z bossů"),
        ("10:00", "10:30", "Dvojnásobný drop z meteorů"),
        ("10:30", "11:00", "Zlepšené točení horních bonusů"),
        ("17:30", "17:45", "Dvojnásobný lov ryb"),
        ("17:45", "18:00", "Dvojnásobný drop z těžení rudy"),
        ("18:00", "18:30", "Týmová gladiator aréna (120-169)"),
        ("18:30", "19:30", "Dvojnásobný drop z dungeonů"),
        ("19:30", "20:00", "Cechovní aréna (120-169)"),
        ("20:00", "20:30", "Týmová gladiator aréna (56-89)"),
        ("21:00", "21:30", "Shuffle gladiator aréna (15+)"),
        ("22:00", "22:30", "Gladiator aréna (170+)"),
        ("23:00", "23:15", "Zlepšené točení run"),
        ("23:30", "23:59", "Dvojnásobný drop z bossů"),
    ),
    1: (
        ("09:30", "10:00", "Dvojnásobný drop z meteorů"),
        ("10:00", "10:30", "Dvojnásobný drop z bossů"),
        ("10:30", "10:45", "Dvojnásobný lov ryb"),
        ("10:45", "11:00", "Dvojnásobný drop z těžení rudy"),
        ("17:30", "17:45", "Dvojnásobný počet bodů do titulů"),
        ("17:45", "18:00", "Zlepšené točení run"),
        ("18:00", "18:30", "Dvojnásobný drop z těžení rudy"),
        ("18:30", "19:00", "Dvojnásobný drop z bossů"),
        ("19:00", "19:30", "Dvojnásobný drop z meteorů"),
        ("19:30", "20:00", "Gladiator aréna (56-89)"),
        ("20:00", "20:30", "Mirror cechovní aréna (15+)"),
        ("20:30", "21:00", "Cechovní aréna (15-55)"),
        ("22:00", "22:30", "Gladiator aréna (15-55)"),
        ("23:30", "23:59", "Dvojnásobný drop z meteorů"),
    ),
    2: (
        ("09:30", "10:30", "Dvojnásobný zisk zkušeností"),
        ("10:30", "10:45", "Dvojnásobný počet bodů do titulů"),
        ("10:45", "11:00", "Zlepšené točení run"),
        ("17:30", "18:00", "Drop zlatých pokladnic"),
        ("18:00", "18:30", "Týmová gladiator aréna (90-119)"),
        ("18:30", "19:30", "Dvojnásobný zisk bodů z knih misí"),
        ("19:30", "20:00", "Cechovní aréna (90-119)"),
        ("20:00", "20:30", "Týmová gladiator aréna (15-55)"),
        ("21:00", "21:30", "Shuffle gladiator aréna (15+)"),
        ("22:00", "22:30", "Gladiator aréna (120-169)"),
        ("23:30", "23:59", "Dvojnásobný zisk zkušeností"),
    ),
    3: (
        ("09:30", "10:30", "Dvojnásobný drop z dungeonů"),
        ("10:30", "11:00", "Drop zlatých pokladnic"),
        ("17:30", "17:45", "Dvojnásobný lov ryb"),
        ("17:45", "18:30", "Dvojnásobný drop z těžení rudy"),
        ("18:30", "19:00", "Dvojnásobný drop z meteorů"),
        ("19:00", "19:30", "Dvojnásobný drop z bossů"),
        ("19:30", "20:00", "Gladiator aréna (170+)"),
        ("20:00", "20:30", "Mirror gladiator aréna (15+)"),
        ("22:00", "22:30", "Gladiator aréna (90-119)"),
        ("23:00", "23:15", "Zlepšené točení run"),
        ("23:30", "23:59", "Dvojnásobný drop z dungeonů"),
    ),
    4: (
        ("09:30", "10:00", "Dvojnásobný drop z meteorů"),
        ("10:00", "10:30", "Dvojnásobný drop z bossů"),
        ("10:30", "10:45", "Dvojnásobný lov ryb"),
        ("10:45", "11:00", "Dvojnásobný drop z těžení rudy"),
        ("17:30", "17:45", "Dvojnásobný počet bodů do titulů"),
        ("17:45", "18:00", "Zlepšené točení run"),
        ("18:00", "18:30", "Týmová gladiator aréna (170+)"),
        ("18:30", "19:30", "Dvojnásobný drop z dungeonů"),
        ("19:30", "20:00", "Cechovní aréna (170+)"),
        ("20:00", "20:30", "Mirror gladiator aréna (15+)"),
        ("22:00", "22:30", "Gladiator aréna (15-55)"),
        ("23:30", "23:59", "Dvojnásobný drop z meteorů"),
    ),
    5: (
        ("09:30", "10:30", "Dvojnásobný zisk bodů z knih misí"),
        ("10:30", "10:45", "Dvojnásobný počet bodů do titulů"),
        ("10:45", "11:00", "Zlepšené točení run"),
        ("17:30", "17:45", "Dvojnásobný lov ryb"),
        ("17:45", "18:00", "Dvojnásobný drop z těžení rudy"),
        ("18:00", "18:30", "Mirror gladiator aréna (15+)"),
        ("18:30", "19:00", "Dvojnásobný drop z bossů"),
        ("19:00", "19:30", "Dvojnásobný drop z meteorů"),
        ("19:30", "20:00", "Gladiator aréna (90-119)"),
        ("20:00", "20:30", "Týmová gladiator aréna (15-55)"),
        ("20:30", "21:00", "Cechovní aréna (15-55)"),
        ("22:00", "22:30", "Gladiator aréna (120-169)"),
        ("23:30", "23:59", "Dvojnásobný drop z bossů"),
    ),
    6: (
        ("09:30", "10:30", "Dvojnásobný drop z dungeonů"),
        ("10:30", "10:45", "Dvojnásobný lov ryb"),
        ("10:45", "11:00", "Dvojnásobný drop z těžení rudy"),
        ("17:30", "18:00", "Zlepšené točení horních bonusů"),
        ("18:00", "18:30", "Týmová gladiator aréna (15-55)"),
        ("18:30", "19:30", "Dvojnásobný zisk zkušeností"),
        ("19:30", "20:00", "Cechovní aréna (56-89)"),
        ("20:00", "20:30", "Mirror cechovní aréna (15+)"),
        ("21:00", "21:30", "Shuffle gladiator aréna (15+)"),
        ("22:00", "22:30", "Gladiator aréna (56-89)"),
        ("23:30", "23:59", "Dvojnásobný drop z dungeonů"),
    ),
}


def _minutes(value: str) -> int:
    hours, minutes = value.split(":")
    if not 0 <= int(hours) <= 23 or not 0 <= int(minutes) <= 59:
        raise ValueError(f"Neplatný čas eventu: {value}")
    return int(hours) * 60 + int(minutes)


def get_weekly_schedule() -> tuple[ScheduledGameEvent, ...]:
    schedule = tuple(
        ScheduledGameEvent(day, _minutes(start), _minutes(end), title)
        for day, events in _RAW_SCHEDULE.items()
        for start, end, title in events
    )
    for event in schedule:
        if event.end_minute <= event.start_minute:
            raise ValueError(f"Konec eventu musí být po začátku: {event.title}")
    return schedule


def get_upcoming_events(
    now: datetime, limit: int = 10
) -> tuple[ScheduledGameEvent, ...]:
    """Vrátí nejbližší eventy včetně eventů z dalších dnů."""
    if limit < 1:
        return ()

    current_minute = now.hour * 60 + now.minute
    upcoming: list[tuple[int, int, ScheduledGameEvent]] = []
    for day_offset in range(7):
        weekday = (now.weekday() + day_offset) % 7
        for index, event in enumerate(WEEKLY_SCHEDULE):
            if event.weekday != weekday:
                continue
            if day_offset == 0 and event.start_minute < current_minute:
                continue
            upcoming.append((day_offset, index, event))

    upcoming.sort(key=lambda item: (item[0], item[2].start_minute, item[1]))
    return tuple(event for _, _, event in upcoming[:limit])


WEEKLY_SCHEDULE = get_weekly_schedule()
