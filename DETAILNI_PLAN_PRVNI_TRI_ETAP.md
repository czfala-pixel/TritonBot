# Podrobný plán prvních tří etap TritonBotu

První tři etapy mají společný cíl: dostat bota z lokálně otestovaného projektu na kontrolovaný testovací Discord server a dodat první nový hráčský příkaz `/postup`. Odhad čisté práce je 12–19 hodin. Největší nejistota není v psaní kódu, ale v přístupech, oprávněních a chování po restartu.

## Etapa 1: spuštění a nasazení

**Odhad čisté práce: 4–6 hodin.**

### Co je hotové

`main.py` už obsahuje loader všech šesti cogů. Při startu načte `.env`, inicializuje SQLite, načte `cogs.events`, `cogs.game_event_timers`, `cogs.game_guide`, `cogs.guild_records`, `cogs.triton` a `cogs.welcome`. Potom synchronizuje slash příkazy.

Připravený je také `requirements.txt`, instalační návod a `.env.example`. Lokální kód prošel 37 unittest testy a kompilací Python modulů.

### Co zbývá udělat

1. Na serveru vytvořit virtuální prostředí a nainstalovat závislosti.
2. Vytvořit Discord aplikaci a bota.
3. Zapnout Server Members Intent.
4. Pozvat bota se scope `bot` a `applications.commands`.
5. Uložit token a Firebase URL do chráněné konfigurace.
6. Spustit nejprve ručně v popředí.
7. Ověřit logy načtení cogů a synchronizaci příkazů.
8. Teprve potom přepnout na systemd.

Pro první ověření je vhodné nastavit `DISCORD_GUILD_ID`. Serverová synchronizace zpřístupní slash příkazy rychleji než globální synchronizace. Po ověření lze proměnnou vynechat nebo ponechat podle provozního záměru.

### Očekávaný výstup

Etapa je dokončená, když se bot přihlásí, všech šest cogů se načte bez výjimky, databáze se vytvoří nebo otevře, slash příkazy se synchronizují a proces po ukončení vypíše čitelný log místo tichého pádu.

### Možné zádrhele

| Zádrhel | Projev | Prevence nebo řešení |
|---|---|---|
| Chybějící nebo neplatný token | `LoginFailure`, případně okamžité ukončení | Token vložit znovu z Developer Portalu. Nikdy ho netisknout do logu. |
| Nezapnutý Members Intent | Uvítání členů nefunguje nebo Discord odmítne gateway připojení | Zapnout intent v Developer Portalu i v kódu. `main.py` už `intents.members = True` nastavuje. |
| Špatné oprávnění bota | Příkaz odpoví chybou nebo bot nepošle embed | Začít na testovacím kanálu a postupně doplnit pouze potřebná oprávnění. |
| Příkazy nejsou vidět | Globální synchronizace se projeví se zpožděním | Pro test použít `DISCORD_GUILD_ID`; zkontrolovat správné ID serveru. |
| Firebase URL se načte pozdě | TRITON používá výchozí URL nebo se synchronizace chová jinak | `.env` načíst před dynamickým načtením cogů. To už `main.py` dělá. |
| Relativní cesta k SQLite | Služba vytvoří databázi v jiném adresáři | Nastavit `WorkingDirectory` na kořen projektu a ověřit vlastníka složky `data/`. |
| Chybějící balíček | `ModuleNotFoundError` při načítání cogu | Instalovat přes stejné `.venv`, které je uvedené v `ExecStart`. |
| Python nebo discord.py mismatch | Chyba při importu nebo API | Použít podporovanou verzi Pythonu a instalovat přes `requirements.txt`. |
| Bot se restartuje ve smyčce | Opakované pády v journalu | Nejdřív spustit `python main.py` ručně, až potom zapnout `systemctl`. |

### Doporučené pořadí ověření

Nejdříve zkontrolovat `compileall` a unittest testy. Potom spustit bota ručně s `LOG_LEVEL=INFO`. Teprve po úspěšném přihlášení vyzkoušet `/pomoc` a `/pomoc-hledat`. Nakonec vypnout proces a ověřit automatický restart systemd služby.

## Etapa 2: reálný Discord test

**Odhad čisté práce: 5–8 hodin.**

### Cíl

Zjistit, zda se lokální předpoklady shodují s Discordem. Lokální unittest testy ověřují služby a datové scénáře. Neověřují ale skutečné gateway připojení, Discord oprávnění, embed limity, tlačítka, persistentní views, časování background tasků ani chování po restartu.

### Testovací podmínky

Použít samostatný testovací server nebo testovací kategorii. Připravit kanál pro eventy, kanál pro uvítání, testovací roli a účet s administrátorským oprávněním. Běžného člena použít pro kontrolu, že administrační příkazy nejsou dostupné neoprávněným uživatelům.

Testovat nejprve s jedním krátkým eventem a s malou kapacitou. Pro timer použít nejbližší čas, aby nebylo nutné čekat celý den. Před testem si uložit aktuální stav databáze a po testu zkontrolovat, zda nevznikly duplicitní reminder deliveries.

