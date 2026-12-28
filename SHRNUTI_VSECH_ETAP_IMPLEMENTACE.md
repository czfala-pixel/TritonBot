# Kompletní přehled etap implementace TritonBotu

## Aktuální výchozí stav

TritonBot je přibližně na 65 %. Základní moduly jsou vytvořené, lokální testovací sada má 37 úspěšných testů a projekt prošel kompilací Python modulů. Zbývá ověřit provoz na skutečném Discord serveru, dokončit nové herní helpery a dotáhnout provozní postupy.

Celý plán má šest etap. Etapy 1 až 3 vedou k první použitelné verzi. Etapy 4 až 6 rozšiřují hráčskou hodnotu a zvyšují spolehlivost provozu.

## Přehled všech etap

| Etapa | Téma | Odhad | Stav / výstup |
|---|---|---:|---|
| 1 | Spuštění a nasazení | 4–6 h | `main.py`, závislosti a první připojení |
| 2 | Reálný Discord test | 5–8 h | vyplněný checklist a ověřený provoz |
| 3 | `/postup` | 3–5 h | doporučení dalšího kroku podle levelu |
| 4 | `/vybava` | 4–6 h | doporučení výbavy podle buildu |
| 5 | Akce a TRITON | 6–10 h | stabilnější Firebase a účastní systém |
| 6 | `/drop` a další rozšíření | 8–14 h | vyhledání dropu, bossů a map |
| **Celkem** |  | **30–49 h** | dokončení zbývajících částí |

## Etapy 1 až 3: cesta k první použitelné verzi

### Etapa 1 — spuštění a nasazení

Odhad je 4–6 hodin. `main.py` už načítá `.env`, inicializuje SQLite, načte šest cogů a synchronizuje slash příkazy. Zbývá spustit bota s platným tokenem, ověřit přihlášení, oprávnění, gateway intent a viditelnost slash příkazů.

Největší zádrhele mohou vzniknout u Discord tokenu, Server Members Intent, oprávnění konkrétního kanálu, Firebase konfigurace a pracovního adresáře pro SQLite. Pro test je vhodné použít `DISCORD_GUILD_ID`, protože serverová synchronizace příkazů se projeví rychleji než globální synchronizace.

Výstupem je bot, který se spustí jedním příkazem, načte všechny cogy a vypíše čitelný log o synchronizaci příkazů.

### Etapa 2 — reálný Discord test

Odhad je 5–8 hodin. Testuje se skutečné gateway připojení, oprávnění, embed odpovědi, tlačítka, eventy, připomínky, timery, uvítání, administrační ochrany a chování po restartu.

Testovací server by měl mít samostatný kanál pro eventy, uvítání a administraci. Je potřeba použít účet správce i běžného člena. U timerů se ověřuje skutečná časová zóna hostingu. U reminderů a background tasků se kontroluje, že po restartu nevzniknou duplicity.

Výstupem je vyplněný `TESTOVANI_A_STAV_PROJEKTU.md` a seznam případných oprav před nasazením.

### Etapa 3 — implementace `/postup`

Odhad je 3–5 hodin. Vznikne servisní model `ProgressionStep` s milníky 1–49, 50–119, 120–159, 160–174 a 175+. Funkce `get_progression_step(level)` vybere správnou fázi a příkaz ji zobrazí v embedu.

Rizikem jsou hranice intervalů a nekonzistentní herní data. Testy musí pokrýt zejména levely 49, 50, 119, 120, 159, 160, 174 a 175. Odpověď musí zůstat krátká, aby se hráč rychle dozvěděl priority a případný další příkaz.

Výstupem je první nový helper, který hráči podle levelu řekne, na co se má zaměřit.

## Etapa 4 — implementace `/vybava`

**Odhad: 4–6 hodin.**

### Cíl

Příkaz `/vybava` má zjednodušit rozhodování, jakou výbavu řešit podle herního stylu nebo buildu. Nemá být univerzální encyklopedií všech předmětů. Má poskytovat krátké a praktické doporučení.

### Navržený postup

Nejdříve vznikne datový model `EquipmentGuide`. Ten by měl obsahovat název oblasti, typ buildu, doporučené priority, případné alternativy, poznámku k PVP nebo PVE a zdroj dat. Následně se oddělí varianty „průměr“ a „schopka“, protože hráči mohou řešit jiný typ výbavy podle cíle.

Příkaz by měl mít jednoduchý parametr, například `styl`, `slot` nebo `dotaz`. Odpověď by měla zobrazit doporučení v pořadí priority a upozornit na situace, kdy je potřeba ověřit aktuální pravidla hry.

### Rizika

Největší riziko představují neověřená doporučení. Administrátor nebo zkušený hráč musí schválit obsah před zveřejněním. Další problém může nastat při příliš širokém zadání, například pokud jeden příkaz bude současně řešit PVP, PVE, level, třídu a všechny sloty.

