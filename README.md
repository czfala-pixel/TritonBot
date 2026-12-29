# TritonBot

Python Discord bot pro správu herní komunity. Projekt obsahuje Discord slash příkazy, persistentní tlačítkové panely, eventy s účastí, časované herní eventy, uvítání nových členů, herní nápovědu, SQLite úložiště a webovou administraci.

## Co je v aktuální verzi

- Discord bot postavený na `discord.py 2.x`.
- Slash příkazy synchronizované okamžitě na testovací guild přes `DISCORD_GUILD_ID`.
- Eventy: vytvoření, účast `Jdu/Možná/Nejdu`, kapacita, připomínky, zrušení a úklid.
- Persistentní views, které se obnoví po restartu procesu.
- Časované eventy s deduplikací doručení uloženou v SQLite.
- Webová administrace na `http://127.0.0.1:8080`: přehled, filtry eventů, detail, zrušení/smazání, timer konfigurace, health check a SQLite záloha.
- Administrace používá podepsanou HttpOnly session cookie, CSRF ochranu, rate-limit přihlášení a bezpečnostní hlavičky.
- Linux deployment přes systemd a denní zálohovací timer.

## Rychlý start lokálně

Požadavky: Python 3.11 nebo novější, Discord aplikace s botem a testovací Discord server.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
cp .env.example .env
python -m compileall -q main.py admin_web cogs database services views tests
python -m unittest discover -s tests -p "test_*.py" -v
```

Do `.env` vlož skutečný token a tajné údaje administrace:

```dotenv
DISCORD_TOKEN=...
DISCORD_GUILD_ID=123456789012345678
ADMIN_USERNAME=admin
ADMIN_PASSWORD=dlouhe-unikatni-heslo
WEB_SESSION_SECRET=nahodny-retazec-delsi-nez-24-znaku
WEB_HOST=127.0.0.1
WEB_PORT=8080
WEB_COOKIE_SECURE=0
```

Bot a administrace se spouštějí jako dva procesy:

```bash
python main.py
# v druhém terminálu
./deploy/run_admin.sh
```

Administrace je lokálně dostupná na `http://127.0.0.1:8080`. Produkčně ji nevystavuj přímo do internetu; použij nginx/Caddy s HTTPS a nastav `WEB_COOKIE_SECURE=1`.

## Instalace na Linux VPS

Nejjednodušší kompletní instalace z kořene projektu:

```bash
sudo bash deploy/install_server.sh
```

Instalátor vytvoří uživatele `tritonbot`, virtuální prostředí, tajný soubor `/etc/tritonbot/tritonbot.env`, systemd služby pro bota a administraci a denní SQLite backup timer. Pokud je env soubor nový, skript si bezpečně vyžádá token, heslo a session secret. Projekt může být i mimo `/opt/discord_bot`; služba administrace použije skutečnou cestu z `PROJECT_DIR`.

Po instalaci:

```bash
sudo systemctl status tritonbot tritonbot-admin --no-pager
sudo journalctl -u tritonbot -f
sudo journalctl -u tritonbot-admin -f
sudo systemctl status tritonbot-backup.timer --no-pager
```

Před aktualizací vytvoř zálohu:

```bash
sudo systemctl start tritonbot-backup.service
```

Při podrobné instalaci, OAuth pozvánce, oprávněních Discordu, nginxu, obnově databáze a testech použij [docs/INSTALACE_BOTA.md](docs/INSTALACE_BOTA.md), [deploy/ADMIN_WEB.md](deploy/ADMIN_WEB.md) a [deploy/TESTOVACI_DEPLOY_CHECKLIST.md](deploy/TESTOVACI_DEPLOY_CHECKLIST.md).

## Discord oprávnění

Základní oprávnění jsou `View Channel`, `Send Messages`, `Embed Links`, `Read Message History` a `Use Application Commands`. Pro uvítací roli je potřeba `Manage Roles`, pro úklid zpráv `Manage Messages`. V Developer Portalu zapni `Server Members Intent`, protože bot reaguje na příchod člena.

## Bezpečnost

Token, heslo administrace, session secret a Firebase URL patří pouze do `.env` nebo do `/etc/tritonbot/tritonbot.env` s režimem `600`. Necommituj živou SQLite databázi ani zálohy. Webový server ve výchozím nastavení poslouchá pouze na localhostu. Před veřejným přístupem použij HTTPS reverzní proxy, IP allow-list nebo VPN.

## Stav ověření

Lokálně ověřeno: `python -m compileall` a 49 unit testů (`OK`). Ověření slash příkazů, oprávnění, persistentních views a časovačů na skutečném Discord serveru je nutné provést podle checklistu, protože vyžaduje přístup k Discord API a testovací guild.
