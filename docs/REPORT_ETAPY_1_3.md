# TritonBot — report etap 1–3

Datum kontroly: 28. 12. 2026 21:48 CET  
Prostředí: Windows desktop, pracovní kopie `discord_bot`  
Rozsah: lokální stabilizace, SQLite, persistentní views, timery, oprávnění a příprava deploye.

## Výsledek lokální kontroly

- **PASS** `python -m compileall -q main.py cogs database services views tests`
- **PASS** `python -m unittest discover -s tests -p "test_*.py" -v` — 47 testů
- **PASS** SQLite `PRAGMA integrity_check` — `ok`
- **PASS** online SQLite backup do dočasného adresáře; kopie prošla integrity check
- **PASS** health check po doplnění `deploy/health_check.py`
- **PASS** `.env` není sledován Gitem a token nebyl zapisován do reportu ani logu

## Stav podle etap

### Etapa 1 — stabilizace serveru

| Operace | Stav | Poznámka |
|---|---|---|
| Zkušební deploy na samostatný Discord server | Připraveno, neověřeno | Je připraven Linux instalační skript a checklist; chybí provedení na konkrétním testovacím serveru. |
| Ověření systemd restartu | Připraveno, neověřeno | `deploy/tritonbot.service` používá `Restart=on-failure`; systemd není dostupný na tomto Windows prostředí. |
| SQLite záloha a obnova | Lokálně ověřeno | Backup API a integrity check prošly; obnova na cílovém VPS ještě nebyla provedena. |
| Persistentní tlačítka po restartu | Implementováno, lokálně částečně ověřeno | `CommandPanelView` a aktivní `EventView` se registrují při načtení cogů; skutečný klik po restartu vyžaduje Discord API. |
| Časová zóna a timery | Lokálně ověřeno | Pokryty hranice dnů, týdnů, fází a deduplikace; reálný čas procesu/serveru ještě ověřit na VPS. |
| Oprávnění člena/admina | Lokálně ověřeno | Testy pokrývají přístup autora, `manage_guild` a jiný guild; Discord UI oprávnění ještě ověřit na serveru. |

### Etapa 2 — lepší administrace

Administrátorský panel, select menu, modaly, validace, potvrzení před smazáním a oddělení oprávnění jsou implementované v kódu a lokálně testované. Reálné vykonání slash příkazů a interakcí přes Discord zatím není ověřené.

### Etapa 3 — přehledy a automatizace

Implementované jsou osobní přehledy, docházka, poplatky, dovolené, herní rozpisy, připomínky a deduplikace doručení. CSV export, plná historie akcí, měsíční report a externí monitoring nejsou v aktuální kopii implementované. Doplněn je pouze lokální health check pro dohled nad procesem a databází.

## Checklist pro skutečný test

- [ ] Vyplnit `deploy/TESTOVACI_DEPLOY_CHECKLIST.md` na samostatném Discord serveru.
- [ ] Nastavit `DISCORD_GUILD_ID` na testovací guild.
- [ ] Ověřit Server Members Intent a kanálová oprávnění.
- [ ] Na Linux VPS spustit `deploy/install_server.sh` a ověřit `systemctl status tritonbot`.
- [ ] Vytvořit testovací akci, zapsat účastníka, restartovat service a znovu kliknout na tlačítko.
- [ ] Ověřit, že timer po restartu nedoručí stejnou zprávu podruhé.
- [ ] Zastavit bota, obnovit SQLite kopii a ověřit zachování akcí, účastníků a konfigurace.
- [ ] Ověřit administrátora i běžného člena na Discordu.
- [ ] Ověřit Firebase/TRITON integraci s testovacími daty nebo ji explicitně označit jako nedostupnou.

## Priorita

- **P1:** provést skutečný VPS/systemd deploy, ověřit token/intenty/oprávnění a zálohu mimo server.
- **P2:** dokončit Discord akceptační testy pro modaly, persistentní views, timery a restart.
- **P3:** doplnit CSV export, historii akcí, preference připomínek, měsíční report a externí monitoring.

## Závěrečné hodnocení

| Oblast | Implementace | Lokální test | Reálný Discord | Zbývá |
|---|---:|---:|---:|---|
| Spuštění a konfigurace | 100 % | 100 % | 0 % | VPS/systemd a gateway test |
| SQLite a zálohy | 100 % | 100 % | 0 % | ověřit obnovu na VPS |
| Panel, tlačítka a modaly | 100 % | 100 % | 0 % | Discord UI akceptace |
| Timery a deduplikace | 100 % | 100 % | 0 % | reálný čas a restart |
| Oprávnění | 100 % | 100 % | 0 % | test rolí na serveru |
| Přehledy a automatizace | 65 % | 65 % | 0 % | CSV/historie/report/monitoring |

**Celkový výsledek: PŘIPRAVENO S OMEZENÍMI.** Kód je lokálně stabilizovaný, ale projekt nelze označit za připravený k produkčnímu nasazení bez reálného Discord a Linux/systemd ověření.
