# Lokální health check

Spusť z kořene projektu ve stejném virtuálním prostředí jako bot:

```bash
.venv/bin/python deploy/health_check.py
```

Na Windows:

```powershell
.venv\Scripts\python.exe deploy/health_check.py
```

Kontrola ověřuje:

- zda je nastaven `DISCORD_TOKEN` bez výpisu jeho hodnoty,
- zda lze inicializovat SQLite a zda `PRAGMA integrity_check` vrací `ok`,
- zda lze importovat discord.py, cogy a persistentní event view.

Pro monitoring použij strojově čitelný výstup:

```bash
.venv/bin/python deploy/health_check.py --json
```

Exit code `0` znamená zdravý stav, `1` znamená problém. Health check neověřuje gateway připojení ani skutečná Discord oprávnění; ta patří do `deploy/TESTOVACI_DEPLOY_CHECKLIST.md`.
