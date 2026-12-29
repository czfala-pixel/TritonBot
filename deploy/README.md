# Stručný deploy TritonBotu přes `deploy/*.sh`

Návod je určen pro Linux VPS (Ubuntu/Debian) s Pythonem 3.11+ a systemd. Bot používá SQLite, takže není potřeba samostatný databázový server.

## 1. Připrav Discord aplikaci

V Discord Developer Portalu:

1. Vytvoř aplikaci a bota.
2. Zkopíruj token — nikdy ho necommituj do Gitu.
3. Zapni **Server Members Intent**.
4. Vytvoř pozvánku se scopes `bot` a `applications.commands`.
5. Přidej minimálně oprávnění `View Channel`, `Send Messages`, `Embed Links`, `Read Message History` a `Use Application Commands`. Pro konkrétní funkce může být potřeba také `Manage Messages` nebo `Manage Roles`.

## 2. Nahraj projekt na server

Nahraj celý projekt například do `/opt/discord_bot` (bez lokálního `.venv`, `.env`, `__pycache__` a živých SQLite záloh):

```bash
sudo mkdir -p /opt/discord_bot
cd /opt/discord_bot
# zde projekt naklonuj přes git nebo rozbal ZIP
```

Ověř, že existují `main.py`, `requirements.txt` a `deploy/install_server.sh`.

## 3. Spusť instalační skript

Z kořene projektu:

```bash
cd /opt/discord_bot
chmod +x deploy/*.sh
sudo bash deploy/install_server.sh
```

Skript automaticky:

- vytvoří systémového uživatele `tritonbot`,
- vytvoří `.venv` a nainstaluje `requirements.txt`,
- vytvoří `data/` a `backups/`,
- vytvoří `/etc/tritonbot/tritonbot.env` a bezpečně si vyžádá token,
- spustí syntaktickou kontrolu, unit testy a inicializaci SQLite,
- nastaví služby `tritonbot` a `tritonbot-admin`,
- zapne automatický restart a denní zálohu databáze.

Pokud projekt není v `/opt/discord_bot`, spusť instalaci například takto:

```bash
sudo PROJECT_DIR=/srv/tritonbot bash /srv/tritonbot/deploy/install_server.sh
```

Při opakovaném spuštění skript existující tajný soubor nepřepíše.

## 4. Zkontroluj běh

```bash
sudo systemctl status tritonbot --no-pager
sudo journalctl -u tritonbot -n 100 --no-pager
sudo journalctl -u tritonbot -f
```

Administrace běží samostatně na `127.0.0.1:8080`:

```bash
sudo systemctl status tritonbot-admin --no-pager
sudo journalctl -u tritonbot-admin -f
```

Veřejně administraci nevystavuj bez HTTPS reverzní proxy. Podrobný postup je v `deploy/ADMIN_WEB.md`.

## 5. Ověř zálohy

```bash
sudo systemctl status tritonbot-backup.timer --no-pager
sudo systemctl start tritonbot-backup.service
ls -lh /opt/discord_bot/backups
```

Lokální zálohy nejsou ochrana před ztrátou celého VPS — pravidelně je kopíruj mimo server.

## 6. Aktualizace botu

Před aktualizací vytvoř zálohu a zastav službu:

```bash
cd /opt/discord_bot
sudo systemctl start tritonbot-backup.service
sudo systemctl stop tritonbot
sudo -u tritonbot git pull --ff-only
sudo -u tritonbot .venv/bin/python -m pip install -r requirements.txt
sudo -u tritonbot .venv/bin/python -m unittest discover -s tests -p 'test_*.py' -q
sudo systemctl start tritonbot
sudo systemctl status tritonbot --no-pager
```

Při změně administrace restartuj také:

```bash
sudo systemctl restart tritonbot-admin
```

## 7. První test na Discordu

Použij testovací server a ověř alespoň:

- bot je online,
- slash příkazy se zobrazí,
- `/pomoc` nebo `/pomoc-hledat` odpoví,
- `/eventy-rozpis` funguje,
- vytvoření eventu, tlačítka účasti a oprávnění,
- chování po restartu služby,
- časované upozornění a SQLite záloha.

Kompletní checklist je v `deploy/TESTOVACI_DEPLOY_CHECKLIST.md`. Mazání zpráv testuj pouze na testovacím kanálu.

## Přehled skriptů

- `install_server.sh` — kompletní instalace na Linux VPS.
- `run_bot.sh` — ruční spuštění botu z `.env` (vhodné pro lokální test).
- `run_admin.sh` — ruční spuštění webové administrace.
- `backup_sqlite.py` — online záloha a kontrola integrity SQLite.
- `health_check.py` — lokální kontrola konfigurace, importů a databáze.

Token, heslo administrace, session secret ani produkční databázi nevkládej do Gitu.
