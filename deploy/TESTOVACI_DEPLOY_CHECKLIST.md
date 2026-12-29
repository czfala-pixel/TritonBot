# TritonBot — checklist zkušebního deploye se SQLite

## Testovací údaje

- Server: `______________________________`

- Server ID: `______________________________`

- Testovací kanál: `#______________________________`

- Channel ID: `______________________________`

- Datum: `______________________________`

- Verze/commit: `______________________________`

- Časová zóna serveru: `______________________________`

- Host/instance: `______________________________`

## P1 — blokátory spuštění a bezpečnost

- [ ] Token není v Git repozitáři, logu ani tomto checklistu.

- [ ] `.env` nebo systemd EnvironmentFile má bezpečná oprávnění.

- [ ] Bot běží pod samostatným účtem, ne pod rootem.

- [ ] `DISCORD_GUILD_ID` ukazuje na testovací server.

- [ ] Bot má zapnutý Server Members Intent.

- [ ] Bot má oprávnění View Channel, Send Messages, Embed Links a Read Message History.

- [ ] Pro časovače má bot Send Messages.

- [ ] Pro úklid má bot Manage Messages.

- [ ] Pro automatickou roli má bot Manage Roles a role je pod nejvyšší rolí bota.

- [ ] `data/discord_bot.sqlite3` existuje a je zapisovatelná účtem bota.

- [ ] `PRAGMA integrity_check` vrací `ok`.

- [ ] Existuje záloha SQLite mimo aktivní databázový soubor.

Výsledek P1: `PASS / FAIL`
Poznámka: `____________________________________________________________`

## Lokální kontrola na serveru

- [ ] `python -m compileall -q main.py admin_web cogs database services views tests` prošlo.

- [ ] `python -m unittest discover -s tests -p "test_*.py" -q` prošlo.

- [ ] Databáze se inicializuje bez chyby.

- [ ] Bot se spustí bez restartovací smyčky.

- [ ] Log neobsahuje token ani neošetřenou traceback chybu.

- [ ] Systemd service má stav `active (running)`, pokud používáš systemd.

- [ ] `tritonbot-admin` má stav `active (running)`, pokud používáš webovou administraci.

- [ ] Administrace naslouchá pouze na `127.0.0.1`, případně je za HTTPS reverzní proxy.

- [ ] Přihlášení funguje a mutující požadavek bez CSRF hlavičky je odmítnut.

Výsledek: `PASS / FAIL`
Poznámka: `____________________________________________________________`

## Synchronizace příkazů

- [ ] Po přihlášení se v logu objeví `Bot je online`.

- [ ] Slash příkazy se synchronizují pro testovací guild.

- [ ] `/panel` je dostupný.

- [ ] `/akce` je dostupný.

- [ ] `/akce-seznam` je dostupný.

- [ ] `/eventy-rozpis` a `/eventy-dnes` jsou dostupné.

- [ ] `/pomoc` a `/pomoc-hledat` jsou dostupné.

- [ ] `/prehled` a `/dovolena` jsou dostupné.

Výsledek: `PASS / FAIL`
Poznámka: `____________________________________________________________`

## Modal a tlačítkový panel

- [ ] `/panel` odešle hlavní embed s tlačítky.

- [ ] Tlačítko **Akce** otevře podpanel.

- [ ] Tlačítko **Vytvořit akci** otevře modal.

- [ ] Modal odmítne neplatný čas.

- [ ] Modal odmítne nečíselnou nebo nulovou kapacitu.

- [ ] Modal odmítne akci v minulosti.

- [ ] Platný modal vytvoří záznam v SQLite.

- [ ] Po vytvoření akce se odešle embed s tlačítky `Jdu`, `Možná`, `Nejdu`.

- [ ] Embed akce obsahuje správný název, čas a kapacitu.

- [ ] Tlačítka registrace fungují běžnému členovi.

- [ ] Opakované kliknutí změní odpověď bez duplicitního záznamu.

- [ ] Plná kapacita odmítne další volbu `Jdu`.

- [ ] Tlačítko **Eventy** zobrazí dnešní i nejbližší eventy.

- [ ] Tlačítko **Moje údaje** zobrazí vlastní přehled.

- [ ] Tlačítko **Nastavit dovolenou** otevře modal a uloží validní dovolenou.

- [ ] Tlačítko **Herní nápověda** otevře select menu.

- [ ] Vyhledávání nápovědy vrátí výsledek i prázdný stav.

Výsledek: `PASS / FAIL`
Poznámka: `____________________________________________________________`

## Stránkování

- [ ] V databázi nebo testovacím toku existuje alespoň 6 nadcházejících akcí.

