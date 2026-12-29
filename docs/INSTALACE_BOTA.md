# Instalace a spuštění Discord bota

Pro zkušební deploy se SQLite použij také `deploy/DEPLOY_SQLITE.md` a vyplň `deploy/TESTOVACI_DEPLOY_CHECKLIST.md`. SQLite databáze se vytváří v `data/discord_bot.sqlite3`; před restartem nebo aktualizací ji zálohuj skriptem `deploy/backup_sqlite.py`.

## 1. Co je potřeba

Připrav server s Pythonem 3.11 nebo novějším, Git nebo ZIP kopii projektu, Discord aplikaci s botem a přístup do testovacího Discord serveru.

Bot používá SQLite, takže pro základní provoz není potřeba samostatný databázový server. TRITON-Lobby používá Firebase URL z `.env`.

## 2. Vytvoření Discord aplikace

1. Otevři Discord Developer Portal.
2. Vytvoř novou aplikaci.
3. Na stránce **Bot** vytvoř uživatele bota.
4. Zkopíruj token a ulož ho pouze do `.env` na serveru.
5. V části **Privileged Gateway Intents** zapni **Server Members Intent**, protože uvítací cog reaguje na příchod člena.
6. V OAuth2 vytvoř pozvánku se scope `bot` a `applications.commands`.
7. Přidej oprávnění podle používaných funkcí:
   - View Channel,
   - Send Messages,
   - Embed Links,
   - Read Message History,
   - Manage Messages pro automatický úklid,
   - Manage Roles pro uvítací roli, pokud ji bot přiřazuje.

Token nikdy nevkládej do Git repozitáře, dokumentace ani veřejného chatu.

## 3. Nahrání projektu na server

Na serveru klonuj projekt nebo nahraj ZIP a přejdi do jeho složky:

```bash
git clone <URL_REPOZITARE> discord_bot
cd discord_bot
```

Pokud projekt nahráváš ZIP souborem, rozbal ho a použij jeho kořenovou složku.

## 4. Vytvoření virtuálního prostředí

Linux/macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Windows PowerShell:

```powershell
py -3 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## 5. Konfigurace `.env`

Zkopíruj ukázkovou konfiguraci:

Linux/macOS:

```bash
cp .env.example .env
```

Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Doplň hodnoty:

```dotenv
DISCORD_TOKEN=sem_patří_token_bota
TRITON_FIREBASE_URL=https://triton-dungeon-default-rtdb.europe-west1.firebasedatabase.app

# Volitelné: ID testovacího serveru pro okamžitou synchronizaci slash příkazů
DISCORD_GUILD_ID=123456789012345678

# Volitelné: DEBUG, INFO nebo WARNING
LOG_LEVEL=INFO
```

`DISCORD_GUILD_ID` používej při testování. Bez této hodnoty se příkazy synchronizují globálně, což může trvat déle.

## 6. První kontrola před spuštěním

```bash
python -m compileall -q cogs database services views tests
python -m unittest discover -s tests -p "test_*.py" -v
```

Databázi můžeš ručně inicializovat také takto:

```bash
python -m database.connection
```

## 7. Spuštění bota a webové administrace

```bash
python main.py
```

Po úspěšném startu se v logu zobrazí načtené cogy, počet synchronizovaných slash příkazů a účet, pod kterým je bot online.

Webová administrace se spouští odděleně:

```bash
./deploy/run_admin.sh
```

Při lokálním provozu otevři `http://127.0.0.1:8080`. Administrace sdílí SQLite databázi s botem a poskytuje přehled akcí, účastníků, timerů, health check, ruční zálohu a bezpečné zrušení nebo smazání akce. Kompletní popis je v `deploy/ADMIN_WEB.md`.

Očekávané cogy:

- `cogs.events`
- `cogs.game_event_timers`
- `cogs.game_guide`
- `cogs.guild_records`
- `cogs.triton`
- `cogs.welcome`

## 8. Ověření na Discordu

Po přihlášení bota otestuj nejprve:

```text
/pomoc tema:Začátek hry
/pomoc-hledat dotaz:tezeni
/eventy-rozpis
```

Potom ověř administrační funkce:

```text
/eventy-nastavit kanal:#eventy predstih:1 uklid:1
```

Nakonec projdi checklist v `TESTOVANI_A_STAV_PROJEKTU.md`. Mazání zpráv testuj pouze v testovacím kanálu.

## 9. Dlouhodobé spuštění na Linuxu přes systemd

Vytvoř službu `/etc/systemd/system/tritonbot.service` a uprav cesty podle umístění projektu:

```ini
[Unit]
Description=TritonBot Discord bot
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
User=tritonbot
WorkingDirectory=/opt/discord_bot
ExecStart=/opt/discord_bot/.venv/bin/python /opt/discord_bot/main.py
Restart=on-failure
RestartSec=10
Environment=PYTHONUNBUFFERED=1

[Install]
WantedBy=multi-user.target
```