Technické riziko spočívá v aliasování dotazů. „schopka“, „schopky“ a případné varianty bez diakritiky by měly vést na stejný záznam. Datová vrstva proto musí být oddělená od Discord příkazové vrstvy.

### Kritérium dokončení

Etapa je hotová, když existuje schválená datová sada, příkaz vrací odpověď pro hlavní varianty buildu, vyhledávání zvládá aliasy a diakritiku, lokální testy procházejí a odpověď byla ověřena v Discordu.

## Etapa 5 — zpevnění akcí a TRITON-Lobby

**Odhad: 6–10 hodin.**

### Cíl

Tato etapa má ověřit a posílit části, které pracují s externí službou nebo s dlouhodobým stavem. Nejde jen o přidání nové funkce. Cílem je, aby výpadek Firebase nebo restart procesu nepoškodil běžný provoz akcí.

### Hlavní práce

Nejprve se ověří skutečné Firebase spojení, pravidla přístupu, timeouty, odpověď `null` a neočekávaný formát dat. Poté se otestuje propojení Discord účtu s TRITON jménem a zápis účasti do správného týdne.

U akcí se doplní ochrana proti kolidujícím stavům, například dvojímu ukončení nebo změně kapacity pod počet již přihlášených členů. Podle potřeby se přidá ruční ukončení akce, propojení aktivní dovolené s připomínkami a přehled historie účasti.

### Rizika

Největším rizikem je nekonzistence mezi SQLite a Firebase. Pokud se lokální zápis podaří, ale externí zápis selže, uživatel musí dostat jasnou odpověď a administrátor musí mít možnost stav dohledat.

Dalším rizikem je dostupnost Firebase a správná konfigurace jeho pravidel. Testy musí zahrnout timeout, odmítnutí přístupu, poškozená data a opakovaný zápis.

### Kritérium dokončení

Etapa je hotová, když se skutečný Firebase zápis ověří na testovacích datech, výpadek externí služby nesestřelí bota, propojení členů funguje a akce lze bezpečně ukončit nebo opravit.

## Etapa 6 — `/drop` a další datová rozšíření

**Odhad: 8–14 hodin.**

### Cíl

Příkaz `/drop` má hráči odpovědět, kde získat předmět nebo materiál. Navazující lookup příkazy mohou řešit bosse, mapy, dungeony nebo elementy. Tato etapa je nejdelší, protože vyžaduje nejen kód, ale také kvalitní a průběžně udržovaná data.

### Navržená datová struktura

Datový model by měl rozlišovat minimálně předmět, zdroj dropu, typ zdroje, mapu nebo dungeon, podmínku a poznámku. Praktická varianta může vypadat takto:

```python
@dataclass(frozen=True)
class DropEntry:
    item_name: str
    source_name: str
    source_type: str
    location: str | None
    requirement: str | None
    aliases: tuple[str, ...]
    note: str | None = None
```

Data by měla být oddělená od cogu. Vyhledávací služba může používat stejnou normalizaci jako `game_guide_service`, aby fungovala diakritika i aliasy.

### Hlavní práce

Nejdříve se schválí první omezený datový vzorek. Potom se implementuje `/drop predmet:...`, testy přesných názvů, aliasů a neznámých dotazů. Až poté se rozšiřuje dataset a přidávají lookup příkazy pro bossy nebo mapy.

### Rizika

Rizikem je zastaralá nebo neúplná datová sada. Bot může vrátit technicky správný formát, ale hráči poskytne špatnou radu. Každý záznam by proto měl mít vlastníka nebo zdroj a měl by být aktualizovatelný bez úprav příkazového kódu.

Další riziko je příliš velký počet výsledků. Odpověď musí mít limit a případně nabídnout další filtrování podle mapy, bosse nebo typu zdroje.

### Kritérium dokončení

Etapa je hotová, když `/drop` vrací ověřené výsledky pro první datovou sadu, zvládá aliasy a diakritiku, testuje neznámé dotazy a dokumentace obsahuje pravidla údržby dat.

## Doporučené pořadí po první verzi

Po dokončení etap 1–3 doporučuji pořadí `/vybava`, zpevnění akcí a TRITON, a teprve potom `/drop`. Důvodem je závislost na kvalitě dat. `/drop` bude mít největší hodnotu až ve chvíli, kdy bude jasné, kdo bude data aktualizovat.

Celý rozsah zbývající práce je odhadovaný na 30–49 hodin. Nejrychlejší cesta k prvnímu použití je 12–19 hodin pro etapy 1–3. Největší provozní nejistotu má etapa 5. Největší objem datové práce má etapa 6.

## Konečná definice dokončení

Projekt lze označit za připravený k běžnému provozu, pokud se bot spustí bez ručních zásahů v kódu, všechny cogy se načtou, slash příkazy se synchronizují, testovací server projde checklistem, background tasky fungují po restartu, TRITON má otestované chybové stavy, dokumentace odpovídá funkcím a tajné hodnoty nejsou v repozitáři.
