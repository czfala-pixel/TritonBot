# TritonBot webová administrace

Administrace běží jako samostatný proces na stejném VPS jako Discord bot a sdílí s ním SQLite databázi. Bot a web se proto restartují nezávisle.

## Lokální spuštění

Do `.env` doplň:

```dotenv
ADMIN_USERNAME=admin
ADMIN_PASSWORD=dlouhe-silne-heslo
WEB_SESSION_SECRET=nahodny-retazec-alespon-24-znaku
WEB_HOST=127.0.0.1
WEB_PORT=8080
# 1 pouze při přístupu přes HTTPS reverzní proxy
WEB_COOKIE_SECURE=0
```

Heslo ani session secret nikdy nevkládej do Gitu.

```bash
./deploy/run_admin.sh
```

Administrace bude dostupná na `http://127.0.0.1:8080`.

## VPS instalace

`deploy/install_server.sh` při nové instalaci:

- vytvoří samostatné `tritonbot-admin.service`,
- vyžádá si přihlašovací údaje administrace,
- spustí web pouze na `127.0.0.1:8080`,
- ponechá databázi a zálohy přístupné uživateli `tritonbot`,
- zapne automatický restart webu přes systemd.

Kontrola služby:

```bash
sudo systemctl status tritonbot-admin
sudo journalctl -u tritonbot-admin -f
```

Pro přístup z internetu použij reverzní proxy, například nginx, s HTTPS a případně další IP allow-list ochranou. Webový proces není záměrně vystaven přímo na veřejném rozhraní.

## Aktuální funkce

- přihlášení administrátora přes podepsanou HttpOnly session cookie,
- CSRF ochrana všech mutujících endpointů (zrušení/smazání akce, záloha, logout),
- rate-limit neúspěšných přihlášení podle IP adresy,
- bezpečnostní hlavičky, limit velikosti JSON požadavku a `Cache-Control: no-store`,
- přehled aktivních akcí, účastníků, timerů a doručení,
- seznam akcí s filtrem podle stavu,
- zrušení a trvalé smazání akce s potvrzením v prohlížeči,
- přehled konfigurace timerů,
- nastavení a vypnutí timerů pro konkrétní server a kanál,
- ukončení aktivní akce z webu,
- přehled a mazání uložených narozenin uživatelů,
- nastavení a vypnutí narozeninového kanálu,
- ruční vyvolání dnešních narozeninových přání přes frontu zpracovanou botem,
- metriky narozeninových uživatelů a aktivních narozeninových kanálů,
- SQLite health check,
- ruční SQLite záloha.

API je implementované ve `admin_web/server.py` a rozhraní v `admin_web/static/index.html`. Server používá pouze standardní knihovnu Pythonu a `python-dotenv`, takže nevyžaduje FastAPI, Node ani další runtime.

## Provozní bezpečnost

Administrace je určena pro VPS za HTTPS reverzní proxy. Proces standardně naslouchá jen na `127.0.0.1`, takže ho nevystavuj přímo do internetu. Při použití nginxu nebo Caddy nastav HTTPS a změň `WEB_COOKIE_SECURE=1`; reverzní proxy musí zachovat cookies a směrovat pouze na lokální port administrace.

MVP používá jeden účet z proměnných `ADMIN_USERNAME` a `ADMIN_PASSWORD`. Pro více administrátorů, role a auditní log je vhodné nasadit databázové účty s hashovanými hesly. Tajné hodnoty nikdy nevkládej do Gitu ani do systemd unit souboru.

### Doporučené zabezpečení

- Nech `WEB_HOST=127.0.0.1`; tím nebude administrace přímo dostupná z internetu.
- Pro vzdálený přístup použij nginx nebo Caddy s HTTPS a reverzní proxy na `127.0.0.1:8080`.
- Nastav dlouhé náhodné `ADMIN_PASSWORD` a `WEB_SESSION_SECRET` alespoň na 24 znaků.
- Za HTTPS nastav `WEB_COOKIE_SECURE=1`; cookie je HttpOnly a SameSite=Lax.
- Na firewallu povol pouze port HTTPS reverse proxy, nikoli port 8080.
- Administrace má CSRF ochranu, rate-limit přihlášení a bezpečnostní HTTP hlavičky, ale stále ji nevystavuj přímo přes HTTP.

Ruční přání se spouští tlačítkem **Odeslat dnešní přání**. Web pouze uloží požadavek do fronty; vlastní odeslání přes Discord API provádí bot.

## Aktualizace

```bash
cd /opt/discord_bot
sudo -u tritonbot git pull --ff-only
sudo systemctl restart tritonbot tritonbot-admin
sudo systemctl status tritonbot tritonbot-admin --no-pager
```

Před aktualizací vytvoř zálohu (`sudo systemctl start tritonbot-backup.service`) a po restartu projdi testovací checklist v `deploy/TESTOVACI_DEPLOY_CHECKLIST.md`.
