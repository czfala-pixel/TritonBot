# Mluvený skript k prezentaci TritonBot

Skript je psaný pro krátkou administrátorskou prezentaci v délce přibližně 8–12 minut. Čísla odpovídají stavu projektu v prosinci 2026.

## Slide 1 — TritonBot: aktuální stav projektu

„Dnes shrnu aktuální stav TritonBotu pro cech Metin2 Stellaria. Zaměřím se na to, co už je připravené, co bylo ověřeno lokálně, co ještě blokuje nasazení a kolik práce zbývá do první provozní verze. Nejde jen o seznam funkcí. Důležité je také oddělit hotový kód od věcí, které ještě musí projít skutečným Discord serverem.“

„Prezentace je určená pro rozhodnutí, zda můžeme začít s testovacím nasazením a jaké přístupy nebo rozhodnutí k tomu potřebujeme.“

## Slide 2 — Shrnutí v číslech

„Celkový stav projektu odhadujeme na 65 procent. Implementace hlavních částí je přibližně na 70 procentech. Lokální testovací sada má 37 testů a všechny procházejí.“

„Největší rozdíl je mezi lokálním stavem a reálným Discordem. Ověření na skutečném serveru je zatím přibližně na 10 až 20 procentech. To znamená, že hlavní další práce není pouze další programování. Potřebujeme bota připojit, nastavit oprávnění, projít testovací scénáře a ověřit chování po restartu.“

„Číslo 65 procent proto znamená použitelný základ, ne hotový produkční provoz.“

## Slide 3 — Co už funguje

„Databázová vrstva je připravená na SQLite. Obsahuje události, účastníky, připomínky, konfigurace timerů, uvítání, evidenci členů a propojení s TRITON-Lobby.“

„Akční systém už řeší účast, kapacitu a připomínky. Event timery umí rozpis přes více dnů a automatické zprávy. Evidence členů pokrývá docházku, poplatky a dovolené.“

„Uvítací modul má vlastní konfiguraci. TRITON integrace umí propojit Discord účet s TRITON jménem a synchronizovat účast. Herní helpery `/pomoc` a `/pomoc-hledat` čerpají z připravené datové sady a podporují vyhledávání bez diakritiky.“

„Z pohledu základních modulů tedy projekt není prázdný prototyp. Má několik funkčních oblastí, které teď potřebujeme spojit do bezpečného provozního celku.“

## Slide 4 — Co je ověřené lokálně

„Lokálně máme 37 úspěšných unittest testů. Testují služby pro eventy, timery, herní helpery, evidenci členů, TRITON a uvítání.“

„Kromě testů prošel projekt kompilací Python modulů, takže aktuální změny neobsahují syntaktickou chybu. Ověřili jsme také chování vyhledávání s dotazy `tezeni` i `těžení`. Oba dotazy najdou stejné téma těžení obsidianu.“

„Game guide obsahuje jedenáct témat. To nám dává dostatečný základ pro první použití helperů, ale obsah musí ještě někdo průběžně udržovat podle změn ve hře.“

„Lokální testy jsou dobrý signál pro servisní logiku. Nenahrazují ale test skutečných Discord oprávnění, gateway připojení a background tasků.“

## Slide 5 — Hlavní blokátory před nasazením

„První blokátor byl hlavní spouštěcí soubor. Ten je nyní připravený jako `main.py`. Načte `.env`, inicializuje databázi, načte všech šest cogů a synchronizuje slash příkazy.“

„Druhý blokátor jsou oprávnění Discordu. Musíme ověřit Members Intent, přístup do konkrétních kanálů, posílání embedů, tlačítka, mazání zpráv a práci s rolemi.“

„Třetí blokátor je TRITON-Lobby v reálném provozu. Lokální testy používají testovací HTTP vrstvu. Na serveru je nutné ověřit skutečný Firebase přístup, timeouty a chybové odpovědi.“

„Čtvrtý bod jsou nové helper příkazy. `/postup` je první kandidát k implementaci. `/vybava` a `/drop` jsou naplánované až po ověření dat a základního provozu.“

## Slide 6 — Plán dokončení zbývajících 35 procent

„První etapa je spuštění a nasazení. Odhad je čtyři až šest hodin. Výsledkem má být bot, který se přihlásí, načte všechny cogy a synchronizuje příkazy.“

„Druhá etapa je reálný Discord test. Odhad je pět až osm hodin. Tady projdeme helpery, eventy, připomínky, timery, uvítání, oprávnění, restart a TRITON.“

„Třetí etapa je `/postup`, přibližně tři až pět hodin. Příkaz dostane level a vrátí hráči fázi postupu, priority a případný další helper.“

„Čtvrtá etapa je `/vybava` za čtyři až šest hodin. Pátá etapa řeší zpevnění akcí a TRITON za šest až deset hodin. Poslední část je `/drop` a další datové helpery za osm až čtrnáct hodin.“

„První provozní verze je proto dosažitelná po etapách jedna až tři, přibližně za dvanáct až devatenáct hodin čisté práce. Celé dotažení odhadujeme na třicet až čtyřicet devět hodin.“

## Slide 7 — Rizika a rozhodnutí administrátorů

„První rozhodnutí se týká oprávnění. Doporučuji začít na testovacích kanálech a dát botovi jen oprávnění, která skutečně potřebuje.“

„Druhé rozhodnutí se týká časové zóny. Timer musí používat čas, který administrátoři považují za místní čas serveru. Tuto hodnotu je potřeba ověřit na skutečném hostingu.“

„U Firebase je nutné potvrdit přístupová pravidla, vlastníka záloh a postup při výpadku. U helperů je potřeba určit vlastníka zdrojových dat, protože informace ze hry se mohou měnit.“

„Poslední riziko je údržba po nasazení. Potřebujeme vědět, kdo řeší incident, kdo aktualizuje data, kdo kontroluje zálohy a jak se změna dostane z testu do provozu.“

## Slide 8 — Nejbližší kroky

„Doporučené pořadí je jednoduché. Nejprve spustit `main.py` s testovacím tokenem. Potom projít oprávnění a základní příkazy na testovacím serveru.“

„Jakmile připojení a oprávnění fungují, implementovat `/postup` a ověřit jeho hranice. Potom otestovat Firebase a TRITON včetně chybových stavů. Následně přidat `/vybava` a `/drop` s ověřenými daty.“

„Za připravený k běžnému provozu budu projekt považovat ve chvíli, kdy se bot sám spustí, cogy se načtou, slash příkazy se synchronizují, testovací server projde checklistem a tajné hodnoty zůstanou mimo repozitář.“

„Nejdůležitější další krok tedy není přidávat další funkce naslepo. Je to kontrolované testovací nasazení současného základu.“

## Krátké odpovědi na možné dotazy administrátorů

**Je bot připravený do produkce?**

„Kód je připravený na první testovací nasazení. Produkční provoz doporučuji až po projití reálného Discord checklistu a ověření TRITON integrace.“

**Proč je stav 65 %, když je 37 testů zelených?**

„Lokální testy pokrývají servisní logiku. Neověřují přihlášení, Discord oprávnění, skutečné časování, restart procesu ani Firebase v produkční konfiguraci.“

**Co je nejrychlejší cesta k prvnímu použití?**

„Nastavit testovací server, spustit `main.py`, ověřit helpery a eventy a potom doplnit `/postup`. To je první provozní řez projektu.“

**Co může práci nejvíce zdržet?**

„Největší zdržení může vzniknout u oprávnění, dostupnosti testovacího serveru, časové zóny a Firebase přístupu. Samotný `/postup` je nejlépe ohraničená část a může se vyvíjet souběžně.“