- [ ] Seznam zobrazí první stránku s nejvýše 5 akcemi.

- [ ] **Další** zobrazí další stránku.

- [ ] **Předchozí** se na první stránce deaktivuje.

- [ ] Na poslední stránce se **Další** deaktivuje.

- [ ] **Zavřít** odstraní ovládací tlačítka.

- [ ] Dlouhé názvy a časy nepřekročí limity Discord embedů.

Výsledek: `PASS / FAIL`
Poznámka: `____________________________________________________________`

## Oprávnění

| Funkce | Administrátor | Běžný člen | Očekávání | Výsledek |
| --- | --- | --- | --- | --- |
| `/panel` | ANO | ANO | Dostupný | `PASS / FAIL` |
| Registrace na akci | ANO | ANO | Dostupná | `PASS / FAIL` |
| Moje údaje | ANO | ANO | Pouze vlastní data | `PASS / FAIL` |
| Administrace panelu | ANO | NE | Soukromá chyba pro člena | `PASS / FAIL` |
| `/dochazka` | ANO | NE | Pouze Spravovat server | `PASS / FAIL` |
| `/poplatek` | ANO | NE | Pouze Spravovat server | `PASS / FAIL` |
| `/triton-propojit` | ANO | NE | Pouze Spravovat server | `PASS / FAIL` |
| `/uvitani-nastavit` | ANO | NE | Pouze Spravovat server | `PASS / FAIL` |
| `/eventy-nastavit` | ANO | NE | Pouze Spravovat server | `PASS / FAIL` |

Poznámka: `____________________________________________________________`

## Persistentní views a restart

- [ ] Aktivní akce existuje před restartem.

- [ ] Byla vytvořena záloha SQLite před restartem.

- [ ] Bot se korektně zastaví a znovu spustí.

- [ ] Po restartu zůstane hlavní panel aktivní.

- [ ] Po restartu fungují tlačítka `Jdu`, `Možná`, `Nejdu` u staré aktivní akce.

- [ ] Po restartu se neodešle duplicitní časované upozornění.

- [ ] Záznamy účastníků zůstanou zachované.

- [ ] Zrušená nebo ukončená akce nemá aktivní registrační tlačítka.

Výsledek: `PASS / FAIL`
Poznámka: `____________________________________________________________`

## Časované eventy a úklid

- [ ] Na testovacím kanálu je nastaven `/eventy-nastavit` s krátkým předstihem.

- [ ] Upozornění před eventem přijde právě jednou.

- [ ] Upozornění při začátku přijde právě jednou.

- [ ] Zpráva obsahuje správný název a čas.

- [ ] Doručení se uloží do SQLite.

- [ ] Restart mezi dvěma průchody nevytvoří duplicitu.

- [ ] `/eventy-uklid` se projeví v konfiguraci.

- [ ] Úklid nemaže připnuté zprávy.

- [ ] Úklid řeší ručně smazanou zprávu bez pádu procesu.

Výsledek: `PASS / FAIL`
Poznámka: `____________________________________________________________`

## Záloha a obnova SQLite

- [ ] Skript `deploy/backup_sqlite.py` vytvoří zálohu.

- [ ] Záloha projde `PRAGMA integrity_check`.

- [ ] Po zastavení bota lze obnovit kopii do `data/discord_bot.sqlite3`.

- [ ] Po obnově jsou vidět akce, účastníci a konfigurace timerů.

- [ ] Zálohy jsou uloženy mimo server nebo mimo stejný disk.

Výsledek: `PASS / FAIL`
Poznámka: `____________________________________________________________`

## Závěrečné vyhodnocení

| Oblast | Implementace | Lokální test | Reálný Discord | Zbývá |
| --- | --- | --- | --- | --- |
| Spuštění a konfigurace | 100 % | ___ % | ___ % | ___ |
| SQLite a zálohy | 100 % | ___ % | ___ % | ___ |
| Tlačítka a modaly | 100 % | ___ % | ___ % | ___ |
| Stránkování | 100 % | ___ % | ___ % | ___ |
| Persistentní views | 100 % | ___ % | ___ % | ___ |
| Oprávnění | 100 % | ___ % | ___ % | ___ |
| Časované eventy | 100 % | ___ % | ___ % | ___ |

### P1 — blokátory

- [ ] `____________________________________________________________`

### P2 — před běžným používáním

- [ ] `____________________________________________________________`

### P3 — rozšíření

- [ ] `____________________________________________________________`

**Celkový výsledek:** `PŘIPRAVENO / PŘIPRAVENO S OMEZENÍMI / NEPŘIPRAVENO`
