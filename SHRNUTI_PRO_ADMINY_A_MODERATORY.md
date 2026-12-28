# Herní helper příkazy: přehled pro administrátory a moderátory

## Účel

Helper příkazy přesouvají opakované herní dotazy z hlavního chatu do rychlého vyhledávání. Hráč dostane stručnou odpověď v embedu a moderátoři nemusí opakovaně vysvětlovat stejné základy.

## Aktuálně dostupné příkazy

| Příkaz | Účel | Kdy ho doporučit |
|---|---|---|
| `/pomoc` | Zobrazí podrobnou radu podle tématu | Hráč zná oblast, ale chce celý stručný přehled |
| `/pomoc-hledat` | Vyhledá související témata podle slova | Hráč nezná přesný název tématu |

Příkazy jsou určeny pro běžné hráče. Nevyžadují oprávnění administrátora ani moderátora.

## Dostupný obsah

Helper obsahuje jedenáct oblastí: začátek hry, osvícenství, těžení obsidianu, runy, šerpy, šperky a výbavu, mounty, herbaření, battlepass, mazlíčky a rozložení oken.

Data vycházejí z průvodce **Ingilingibingii Stellaria Guide**. Odpovědi jsou uložené lokálně v botovi, takže běžné použití helperů nezávisí na dostupnosti Google tabulky.

## Jak helper používat v moderaci

Když se hráč ptá na obecné téma, pošli mu příkaz místo dlouhé ruční odpovědi. Pro nejasný dotaz doporuč `/pomoc-hledat` s jedním nebo dvěma klíčovými slovy. Pro celé téma doporuč `/pomoc`.

Příklady odpovědí moderátora:

```text
Zkus `/pomoc-hledat dotaz:obsidian`, bot ti ukáže příslušný návod.
```

```text
K tématu run najdeš celý přehled přes `/pomoc tema:Runy průměr a schopnost`.
```

```text
Pokud řešíš šperky, použij `/pomoc-hledat dotaz:průměr` nebo `schopka`.
```

## Časté nejasnosti, které helper řeší

- Hráči nevědí, zda musí psát dotaz s diakritikou.
- Hráči hledají informace dlouhou větou místo krátkého klíčového slova.
- Hráči zaměňují průměrnou škodu a poškození schopností.
- Hráči se ptají, kdy začít řešit mounta na nemrtvé.
- Hráči neví, zda musí mít dobré bonusy mazlíčka okamžitě.
- Hráči hledají, kdy a kde točit runy.
- Hráči si nejsou jistí, zda je těžení obsidianu důležité i později.

FAQ pro hráče je v dokumentu `DOKUMENTACE_HERNICH_HELPERU.md`.

## Pravidla pro změny obsahu

Při opravě nebo doplnění rady zachovej stručný styl a odděluj ověřená doporučení od osobních tipů. Nové informace nejprve doplň do zdrojové tabulky nebo do schváleného zdroje serveru. Potom aktualizuj lokální data v `services/game_guide_service.py` a přidej test vyhledávání nebo tématu.

Po změně spusť:

```text
.venv\Scripts\python.exe -m unittest discover -s tests -p "test_*.py" -v
.venv\Scripts\python.exe -m compileall -q cogs services tests
```

Po ověření je potřeba restartovat bota a zkontrolovat synchronizaci slash příkazů na testovacím Discord serveru.

## Návrh tří dalších příkazů

### 1. `/postup`

Zobrazí postup podle levelu nebo milníku.

Příklady:

```text
/postup level:50
/postup level:120
/postup level:160
/postup level:175
```

Odpověď by měla ukázat, na co se v daném období zaměřit, jakou výbavu řešit a které aktivity mají prioritu. Pro správné fungování bude potřeba strukturovat průvodce podle levelových hranic.

### 2. `/vybava`

Zobrazí doporučenou výbavu podle herního stylu.

Příklady:

```text
/vybava styl:průměr
/vybava styl:schopka
/vybava styl:pvp
```

Příkaz by soustředil informace o špercích, šerpách, mountovi a bonusech do jedné odpovědi. Aktuální průvodce už obsahuje základ pro průměr a schopku; PVP část by bylo potřeba doplnit o konkrétní doporučení.

### 3. `/drop`

Najde, kde získat konkrétní item nebo materiál.

Příklady:

```text
/drop predmet:obsidian
/drop predmet:Krvežíznivá dýka
/drop predmet:Royal Switcher
```

Příkaz by odpovídal na otázky „kde to získám“ a „k čemu to slouží“. Pro kvalitní výsledky bude potřeba doplnit strukturovaná data o předmětech, bossech, dungeonech, dropu a požadovaném levelu.

## Doporučené pořadí rozšíření

1. `/postup`, protože využije největší část současného průvodce.
2. `/vybava`, protože zkrátí časté dotazy k průměru, schopce a šperkům.
3. `/drop`, protože vyžaduje největší doplnění dat a pravidelnou údržbu.

## Provozní stav

Implementace aktuálních helperů je lokálně otestovaná. Na skutečném Discord serveru je ještě potřeba ověřit načtení nového cogu, synchronizaci slash příkazů a zobrazení embedů běžnému hráči.
