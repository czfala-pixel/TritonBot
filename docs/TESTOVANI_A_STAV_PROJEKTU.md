# Testování na reálném Discord serveru a stav projektu

## 1. Údaje testovacího serveru

- [ ] Název serveru: `____________________________`

- [ ] ID serveru: `____________________________`

- [ ] Testovací kanál: `#______________________`

- [ ] ID testovacího kanálu: `__________________`

- [ ] Tester s oprávněním Spravovat server: `__________________`

- [ ] Časová zóna serveru a počítače odpovídá: ano / ne

- [ ] Bot je na serveru a je online: ano / ne

- [ ] Test proběhl dne: `____________________________`

## 2. Oprávnění bota

V testovacím kanálu ověř:

- [ ] Bot může zobrazit kanál.

- [ ] Bot může posílat zprávy.

- [ ] Bot může vkládat odkazy a embedy.

- [ ] Bot může číst historii zpráv.

- [ ] Bot může mazat zprávy.

- [ ] Bot může používat slash příkazy.

- [ ] Slash příkazy se zobrazují po synchronizaci.

- [ ] Běžný člen nemůže používat administrační příkazy.

- [ ] Člen s oprávněním Spravovat server může timer nastavit.

Výsledek: `PASS / FAIL`
Poznámka: `____________________________________________________________`

## 3. Zapnutí timerů

Spusť:

```
/eventy-nastavit kanal:#eventy predstih:1 uklid:1
```

- [ ] Příkaz přijme administrátor.

- [ ] Bot potvrdí nastavený kanál.

- [ ] Bot potvrdí předstih 1 minuty.

- [ ] Bot potvrdí úklid po 1 dni.

- [ ] V databázi vznikne nebo se aktualizuje konfigurace serveru.

- [ ] Opakované nastavení aktualizuje původní konfiguraci bez duplicity.

Výsledek: `PASS / FAIL`
Poznámka: `____________________________________________________________`

## 4. Ruční zobrazení rozpisu

Spusť:

```
/eventy-rozpis
/eventy-dnes
```

- [ ] `/eventy-dnes` zobrazí všechny dnešní eventy.

- [ ] `/eventy-rozpis` zobrazí pouze nejbližší budoucí eventy.

- [ ] Eventy jsou seřazené podle času.

- [ ] U eventů z dnešního dne se zobrazí označení `dnes`.

- [ ] U eventů z dalších dnů se zobrazí označení `za X d.`.

- [ ] Po skončení dnešních eventů se zobrazí další eventy v týdnu.

- [ ] Časy odpovídají místnímu času serveru.

- [ ] Embed je čitelný na počítači i mobilu.

Výsledek: `PASS / FAIL`
Poznámka: `____________________________________________________________`

## 5. Upozornění před eventem

Pro rychlý test použij konfiguraci s předstihem 1 minuty. Vyber nejbližší event, který ještě nezačal.

- [ ] Přibližně 1 minutu před začátkem přijde zpráva do nastaveného kanálu.

- [ ] Zpráva obsahuje název eventu.

- [ ] Zpráva obsahuje čas začátku a konce.

- [ ] Nadpis zprávy obsahuje počet minut do začátku.

- [ ] Zpráva má označení automatického event timeru.

- [ ] Zpráva se odešle pouze jednou.

- [ ] Při dalším běhu smyčky se stejná zpráva nezduplikuje.

Výsledek: `PASS / FAIL`
Čas odeslání: `__________________`
Poznámka: `____________________________________________________________`

## 6. Upozornění při začátku eventu

- [ ] V čase začátku eventu přijde samostatná zpráva.

- [ ] Nadpis zprávy obsahuje `Event právě začíná`.

- [ ] Zpráva obsahuje správný název eventu.

- [ ] Zpráva obsahuje správný časový interval.

- [ ] Upozornění při začátku se odešle pouze jednou.

- [ ] Upozornění před začátkem a upozornění při začátku nejsou zaměněná.

Výsledek: `PASS / FAIL`
Poznámka: `____________________________________________________________`

## 7. Restart bota

Proveď restart procesu bota během dne, kdy jsou timery aktivní.

- [ ] Bot se po restartu znovu připojí.

- [ ] Timerová smyčka se po restartu znovu spustí.

- [ ] Uložená konfigurace serveru zůstane zachována.

- [ ] Již odeslané upozornění se po restartu neopakuje.

- [ ] Nové upozornění se po restartu odešle v plánovaný čas.

- [ ] Restart nevytvoří duplicitní konfiguraci.

Výsledek: `PASS / FAIL`
Poznámka: `____________________________________________________________`

## 8. Vypnutí a opětovné zapnutí

Spusť:

```
/eventy-vypnout
/eventy-nastavit kanal:#eventy predstih:1 uklid:1
```

- [ ] `/eventy-vypnout` timer deaktivuje.

- [ ] Po vypnutí se nové timerové zprávy neposílají.

- [ ] Již odeslané zprávy zůstanou v kanálu.

- [ ] Opětovné nastavení timery aktivuje.

- [ ] Po opětovném nastavení funguje odesílání bez restartu.

- [ ] Opakované vypnutí zobrazí srozumitelnou odpověď.

Výsledek: `PASS / FAIL`
Poznámka: `____________________________________________________________`

## 9. Nastavení úklidu

Spusť:

```
/eventy-uklid dny:1
```

- [ ] Příkaz aktualizuje počet dnů bez změny kanálu.

- [ ] Zprávy mladší než nastavený limit zůstanou.

- [ ] Staré timerové zprávy se při denním úklidu smažou.

- [ ] Po úspěšném smazání se odstraní i jejich databázové záznamy.