### Testovací bloky

| Blok | Co ověřit | Očekávaný výsledek |
|---|---|---|
| Helpery | `/pomoc`, `/pomoc-hledat` s `tezeni` a `těžení` | Stejný relevantní výsledek a čitelný embed |
| Eventy | vytvoření, úprava, zrušení a přihlášení účastníka | Oprávnění, kapacita a stav účastníků sedí |
| Připomínky | reminder před akcí a deduplikace | Jedna připomínka na daný event a typ |
| Timery | rozpis více dnů a automatická zpráva | Správný čas, den a kanál |
| Uvítání | příchod testovacího člena | Zpráva a role podle konfigurace |
| Restart | zastavit a znovu spustit proces | Persistentní funkce se obnoví a tasky se neduplikují |
| Oprávnění | běžný člen versus správce | Administrativní operace jsou chráněné |
| TRITON | propojit účet a zapsat účast | Zápis do správného týdne nebo čitelná chyba |

### Možné zádrhele

Nejčastějším problémem bývá rozdíl mezi oprávněním serveru a oprávněním konkrétního kanálu. Další riziko představuje časová zóna serveru. Timer může být lokálně správný, ale na hostingu běžet v jiné zóně. Proto je nutné testovat skutečný čas zprávy a ne jen hodnotu v databázi.

Po restartu může být problém s persistentními komponentami, pokud se view neregistruje stejným způsobem jako při prvním spuštění. Background task může také po restartu zpracovat stejnou událost vícekrát. Výsledek se ověřuje v databázi i v kanálu.

Firebase může vrátit timeout, `null` nebo jiný formát dat. Test musí ověřit, že bot vrátí uživateli srozumitelnou chybu a nespadne celý proces.

### Kritérium dokončení

Etapa je hotová, když je vyplněný testovací checklist, kritické příkazy byly vyzkoušeny jako správce i běžný člen, proběhl restart bota a nebyly nalezeny duplicitní reminder deliveries ani nekontrolované chyby v journalu.

## Etapa 3: implementace `/postup`

**Odhad čisté práce: 3–5 hodin.**

### Cíl

Příkaz `/postup` má hráči podle levelu vrátit doporučený další krok. Nemá nahrazovat kompletní průvodce. Má rychle odpovědět na otázku, co řešit právě teď.

### Doporučená datová struktura

```python
@dataclass(frozen=True)
class ProgressionStep:
    min_level: int
    max_level: int | None
    title: str
    summary: str
    priorities: tuple[str, ...]
    next_command: str | None = None
```

Milníky jsou podle schváleného návrhu rozdělené na levely 1–49, 50–119, 120–159, 160–174 a 175+. `max_level=None` označuje otevřený poslední interval.

Servisní funkce `get_progression_step(level)` má odmítnout nečíselný nebo záporný level, vybrat právě jeden interval a vrátit stabilní datový objekt. Příkazová vrstva pouze převede objekt do embedu. Tím zůstanou data testovatelná bez Discord klienta.

### Implementační kroky

1. Přidat datový model a konstantní seznam milníků.
2. Implementovat lookup podle levelu.
3. Ošetřit hranice 49/50, 119/120, 159/160 a 174/175.
4. Přidat slash command do `GameGuideCog`.
5. Doplnit embed s levelem, názvem fáze, prioritami a dalším příkazem.
6. Přidat unittest testy pro každou hranici a neplatné vstupy.
7. Aktualizovat dokumentaci, FAQ a seznam příkazů.
8. Otestovat zobrazení na reálném Discordu.

### Možné zádrhele

Největší riziko je nekonzistence mezi milníky a skutečnými daty hry. Proto by texty a priority měly být uloženy na jednom místě a neměly by být kopírované přímo do cogů.

Další problém vznikne u hranic. Level 49 musí patřit do první fáze a level 50 do druhé. Testy musí pokrývat právě hraniční hodnoty, ne jen střed intervalů.

Je také snadné vrátit příliš dlouhou odpověď. Discord embed má omezené rozměry a hráč potřebuje rychlý výsledek. Odpověď by měla ukázat několik priorit a odkázat na další helper příkaz.

### Kritérium dokončení

Etapa je hotová, když `/postup level:49` a `/postup level:50` vrátí různé fáze, všechny hraniční testy procházejí, neplatný vstup dostane srozumitelnou chybu a odpověď se zobrazí správně na Discordu.

## Celkové riziko prvních tří etap

Nejvyšší pravděpodobnost zdržení má etapa 2, protože závisí na dostupnosti testovacího serveru, oprávněních a skutečné konfiguraci Firebase. Etapa 1 je technicky připravená, ale může se zastavit na tokenu, intentech nebo cestách k souborům. Etapa 3 je nejlépe ohraničená a lze ji dokončit paralelně s čekáním na přístupy.