Potom spusť:

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now tritonbot
sudo systemctl status tritonbot
journalctl -u tritonbot -f
```

## 10. Zálohy a bezpečnost

Pravidelně zálohuj `data/discord_bot.sqlite3`. Záloha nesmí obsahovat veřejně sdílený token. `.env` ponech mimo Git a ověř, že je uvedený v `.gitignore`.

Při změnách kódu nejdřív zastav nebo restartuj službu, spusť testy a potom ověř slash příkazy na testovacím serveru.

## 11. Doporučená bezpečnější varianta systemd

Základní služba výše je vhodná pro první test. Pro běžný provoz doporučuji oddělit tajné hodnoty od projektu a použít samostatného systémového uživatele bez shellu:

```bash
sudo useradd --system --home /opt/discord_bot --shell /usr/sbin/nologin tritonbot
sudo mkdir -p /etc/tritonbot
sudo chown -R root:tritonbot /opt/discord_bot
sudo chown -R tritonbot:tritonbot /opt/discord_bot/data
sudo chmod 750 /opt/discord_bot/data
```

Vytvoř `/etc/tritonbot/tritonbot.env` a vlož do něj token a Firebase URL. Soubor nesmí být čitelný běžnými uživateli:

```bash
sudo install -o root -g root -m 600 /dev/null /etc/tritonbot/tritonbot.env
sudoedit /etc/tritonbot/tritonbot.env
```

Obsah souboru:

```dotenv
DISCORD_TOKEN=sem_patří_token_bota
TRITON_FIREBASE_URL=https://triton-dungeon-default-rtdb.europe-west1.firebasedatabase.app
DISCORD_GUILD_ID=
LOG_LEVEL=INFO
```

V produkčním provozu pak token nemaž jen z `.env` v projektu. `.env` nepoužívej vůbec, případně ho ponech prázdný a udržuj tajné hodnoty pouze v `/etc/tritonbot/tritonbot.env`. `load_dotenv()` v `main.py` načte systémové proměnné z `EnvironmentFile` a výchozí `.env` je nepřepíše.

Vytvoř `/etc/systemd/system/tritonbot.service` s omezením oprávnění:

```ini
[Unit]
Description=TritonBot Discord bot
Wants=network-online.target
After=network-online.target
StartLimitIntervalSec=60
StartLimitBurst=5

[Service]
Type=simple
User=tritonbot
Group=tritonbot
WorkingDirectory=/opt/discord_bot
EnvironmentFile=/etc/tritonbot/tritonbot.env
Environment=PYTHONUNBUFFERED=1
ExecStart=/opt/discord_bot/.venv/bin/python /opt/discord_bot/main.py
Restart=on-failure
RestartSec=10
UMask=0077

# Proces nepotřebuje root, zařízení ani změnu síťové konfigurace.
NoNewPrivileges=true
PrivateTmp=true
PrivateDevices=true
ProtectHome=true
ProtectSystem=strict
ReadWritePaths=/opt/discord_bot/data
ProtectKernelTunables=true
ProtectKernelModules=true
ProtectKernelLogs=true
ProtectControlGroups=true
ProtectClock=true
ProtectHostname=true
RestrictSUIDSGID=true
RestrictNamespaces=true
RestrictRealtime=true
LockPersonality=true
RemoveIPC=true
KeyringMode=private
RestrictAddressFamilies=AF_UNIX AF_INET AF_INET6
SystemCallArchitectures=native
CapabilityBoundingSet=

[Install]
WantedBy=multi-user.target
```

`ProtectSystem=strict` udělá celý systém souborů pouze pro čtení. `ReadWritePaths` proto povoluje zápis pouze do databázové složky. Pokud bot později začne zapisovat uploady nebo cache jinam, musí se tato cesta přidat vědomě, ne vypnutím celého hardeningu.

Po změně služby ověř konfiguraci a spusť ji:

```bash
sudo systemd-analyze verify /etc/systemd/system/tritonbot.service
sudo systemctl daemon-reload
sudo systemctl enable --now tritonbot
sudo systemctl status tritonbot
journalctl -u tritonbot -f
```

## 12. Bezpečnostní kontrola před produkcí

- Token není v Git repozitáři, v logu ani v dokumentaci.
- `/etc/tritonbot/tritonbot.env` má režim `600`.
- Projekt a virtuální prostředí jsou čitelné pro `tritonbot`, ale nejsou zapisovatelné běžným účtem služby.
- Zapisovatelná je pouze databázová složka `data/`.
- Služba běží pod `tritonbot`, nikoli pod rootem.
- `systemd-analyze verify` nehlásí chybu.
- Po restartu se ověří připojení, synchronizace příkazů a absence nekonečné restartovací smyčky.
- SQLite databáze má pravidelné zálohy mimo adresář s běžícím procesem.
- Discord bot má pouze oprávnění potřebná pro skutečně používané funkce.
