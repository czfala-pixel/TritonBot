---
name: discord-bot-sqlite-events
description: "Initialize and integrate a SQLite event database for Python Discord bots, including events and event_participants tables, connection helpers, participant responses, capacity checks, and reminder-service compatibility. Use when creating or repairing /akce-style event signups, Discord buttons backed by SQLite, or recurring event reminders."
---

# SQLite event database for Discord bots

Use this skill when a Python Discord bot needs persistent event signups: create an event, store the Discord message and start time, let each user choose `going`, `maybe`, or `not_going`, enforce capacity, and support reminder jobs.

## Workflow

1. Inspect the existing project before changing files. Reuse its package layout, database path, timezone convention, and Discord library version.
2. Check whether a schema or migration already exists. Do not drop tables or delete existing data. Add migrations for existing installations when the schema must change.
3. Copy `templates/connection.py` into the project's database package and adjust only the project-specific path if needed. If the project already has a connection module, merge the schema and `initialize_database()` function instead of overwriting it.
4. Initialize the database once at bot startup, before loading cogs:

   ```python
   from database.connection import initialize_database

   async def main():
       initialize_database()
       async with bot:
           await bot.load_extension("cogs.events")
           await bot.load_extension("services.reminder_service")
           await bot.start(os.environ["DISCORD_TOKEN"])
   ```

5. Store event times as ISO-8601 text with an explicit offset, for example `2027-01-03T19:00:00+01:00`. Keep the same timezone convention in event creation and reminder comparisons.
6. Use the composite primary key `(event_id, user_id)` so one user has one current response per event. Update the row with SQLite UPSERT rather than inserting duplicates.
7. Enable `PRAGMA foreign_keys = ON` for every connection. The participant table cascades when an event is deleted.
8. Validate with a temporary database or the project's test database. Confirm table creation, event insertion, response changes, capacity rejection, cascade deletion, and reminder queries before using production data.

## Required contract

The event service expects:

- `events.id`, `guild_id`, `channel_id`, `message_id`, `title`, `starts_at`, `capacity`, `created_by`, and `status`;
- `event_participants.event_id`, `user_id`, `username`, and `response`;
- event statuses `active`, `finished`, `cancelled`;
- participant responses `going`, `maybe`, `not_going`;
- `event_participants(event_id, user_id)` as a unique key.

Use `templates/schema.sql` when a standalone SQL migration or inspection file is more appropriate than the Python template.

## Integration notes

`message_id` can remain `NULL` until the Discord message is sent. Save it immediately afterward so the bot can later edit the event embed. Query active reminders with an index on `(status, starts_at)`. Do not mention or ping every guild member blindly in large servers; prefer an explicit role or a stored target audience if the project's requirements do not define a safe audience.

When the project has no tests, perform a smoke test by initializing a fresh database, inserting one event, inserting and updating one participant, checking the counts, and reopening the database in a new connection. Report any assumptions about timezone, reminder audience, and data migration.
