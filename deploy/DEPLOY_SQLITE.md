# Zkušební deploy TritonBotu se SQLite

Tento návod je určený pro Linux VPS nebo jiný server s Pythonem 3.11+. Bot používá lokální SQLite databázi `data/discord_bot.sqlite3`; samostatný databázový server není potřeba.

## Nejjednodušší instalace

Po nahrání projektu do `/opt/discord_bot` spusť jako root:

```bash
cd /opt/discord_bot
chmod +x deploy/install_server.sh deploy/run_bot.sh
sudo bash deploy/install_server.sh
```

Skript automaticky:

- vytvoří systémového uživatele `tritonbot`,
- vytvoří `.venv` a nainstaluje `requirements.txt`,
- vytvoří složky `data/` a `backups/`,
- interaktivně vytvoří `/etc/tritonbot/tritonbot.env`, pokud ještě neexistuje,
- zkontroluje syntaxi a spustí unit testy,
- inicializuje SQLite databázi,
- vygeneruje `/etc/systemd/system/tritonbot.service`,
- nastaví automatický restart při pádu,
- vytvoří denní SQLite zálohu přes `tritonbot-backup.timer`,
- spustí a povolí službu po startu serveru.

Při opakovaném spuštění skript nepřepíše existující token ani Firebase URL v `/etc/tritonbot/tritonbot.env`.

## Ruční konfigurace tajných hodnot

Pokud nechceš zadávat hodnoty interaktivně, vytvoř před spuštěním skriptu:

```bash
sudo mkdir -p /etc/tritonbot
sudo install -o root -g root -m 600 /dev/null /etc/tritonbot/tritonbot.env
sudoedit /etc/tritonbot/tritonbot.env
```

Obsah:

```dotenv
DISCORD_TOKEN=token_bota
TRITON_FIREBASE_URL=https://triton-dungeon-default-rtdb.europe-west1.firebasedatabase.app
DISCORD_GUILD_ID=ID_TESTOVACIHO_SERVERU
LOG_LEVEL=INFO
```

Token nedávej do Git repozitáře, logu ani checklistu.

## Nahrání projektu

```bash
git clone <URL_REPOZITARE> /opt/discord_bot
cd /opt/discord_bot
```

Pokud používáš ZIP, rozbal ho do `/opt/discord_bot`.

## Ruční postup bez instalačního skriptu

Pokud chceš jednotlivé kroky provést ručně:

```bash
cd /opt/discord_bot
python3 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m compileall -q main.py cogs database services views tests
.venv/bin/python -m unittest discover -s tests -p 'test_*.py' -q
.venv/bin/python -m database.connection
```

Potom použij `deploy/tritonbot.service` nebo vytvoř service přes instalační skript.

## Kontrola služby

```bash
sudo systemctl status tritonbot
sudo journalctl -u tritonbot -f
sudo systemctl status tritonbot-backup.timer
sudo systemctl list-timers tritonbot-backup.timer
```

## Ruční a automatická SQLite záloha

Ruční záloha:

```bash
cd /opt/discord_bot
sudo systemctl start tritonbot-backup.service
ls -lh backups
```

Skript vytvoří kopii přes SQLite online backup API a ověří ji pomocí `PRAGMA integrity_check`. Automatický timer spouští zálohu každý den přibližně ve 03:15 a maže lokální zálohy starší než 14 dní.

Lokální záloha není ochrana před ztrátou celého serveru. Zálohy pravidelně kopíruj mimo server.

## Aktualizace nové verze

```bash
cd /opt/discord_bot
sudo systemctl start tritonbot-backup.service
sudo systemctl stop tritonbot
git pull
sudo -u tritonbot .venv/bin/python -m pip install -r requirements.txt
sudo -u tritonbot .venv/bin/python -m unittest discover -s tests -p 'test_*.py' -q
sudo systemctl start tritonbot
sudo journalctl -u tritonbot -n 100 --no-pager
```

## První test na Discordu

Použij samostatný testovací server nebo testovací kanál a vyplň `deploy/TESTOVACI_DEPLOY_CHECKLIST.md`. Nejdřív ověř `/panel`, vytvoření akce přes modal, registraci účastníka, stránkování, oprávnění a restart. Mazání zpráv testuj pouze v testovacím kanálu.
