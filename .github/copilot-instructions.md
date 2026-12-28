# Copilot instructions

## Commands

Run the test suite with:

```powershell
python -m unittest discover -s tests -v
```

Run one test by name (example):

```powershell
python -m unittest discover -s tests -p test_events.py -k test_create_and_read_event -v
```

## Architecture

- `cogs/` contains Discord.py command and event-listener cogs. Each extension exposes `async setup(bot)`; `services/reminder_service.py` also implements a cog for event reminders.
- Cogs handle Discord interactions and delegate persistence and business rules to `services/`. Reusable Discord UI components live in `views/`; event registration buttons are persistent and restored from active database records after startup.
- `database/connection.py` owns the shared SQLite schema, connection setup, and additive migration logic. `get_connection()` enables foreign keys and returns rows by column name. Services open and close their own connections; commit writes explicitly.
- The database path defaults to `data/discord_bot.sqlite3`. Tests replace `database.connection.DATABASE_PATH` with a temporary path and initialize an isolated schema.
- Weekly event definitions are in `services/game_event_schedule.py`; timer configuration and delivery history are persisted by `GameEventTimerService`.

## Conventions

- Keep Discord-facing command names and messages in Czech, following the existing slash-command patterns in the cogs.
- Keep command/interaction handling in cogs and reusable business or database logic in services. Avoid adding direct SQL to a cog when it belongs in a service.
- SQLite schema changes belong in `DATABASE_SCHEMA`; changes for existing installations also need a safe migration in `_migrate_existing_schema()` that preserves stored data.
- Store datetimes as ISO-8601 strings and require timezone-aware datetimes for event start times.
- Test database-backed behavior with `unittest`, a temporary SQLite file, and a patched `DATABASE_PATH`, matching the existing test fixtures.
- Keep `commands.md` synchronized when changing the documented guild-record commands.
