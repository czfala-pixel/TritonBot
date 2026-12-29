from __future__ import annotations

import sqlite3
from pathlib import Path


DATABASE_PATH = Path(__file__).resolve().parent.parent / "data" / "discord_bot.sqlite3"

DATABASE_SCHEMA = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    guild_id INTEGER NOT NULL,
    channel_id INTEGER NOT NULL,
    message_id INTEGER,
    title TEXT NOT NULL,
    starts_at TEXT NOT NULL,
    capacity INTEGER NOT NULL CHECK (capacity > 0),
    created_by INTEGER NOT NULL,
    target_role_id INTEGER,
    status TEXT NOT NULL DEFAULT 'active'
        CHECK (status IN ('active', 'finished', 'cancelled')),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS event_participants (
    event_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    username TEXT NOT NULL,
    response TEXT NOT NULL
        CHECK (response IN ('going', 'maybe', 'not_going')),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (event_id, user_id),
    FOREIGN KEY (event_id) REFERENCES events(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS reminder_deliveries (
    event_id INTEGER NOT NULL,
    reminder_type TEXT NOT NULL
        CHECK (reminder_type IN ('not_going', 'going')),
    sent_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    message_id INTEGER,
    PRIMARY KEY (event_id, reminder_type),
    FOREIGN KEY (event_id) REFERENCES events(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS welcome_configs (
    guild_id INTEGER PRIMARY KEY,
    channel_id INTEGER NOT NULL,
    rules_channel_id INTEGER,
    role_id INTEGER,
    message TEXT NOT NULL DEFAULT 'Vítej na serveru, {member}!'
        CHECK (length(message) BETWEEN 1 AND 1000),
    enabled INTEGER NOT NULL DEFAULT 1 CHECK (enabled IN (0, 1)),
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS game_event_timer_configs (
    guild_id INTEGER PRIMARY KEY,
    channel_id INTEGER NOT NULL,
    enabled INTEGER NOT NULL DEFAULT 1,
    notify_before_minutes INTEGER NOT NULL DEFAULT 15
        CHECK (notify_before_minutes BETWEEN 0 AND 60),
    cleanup_after_days INTEGER NOT NULL DEFAULT 7
        CHECK (cleanup_after_days BETWEEN 1 AND 365),
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS game_event_timer_deliveries (
    guild_id INTEGER NOT NULL,
    event_date TEXT NOT NULL,
    weekday INTEGER NOT NULL,
    start_minute INTEGER NOT NULL,
    phase TEXT NOT NULL CHECK (phase IN ('before', 'start')),
    message_id INTEGER,
    sent_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (guild_id, event_date, weekday, start_minute, phase)
);

CREATE TABLE IF NOT EXISTS game_event_preferences (
    guild_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    event_title TEXT NOT NULL,
    enabled INTEGER NOT NULL DEFAULT 1 CHECK (enabled IN (0, 1)),
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (guild_id, user_id, event_title)
);

CREATE TABLE IF NOT EXISTS attendance_records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    guild_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    attendance_date TEXT NOT NULL,
    points INTEGER NOT NULL CHECK (points BETWEEN -100 AND 100),
    note TEXT NOT NULL DEFAULT '',
    created_by INTEGER NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS guild_fees (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    guild_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    period TEXT NOT NULL,
    amount_cents INTEGER NOT NULL CHECK (amount_cents >= 0),
    paid INTEGER NOT NULL DEFAULT 0 CHECK (paid IN (0, 1)),
    note TEXT NOT NULL DEFAULT '',
    created_by INTEGER NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    paid_at TEXT,
    UNIQUE (guild_id, user_id, period)
);

CREATE TABLE IF NOT EXISTS vacations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    guild_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    starts_on TEXT NOT NULL,
    ends_on TEXT NOT NULL,
    reason TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CHECK (ends_on >= starts_on)
);

CREATE TABLE IF NOT EXISTS triton_member_links (
    guild_id INTEGER NOT NULL,
    discord_user_id INTEGER NOT NULL,
    triton_name TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (guild_id, discord_user_id),
    UNIQUE (guild_id, triton_name)
);

CREATE TABLE IF NOT EXISTS birthdays (
    guild_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    username TEXT,
    birth_month INTEGER NOT NULL CHECK (birth_month BETWEEN 1 AND 12),
    birth_day INTEGER NOT NULL CHECK (birth_day BETWEEN 1 AND 31),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (guild_id, user_id)
);

CREATE TABLE IF NOT EXISTS birthday_configs (
    guild_id INTEGER PRIMARY KEY,
    channel_id INTEGER NOT NULL,
    enabled INTEGER NOT NULL DEFAULT 1 CHECK (enabled IN (0, 1)),
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS birthday_deliveries (
    guild_id INTEGER NOT NULL,
    birthday_date TEXT NOT NULL,
    message_id INTEGER,
    sent_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (guild_id, birthday_date)
);

CREATE TABLE IF NOT EXISTS birthday_dispatch_requests (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    guild_id INTEGER NOT NULL,
    birthday_date TEXT NOT NULL,
    requested_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    processed_at TEXT
);

CREATE INDEX IF NOT EXISTS idx_events_status_starts_at ON events(status, starts_at);
CREATE INDEX IF NOT EXISTS idx_event_participants_event_response ON event_participants(event_id, response);
CREATE INDEX IF NOT EXISTS idx_event_participants_user ON event_participants(user_id);
CREATE INDEX IF NOT EXISTS idx_attendance_guild_user ON attendance_records(guild_id, user_id);
CREATE INDEX IF NOT EXISTS idx_fees_guild_period ON guild_fees(guild_id, period);
CREATE INDEX IF NOT EXISTS idx_vacations_active ON vacations(guild_id, user_id, starts_on, ends_on);
CREATE INDEX IF NOT EXISTS idx_triton_member_links_name ON triton_member_links(guild_id, triton_name);
CREATE INDEX IF NOT EXISTS idx_birthdays_date ON birthdays(guild_id, birth_month, birth_day);
"""


def get_connection() -> sqlite3.Connection:
    """Vrátí připojení k databázi s aktivními cizími klíči."""
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def _migrate_existing_schema(connection: sqlite3.Connection) -> None:
    """Doplní sloupce do starší databáze bez smazání existujících dat."""
    columns = {
        row["name"]
        for row in connection.execute("PRAGMA table_info(events)").fetchall()
    }
    if "target_role_id" not in columns:
        connection.execute("ALTER TABLE events ADD COLUMN target_role_id INTEGER")
    birthday_columns = {
        row["name"]
        for row in connection.execute("PRAGMA table_info(birthdays)").fetchall()
    }
    if birthday_columns and "username" not in birthday_columns:
        connection.execute("ALTER TABLE birthdays ADD COLUMN username TEXT")


def initialize_database() -> None:
    """Vytvoří nebo bezpečně aktualizuje databázi a její tabulky."""
    connection = get_connection()
    try:
        connection.executescript(DATABASE_SCHEMA)
        _migrate_existing_schema(connection)
        connection.execute(
            "CREATE INDEX IF NOT EXISTS idx_events_target_role ON events(target_role_id)"
        )
        connection.commit()
    finally:
        connection.close()


if __name__ == "__main__":
    initialize_database()
    print(f"Databáze byla inicializována: {DATABASE_PATH}")