- [ ] Chybějící nebo ručně smazaná Discord zpráva nezpůsobí pád timeru.

- [ ] Připnutá zpráva zůstane zachována.

- [ ] Bot má dostatečné oprávnění pro historii a mazání zpráv.

Výsledek: `PASS / FAIL`
Poznámka: `____________________________________________________________`

## 10. Chybové scénáře

- [ ] Nastavení do kanálu, kam bot nemůže posílat zprávy.

- [ ] Smazání nastaveného kanálu po konfiguraci.

- [ ] Odebrání oprávnění pro čtení historie.

- [ ] Odebrání oprávnění pro mazání zpráv.

- [ ] Vypnutí timerů na serveru bez uložené konfigurace.

- [ ] Použití administračního příkazu běžným členem.

- [ ] Dočasná chyba Discord API nezpůsobí ukončení celého timeru.

- [ ] Chybový stav je vidět v logu procesu bota.

Výsledek: `PASS / FAIL`
Poznámka: `____________________________________________________________`

## 11. Akceptační kritéria pro herní timery

Herní timery lze považovat za ověřené na Discordu, pokud platí všechny body:

- [ ] Nastavení, vypnutí a změna úklidu fungují administrátorovi.

- [ ] Běžný člen nemůže měnit konfiguraci.

- [ ] `/eventy-rozpis` a `/eventy-dnes` zobrazují správné časy.

- [ ] Upozornění před začátkem i při začátku přijdou správně.

- [ ] Žádná událost nevytvoří duplicitní zprávu.

- [ ] Chování po restartu je správné.

- [ ] Úklid odstraní staré zprávy a neodstraní připnuté zprávy.

- [ ] Selhání kanálu nebo Discord API neshodí proces bota.

**Výsledek testu timerů:** `PASS / FAIL`

## 12. Aktuální stav celého projektu

### Hotové části

| Oblast | Stav |
| --- | --- |
| SQLite databáze a migrace | 90 % |
| Uvítací zprávy a role | 85 % |
| Docházka, poplatky a dovolená | 85–90 % |
| Akce s tlačítky a účastníky | 85 % |
| Automatické připomínky akcí | 80 % |
| Herní event timery v kódu | 90 % |
| Propojení s TRITON-Lobby | 60–65 % |
| Jednotkové testy | 80 % |

V lokálním prostředí nyní prochází všech 33 dostupných unittest testů. Syntaxe projektových Python souborů také prochází bez chyby.

### Zbývající úkoly podle priority

#### Priorita 1: Spuštění a nasazení

- [ ] Doplnit hlavní spouštěcí soubor `main.py` nebo `bot.py`.

- [ ] Vytvořit Discord klienta a nastavit intents.

- [ ] Načíst všechny cogy včetně herních timerů.

- [ ] Inicializovat databázi při startu.

- [ ] Načíst hodnoty z `.env`.

- [ ] Přidat `requirements.txt` nebo `pyproject.toml`.

- [ ] Popsat instalaci a spuštění projektu.

- [ ] Ověřit synchronizaci slash příkazů.

**Stav oblasti:** přibližně 20–30 %.

#### Priorita 2: Reálné testování na Discordu

- [ ] Dokončit tento checklist pro herní timery.

- [ ] Otestovat akce, tlačítka a kapacitu na serveru.

- [ ] Otestovat připomínky akcí po restartu.

- [ ] Otestovat uvítací zprávy a přiřazení role.

- [ ] Otestovat oprávnění běžných členů a vedení.

- [ ] Otestovat Firebase/TRITON-Lobby komunikaci.

**Stav oblasti:** přibližně 10–20 %.

#### Priorita 3: Dokončení akcí

- [ ] Přidat ochranu proti časově kolidujícím akcím.

- [ ] Přidat ruční ukončení akce.

- [ ] Přidat zobrazení historie účastníků.

- [ ] Propojit dovolenou s automatickým stavem `Nejdu`.

- [ ] Vynechat členy na dovolené z připomínek.

- [ ] Zvážit vlastní časové nastavení připomínek podle serveru.

**Stav oblasti:** přibližně 70–80 %.

#### Priorita 4: TRITON-Lobby integrace

- [ ] Ověřit Firebase URL a přístupová práva.

- [ ] Ověřit přesný formát jmen členů.

- [ ] Otestovat zápis hodnoty pro `Jdu`.

- [ ] Otestovat vymazání hodnoty pro `Nejdu`.

- [ ] Ošetřit a zalogovat nedostupnost Firebase.

- [ ] Zařadit nové TRITON soubory do Git commitu.

**Stav oblasti:** přibližně 60–65 %.

#### Priorita 5: Další plánované funkce

- [ ] Lookup příkazy `/element`, `/boss`, `/mapa` a `/drop`.

- [ ] Cechovní žebříček a statistiky.

- [ ] Ankety a hlasování.

- [ ] Automatický log pro vedení.

- [ ] Narozeninová přání.

- [ ] Případné rozšíření eventových timerů o další rozpisy.

**Stav oblasti:** přibližně 0–10 %.

## 13. Celkový odhad

| Pohled | Odhad dokončení |
| --- | --- |
| Implementované funkce | přibližně 70 % |
| Ověřené lokálními testy | přibližně 80 % hlavních částí |
| Ověřené na skutečném Discordu | přibližně 10–20 % |
| Připravenost k samostatnému nasazení | přibližně 55–60 % |
| Celkový stav projektu | přibližně 65 % |

Nejbližší technický krok je doplnit hlavní spouštěcí soubor, připravit závislosti a potom projít checklist na testovacím Discord serveru.

