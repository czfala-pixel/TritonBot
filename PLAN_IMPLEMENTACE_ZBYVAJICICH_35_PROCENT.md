# Plán dokončení zbývajících 35 % projektu

## Souhrn

Projekt je přibližně na 65 %. Jádro funkcí existuje a všech 37 lokálních unittest testů prochází. Zbývajících 35 % tvoří hlavně samostatné spuštění, ověření na reálném Discord serveru, dokončení helper příkazů a provozní dotažení.

Odhady níže jsou čistý pracovní čas při soustředěné práci. Nezahrnují čekání na přístup k serveru, Firebase, schválení změn ani čekání na testovací termíny.

## Etapa 1 — Spuštění a nasazení

**Odhad: 4–6 hodin**

- [x] Návrh `main.py`.
- [x] Inicializace SQLite při startu.
- [x] Načtení `.env` před importem TRITON cogu.
- [x] Načtení šesti cogů.
- [x] Synchronizace slash příkazů pro testovací guild nebo globálně.
- [x] Přidání `requirements.txt`.
- [ ] Spustit `main.py` s platným Discord tokenem.
- [ ] Ověřit přihlášení a synchronizaci příkazů na serveru.

**Výstup:** bot se spustí jedním příkazem a načte všechny moduly.

## Etapa 2 — Reálný Discord test

**Odhad: 5–8 hodin**

- [ ] Ověřit oprávnění bota.
- [ ] Otestovat `/pomoc` a `/pomoc-hledat`.
- [ ] Otestovat `/eventy-rozpis` a automatické timerové zprávy.
- [ ] Otestovat `/akce`, tlačítka, kapacitu a připomínky.
- [ ] Otestovat restart bota a persistentní views.
- [ ] Otestovat uvítání a přiřazení role.
- [ ] Otestovat administrační ochrany.
- [ ] Otestovat mazání starých timerových zpráv.

**Výstup:** vyplněný checklist `TESTOVANI_A_STAV_PROJEKTU.md`.

## Etapa 3 — Implementace `/postup`

**Odhad: 3–5 hodin**

- [ ] Přidat `ProgressionStep` do servisní vrstvy.
- [ ] Přidat milníky 1–49, 50–119, 120–159, 160–174 a 175+.
- [ ] Přidat `get_progression_step(level)`.
- [ ] Napojit příkaz do `GameGuideCog`.
- [ ] Přidat testy hranic levelů.
- [ ] Aktualizovat hráčskou dokumentaci a FAQ.
- [ ] Otestovat embed na Discordu.

**Výstup:** hráč dostane doporučení postupu jedním příkazem.

## Etapa 4 — Implementace `/vybava`

**Odhad: 4–6 hodin**

- [ ] Přidat datový model `EquipmentGuide`.
- [ ] Zpracovat varianty průměr a schopka.
- [ ] Doplnit a schválit konkrétní PVP doporučení.
- [ ] Přidat příkaz s volbou stylu.
- [ ] Přidat testy dat a aliasů.
- [ ] Doplnit dokumentaci.
- [ ] Otestovat odpovědi na Discordu.

**Výstup:** hráč rychle zjistí, jakou výbavu řešit podle buildu.

## Etapa 5 — Zpevnění akcí a TRITON

**Odhad: 6–10 hodin**

- [ ] Otestovat Firebase spojení na skutečné databázi.
- [ ] Ošetřit nedostupnost Firebase a chybné odpovědi.
- [ ] Ověřit propojení Discord jména s TRITON jménem.
- [ ] Doplnit ochranu proti kolidujícím akcím.
- [ ] Přidat ruční ukončení akce.
- [ ] Propojit aktivní dovolenou s připomínkami akcí.
- [ ] Doplnit historii účastníků podle potřeby.

**Výstup:** spolehlivější provoz akcí a ověřená TRITON integrace.

## Etapa 6 — `/drop` a další rozšíření

**Odhad: 8–14 hodin**

- [ ] Navrhnout strukturu itemů, bossů, dungeonů a dropů.
- [ ] Doplnit první ověřenou datovou sadu.
- [ ] Implementovat `/drop predmet:...`.
- [ ] Přidat vyhledávání aliasů a diakritiky.
- [ ] Přidat testy.
- [ ] Doplnit lookup příkazy pro bossy, mapy a elementy podle potřeby.

**Výstup:** hráč najde, kde získat předmět nebo materiál.

## Časový odhad

| Etapa | Odhad |
|---|---:|
| Spuštění a nasazení | 4–6 h |
| Reálný Discord test | 5–8 h |
| `/postup` | 3–5 h |
| `/vybava` | 4–6 h |
| Akce a TRITON | 6–10 h |
| `/drop` a další rozšíření | 8–14 h |
| **Celkem** | **30–49 h** |

První použitelná verze pro reálný server je dosažitelná po etapách 1 až 3, tedy přibližně za **12–19 hodin práce**. Celé dotažení zbývajících 35 % je odhadované na **30–49 hodin práce**.

## Kritéria dokončení

Projekt lze označit za připravený k běžnému provozu, pokud:

- `main.py` spustí bota bez ručních zásahů v kódu,
- všechny cogy se načtou bez chyby,
- slash příkazy se synchronizují,
- testovací server projde checklistem,
- kritické background tasky fungují po restartu,
- TRITON integrace má ověřený chybový stav,
- dokumentace odpovídá skutečným příkazům,
- token a další tajné hodnoty nejsou v repozitáři.
