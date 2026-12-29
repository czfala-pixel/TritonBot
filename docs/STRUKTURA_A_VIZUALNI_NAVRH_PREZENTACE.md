# Struktura a vizuální návrh prezentace TritonBot

## Vizuální směr celé prezentace

Prezentace má působit jako věcný administrátorský report, ne jako marketingová prezentace. Každý slide má odpovědět na jednu otázku: kde projekt je, co funguje, co brání nasazení, kolik práce zbývá a jaké rozhodnutí je potřeba.

Používej plátno 1280 × 720 px, okraje přibližně 60 px a společnou horizontální linku pod nadpisem. Pozadí má být světle šedozelené `#F4F7F6`. Obsahové panely mají používat `#E6ECEA`. Hlavní text má být `#1C2326`, nadpisy `#304C59`, doplňkový text `#5B6B73` a velká čísla nebo varování bronzový odstín `#886133`.

Karty mají mít ostré rohy. Nepoužívej gradienty, neonové barvy, herní efekty ani dekorativní ilustrace. Fotografie používej jen tam, kde pomáhají vysvětlit konkrétní provozní téma, například log serveru nebo bezpečnostní panel. Text je hlavní nositel informace.

Typografie má mít jasnou hierarchii: IBM Plex Serif pro titulky, IBM Plex Sans pro běžný text a JetBrains Mono pro názvy souborů, příkazy a technické hodnoty. Běžný text drž minimálně kolem 20–22 px. Doplňkový text může být 16 px, ale nesmí nést jedinou důležitou informaci.

## Slide 1 — TritonBot: aktuální stav projektu

### Účel

Otevřít prezentaci a vymezit, že jde o administrátorský stav projektu, ne o seznam marketingových slibů.

### Obsah

- hlavní název „TritonBot: aktuální stav projektu“;
- podtitul „Administrátorský přehled připravenosti, rizik a dalšího postupu“;
- kontext „Metin2 Stellaria · TritonBot · prosinec 2026“;
- případně malé označení „stav projektu / interní přehled“.

### Vizuální podoba

Použij nízký horizontální pruh v horní části stránky v barvě `primary`. Zbytek slidu nech vzdušný. Název umísti do spodní poloviny, vlevo a s velkým serifovým písmem. Pokud se použije fotografie, musí být konkrétní a utilitární: například klidný výřez serverového racku nebo monitoru s provozním logem. Fotografie nesmí soutěžit s názvem.

### Čemu se vyhnout

Nepřidávej seznam funkcí, KPI ani dlouhé vysvětlení. Titulní slide má pouze nastavit téma.

## Slide 2 — Shrnutí v číslech

### Účel

Dát administrátorům během několika sekund odpověď, jak daleko projekt je.

### Obsah

Zobraz čtyři KPI:

- 65 % celkový stav;
- 70 % implementace;
- 37 / 37 lokálních testů;
- 10–20 % ověření na reálném Discordu.

Pod KPI přidej jednu větu, že největší mezera je v provozním ověření a nasazení.

### Vizuální podoba

Použij čtyři stejně vysoké karty v jedné řadě. Velké číslo má být první věc, kterou divák uvidí. Popisek a krátké vysvětlení musí být pod ním. Bronz používej pouze pro číslo, ne pro celý panel. Mezi kartami zachovej stejnou mezeru.

### Doporučený komentář

Nezdůrazňuj procenta jako exaktní měření. Vysvětli, že jde o pracovní odhad rozpracovanosti a že lokální testy nejsou totéž co reálný Discord provoz.

## Slide 3 — Co už funguje

### Účel

Ukázat, že projekt má hotový základ a nejde o prázdný prototyp.

### Obsah

Uveď osm oblastí:

1. SQLite databáze;
2. akce a připomínky;
3. event timery;
4. herní helpery;
5. evidence členů;
6. uvítání serveru;
7. TRITON-Lobby integrace;
8. dokumentace a testy.

Každá oblast má mít pouze jeden řádek vysvětlení.

### Vizuální podoba

Použij mřížku 2 × 4. Každá karta má stejnou strukturu: číslo, název a krátkou poznámku. Pokud přidáš indikátor, používej jednotný symbol nebo barevný pruh vlevo. Nepoužívej osm různých barev.

### Čemu se vyhnout

Nedoplňuj technické detaily databázového schématu. Tento slide má ukázat šíři hotového základu, ne vysvětlovat implementaci.

## Slide 4 — Co je ověřené lokálně

### Účel

Odlišit hotovou implementaci od toho, co je skutečně potvrzené testy.

### Obsah

Uveď čtyři ověřené body:

- 37 / 37 unittest testů;
- `compileall` bez chyby;
- vyhledávání `tezeni` i `těžení`;
- 11 témat v Game Guide.

Doplň krátkou poznámku, že Discord klient a produkční Firebase ještě čekají na reálné ověření.

### Vizuální podoba

Použij čtyři vodorovné řádky nebo karty. Vlevo je velká hodnota, vpravo název ověření a drobný detail. Vizuálně může každý řádek začínat bronzovým stavovým bodem, ale nepoužívej falešný dojem certifikace.

### Doporučený komentář

Zdůrazni rozdíl mezi testem služby a testem skutečného Discord procesu. Tento rozdíl vysvětluje, proč projekt může mít zelené lokální testy a stále potřebovat reálné nasazení.

