# Soubory pro deploy

## Nahrát na server

- celý projekt bez lokálního `.venv/`, `__pycache__/` a `.env`,
- `requirements.txt`,
- `main.py`, `cogs/`, `services/`, `database/`, `views/`,
- `deploy/install_server.sh`,
- `deploy/tritonbot.service`,
- `deploy/backup_sqlite.py`,
- `deploy/run_bot.sh`,
- `deploy/DEPLOY_SQLITE.md`,
- `deploy/TESTOVACI_DEPLOY_CHECKLIST.md`.

## Nevkládat do Git ani veřejného ZIPu

- `.env`,
- `data/discord_bot.sqlite3` s živými daty,
- `.venv/`,
- `__pycache__/`,
- zálohy v `backups/`, pokud obsahují osobní nebo produkční data.

## Na serveru vytvořit ručně

- `/etc/tritonbot/tritonbot.env` s tokenem a Firebase URL,
- `/opt/discord_bot/data/` pro SQLite databázi,
- `/opt/discord_bot/backups/` pro lokální zálohy.
