# Aktuální stav projektu TritonBot

## Celkový odhad

| Oblast | Hotovo | Stav |
|---|---:|---|
| Implementované hlavní funkce | přibližně 70 % | Jádro bota existuje, některé části čekají na reálné ověření. |
| Lokální testy | přibližně 85 % | Všech 37 dostupných unittest testů prochází. |
| Ověření na skutečném Discordu | přibližně 10–20 % | Reálný server zatím nebyl kompletně otestovaný. |
| Připravenost k samostatnému spuštění | přibližně 55 % | Chybí hlavní spouštěcí soubor a standardní seznam závislostí. |
| Celkový stav projektu | přibližně 65 % | Dobré funkční jádro, ale ještě ne hotové produkční nasazení. |

## Stav jednotlivých částí

| Část projektu | Hotovo | Co už existuje | Co zbývá |
|---|---:|---|---|
| SQLite databáze a migrace | 90 % | Tabulky pro akce, timery, docházku, poplatky, dovolenou a TRITON propojení. | Ověřit migrace při skutečném restartu a nasazení. |
| Akce a účastníci | 85 % | Vytvoření, úprava, zrušení, smazání, tlačítka, kapacita a účastníci. | Kolize časů, ruční ukončení, historie účasti, propojení s dovolenou. |
| Připomínky akcí | 80 % | Připomínky 30/15 minut a persistentní uložení. | Ověřit na skutečném Discordu včetně restartu. |
| Herní event timery | 90 % kódu | Konfigurace, vypnutí, rozpis, upozornění, deduplikace a úklid. | Ověřit oprávnění, zprávy, mazání a časování na serveru. |
| Docházka, poplatky a dovolená | 85–90 % | Slash příkazy, SQLite operace a unit testy. | Reálné Discord oprávnění a napojení dovolené na akce. |
| Uvítací zprávy a role | 85 % | Konfigurace, vypnutí a listener příchodu člena. | Otestovat role a oprávnění na serveru. |
| TRITON-Lobby integrace | 60–65 % | Propojení členů, zápis hodnot a unit testy. | Firebase test, chybové stavy, produkční ověření a Git zařazení. |
| Herní helper `/pomoc` | 90 % | 11 témat, embed odpovědi, aliasy a diakritika. | Načíst cog v hlavním runneru a otestovat slash příkazy. |
| Herní helper `/pomoc-hledat` | 90 % | Lokální vyhledávání, aliasy a unit testy. | Ověřit pořadí výsledků na Discordu. |
| Návrh `/postup` | 35 % | Datový návrh, milníky, embed a testovací návrh. | Implementace v service, cog, testy a Discord ověření. |
| Návrh `/vybava` | 20 % | Návrh datového modelu a stylů průměr/schopka/PVP. | Doplnit data a implementovat příkaz. |
| Návrh `/drop` | 15 % | Návrh datového modelu a první seznam položek. | Doplnit data o bossech a dungeonech a implementovat vyhledávání. |
| Dokumentace hráčů | 85 % | Helper dokumentace, FAQ a příklady použití. | Aktualizovat po implementaci nových příkazů. |
| Dokumentace administrátorů | 75 % | Shrnutí helperů, pravidla změn a návrhy dalších příkazů. | Doplnit skutečné výsledky testů z Discordu. |
| Spouštění a nasazení | 25–30 % | Virtuální prostředí a funkční moduly. | `main.py`/`bot.py`, načítání cogů, závislosti, start instrukce. |

## Co je ověřeno lokálně

- Syntaxe adresářů `cogs`, `services` a `tests` prochází přes `compileall`.
- Všech 37 dostupných unittest testů prošlo.
- Vyhledávání `tezeni` i `těžení` vrací téma Těžení obsidianu.
- Nový `GameGuideCog` se dá importovat a obsahuje 11 voleb témat.
- Databázové servisní vrstvy pro existující funkce procházejí testy.

## Zbývající úkoly podle priority

### P1 — nutné před reálným používáním

- [ ] Vytvořit hlavní `main.py` nebo `bot.py`.
- [ ] Načíst všechny cogy včetně `game_guide.py`, `game_event_timers.py` a TRITON cogu.
- [ ] Přidat `requirements.txt` nebo `pyproject.toml`.
- [ ] Popsat instalaci, `.env` a spuštění.
- [ ] Otestovat základní tok bota na reálném Discord serveru.

### P2 — důležité pro běžný provoz

- [ ] Otestovat herní timery a akce po restartu.
- [ ] Ověřit oprávnění a mazání zpráv.
- [ ] Otestovat TRITON-Lobby na reálné Firebase databázi.
- [ ] Implementovat `/postup`.
- [ ] Implementovat `/vybava` pro průměr a schopku.
- [ ] Doplnit ochranu proti kolidujícím akcím.
- [ ] Propojit dovolenou s připomínkami akcí.

### P3 — rozšíření

- [ ] Doplnit PVP data pro `/vybava`.
- [ ] Implementovat `/drop` se strukturovanými daty.
- [ ] Přidat ruční ukončení a historii akcí.
- [ ] Přidat lookup příkazy pro bossy, mapy a elementy.
- [ ] Přidat žebříček, ankety, logování a narozeninová přání.

## Nejbližší doporučený postup

1. Doplnit hlavní spouštěcí soubor a načítání cogů.
2. Přidat závislosti a spouštěcí dokumentaci.
3. Implementovat `/postup` podle `NAVRH_PRIKAZU_POSTUP.md`.
4. Otestovat helpery, event timery a akce na testovacím Discordu.
5. Implementovat `/vybava` pro průměr a schopku.
6. Teprve potom připravit datový základ pro `/drop`.