## Slide 5 — Hlavní blokátory před nasazením

### Účel

Přehledně ukázat, co dnes brání produkčnímu provozu a co má prioritu P1.

### Obsah

Uveď čtyři blokátory:

- spuštění a ověření všech cogů na skutečném serveru;
- Discord oprávnění a Members Intent;
- TRITON-Lobby a Firebase v reálném provozu;
- neimplementované nové helpery `/postup`, `/vybava` a `/drop`.

### Vizuální podoba

Použij vertikální seznam čtyř panelů. Vlevo zobraz prioritu P1 nebo P2. Uprostřed je blokátor. Vpravo nebo pod ním je jedna věta s řešením. Pro silnější vizuální kotvu lze v pravé třetině použít úzkou fotografii obrazovky s logem, ale textová část musí zůstat dominantní.

### Čemu se vyhnout

Nepoužívej červené varovné plochy přes celý slide. Priorita má být čitelná, ale prezentace má zůstat klidná a kontrolovaná.

## Slide 6 — Plán dokončení zbývajících 35 %

### Účel

Ukázat pořadí práce, odhady a bod, kdy vznikne první použitelná verze.

### Obsah

Zobraz šest etap nebo jejich hlavní skupiny:

- nasazení: 4–6 h;
- reálný Discord test: 5–8 h;
- `/postup`: 3–5 h;
- `/vybava`: 4–6 h;
- akce a TRITON: 6–10 h;
- `/drop` a rozšíření: 8–14 h.

Výrazně odděl sdělení, že první provozní verze je dosažitelná po etapách 1–3 za 12–19 hodin.

### Vizuální podoba

Použij horizontální časovou osu s pěti nebo šesti uzly. U každého uzlu je krátký název a čas. První tři etapy zvýrazni jako cestu k první verzi, zbývající etapy zobraz jako rozšíření. Nepoužívej Ganttův diagram s falešnou přesností, protože odhady nezahrnují čekání na přístupy a schválení.

### Doporučený komentář

Vysvětli rozdíl mezi čistým pracovním časem a kalendářní dobou. Přístupy k Discordu, Firebase a testovacímu serveru mohou celkový termín prodloužit.

## Slide 7 — Rizika a rozhodnutí administrátorů

### Účel

Převést technická rizika na konkrétní rozhodnutí, která může udělat vedení serveru.

### Obsah

Zobraz pět až šest položek:

- oprávnění bota;
- časová zóna;
- Firebase přístup a zálohy;
- vlastník zdrojových dat helperů;
- údržba po nasazení;
- postup pro incidenty a release.

Každá položka musí odpovědět na dvě otázky: jaké je riziko a co je potřeba rozhodnout.

### Vizuální podoba

Použij dvě části. Vlevo může být úzký bezpečnostní panel nebo neutrální obrazovka s přístupovým logem. Vpravo je seznam rozhodnutí v kartách. Pokud se nepoužije fotografie, použij pouze textovou dvousloupcovou tabulku „Riziko / rozhodnutí“.

### Čemu se vyhnout

Neslibuj nulové riziko. Úkolem slidu je ukázat, že rizika mají vlastníka a plán reakce.

## Slide 8 — Nejbližší kroky

### Účel

Ukončit prezentaci konkrétním pořadím práce a definicí připravenosti.

### Obsah

Uveď šest kroků:

1. spustit `main.py` s testovacím tokenem;
2. ověřit oprávnění a základní příkazy;
3. implementovat `/postup`;
4. ověřit Firebase a TRITON;
5. přidat `/vybava` a `/drop`;
6. nastavit zálohy, monitoring a release postup.

Dole zobraz definici „hotovo“: bot se spustí, cogy se načtou, příkazy se synchronizují, testovací server projde checklistem a tajné hodnoty nejsou v repozitáři.

### Vizuální podoba

Použij lineární seznam s číslovanými kroky. Každý krok má stejnou vertikální mezeru a maximálně jednu větu. Závěrečnou definici připravenosti vlož do tmavého pruhu přes spodní část, aby bylo jasné, co je rozhodovací kritérium.

### Doporučený komentář

Zakonči prezentaci jedním konkrétním rozhodnutím: schválit testovací server a přístupy potřebné pro etapu 1. Další funkce mají smysl až po ověření základního provozu.

## Pravidla pro mluvení k vizuálům

Neklaď na slide všechny věty, které chceš říct. Slide má držet čísla, názvy a strukturu. Vysvětlení patří do mluveného komentáře nebo do speaker notes.

Na jednom slidu zvýrazni jednu hlavní myšlenku. Pokud používáš číslo, řekni, co číslo znamená a jaké rozhodnutí z něj vyplývá. Pokud používáš riziko, hned přidej odpověď nebo vlastníka.

Při prezentaci udržuj stejné názvy etap jako v projektových dokumentech. Neměň „reálný Discord test“ na obecné „QA“ a nemíchej pracovní hodiny s kalendářními dny.

## Doporučená kontrola před prezentací

Před promítáním zkontroluj, že na každém slidu je čitelný nadpis, že spodní poznámka nezasahuje do obsahu a že žádná karta nemá více než dvě krátké textové řádky. Ověř také, že čísla na slidech odpovídají poslednímu plánu a že pojmy `/postup`, `/vybava`, `/drop`, TRITON-Lobby a Firebase jsou napsané jednotně.
