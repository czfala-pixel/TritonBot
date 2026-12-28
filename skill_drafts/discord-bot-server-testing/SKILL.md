---
name: discord-bot-server-testing
description: Testování Python Discord botů od lokální validace po ověření na skutečném Discord serveru. Použij při přípravě testovacího checklistu, ověřování slash příkazů, oprávnění, persistentních funkcí, plánovaných úloh, restartu, chybových stavů a hodnocení připravenosti projektu k nasazení.
---

# Testování Python Discord bota

## Cíl

Postupuj od levných lokálních kontrol k testům na reálném Discord serveru. Neoznačuj funkci za hotovou jen podle existence souboru nebo jednotkového testu. Rozlišuj mezi implementací, lokálním ověřením a ověřením přes Discord API.

## 1. Zmapuj projekt

Nejprve zjisti hlavní spouštěcí soubor, všechny cogy, slash příkazy, event listenery, background tasky, databázové tabulky, migrace, `.env` konfiguraci, závislosti a dostupné testy. Najdi dokumentaci nebo seznam plánovaných funkcí a rozděl funkce do oblastí: příkazy, oprávnění, databáze, persistentní views, plánované úlohy, externí integrace a správa chyb.

## 2. Proveď lokální kontrolu

Spusť v projektovém virtuálním prostředí:

```text
python -m compileall -q cogs database services views tests
python -m unittest discover -s tests -p "test_*.py" -v
```

Pokud projekt používá pytest, spusť místo druhého příkazu `python -m pytest -q`. Když testovací nástroj chybí, uveď to jako blokující nedostatek a neprezentuj testy jako úspěšné.

Ověř validaci konfigurace, databázové operace, deduplikaci doručení, oprávnění, hraniční hodnoty příkazů a chování po restartu, pokud je testovatelné bez Discordu.

## 3. Připrav testovací server

Použij samostatný testovací server nebo testovací kanál. Připrav účet administrátora, běžného člena a případně roli pro hromadná upozornění. Zapiš ID serveru a kanálů. Nepoužívej produkční kanál pro testy mazání zpráv.

Před testem ověř oprávnění bota podle konkrétní funkce: View Channel, Send Messages, Embed Links, Read Message History, Manage Messages, Use Application Commands a případná oprávnění pro role, členy nebo externí API. Zkontroluj časovou zónu a porovnej ji s časem procesu bota.

## 4. Testuj příkazy a oprávnění

Pro každý slash příkaz ověř úspěšný běh s platnými hodnotami, chybu s neplatnými nebo hraničními hodnotami, chování běžného člena, chování administrátora, nedostupná oprávnění a opakované použití bez vytváření duplicit. U každého příkazu zaznamenej příkaz, očekávaný výsledek, skutečný výsledek a stav `PASS` nebo `FAIL`.

## 5. Testuj persistentní a časované funkce

U tlačítek a persistentních views ověř vytvoření zprávy, všechny stavy, změnu stavu, limit kapacity, oprávnění a chování po restartu.

U background tasků použij zkrácený testovací interval, pokud jej konfigurace dovoluje. Ověř spuštění před událostí, spuštění v okamžiku události, přesný obsah zprávy, deduplikaci při opakovaném průchodu smyčky, uložení doručení do databáze, restart mezi dvěma průchody, vypnutí a opětovné zapnutí a selhání Discord API bez pádu procesu. U plánovaných rozpisů ověř také konec dne, přechod na další den a přechod na další týden.

## 6. Testuj úklid a destruktivní operace

Mazání testuj pouze na testovacím kanálu. Ověř stáří zpráv, ručně smazané zprávy, chybějící zprávy, připnuté zprávy a nedostatek oprávnění. Po úklidu ověř Discord i databázi.

U trvalého mazání nebo zrušení ověř, zda se zachová požadovaná historie a zda se odstraní pouze zamýšlené záznamy.

## 7. Testuj integrace

U každé externí služby ověř platné připojení, neexistující objekt, timeout nebo HTTP chybu, neplatná data a opakovaný požadavek. Zkontroluj, že chyba integrace nezruší lokální operaci, pokud to specifikace dovoluje, a že uživatel dostane srozumitelnou odpověď.

Tajné hodnoty nikdy nevypisuj do checklistu, logu ani výsledného reportu.

## 8. Vyhodnoť stav projektu

Uváděj odděleně:

- **Implementováno:** kód pro funkci existuje.
- **Lokálně ověřeno:** testy a syntaxe prošly.
- **Ověřeno na Discordu:** funkce prošla skutečným API.
- **Připraveno k nasazení:** nechybí spouštění, závislosti, konfigurace ani dokumentace.

Procenta uváděj jako orientační odhad podle oblastí, ne jako počet souborů. Výsledný report musí obsahovat prioritu `P1` pro blokátory spuštění nebo bezpečnosti, `P2` pro funkce nutné před běžným používáním a `P3` pro rozšíření.

## 9. Výstup

Vytvoř Markdown checklist podle `templates/discord_server_test_checklist.md`. Zachovej checkboxy, místo pro výsledek a poznámku. Na konci přidej tabulku:

| Oblast | Implementace | Lokální test | Reálný Discord | Zbývá |
|---|---:|---:|---:|---|

Neoznačuj celý projekt za dokončený, pokud nebyl ověřený způsob spuštění a alespoň základní tok na skutečném Discord serveru.
