# Automatická uvítací zpráva s pravidly a přiřazením role (classy ve hře)

# Automatické eventové timery: Pokud má hra pevné denní nebo týdenní eventy, bot může sám posílat upozornění do kanálu #eventy a případně rovnou odmazávat stará hlášení, aby v kanálu nebyl nepořádek.

# Evidence docházky a cechovních poplatků: Příkazy jako /dochazka nebo /poplatek, které zapisují body nebo stav zaplacení (ideálně do SQLite databáze). Vedení si pak přes /prehled jedním klikem vypíše, kdo má splněno a kdo ještě dluží. A možnost příkazu /dovolena dnu (člen se tím automaticky bude na akce zapisovat jako že nejde po dobu co nastaví)

# Tlačítkový zapisovač na akce (/akce): Vytvoří embed zprávu s názvem dungeonu, časem a limitem hráčů. Pod ní jsou tlačítka „Jdu“, „Možná“ a „Nejdu“. Bot sám hlídá počet volných míst a 30 minut před startem pinguje ty co se nepřihlásili a 15 minut před startem pinguje jen ty, co se přihlásili.

# Events – dokončení později: Základní správa akcí je hotová, ale funkcionalitu events je potřeba později ještě dodělat a vylepšit.

# Rychlé vyhledávání (Lookup příkazy): Například příkaz /element, /boss, /mapa nebo /drop, který vrátí krátkou kartičku s tím, jaké odolnosti nebo výbavu je potřeba vzít. Členové se pak nemusí pořád dokola ptát v chatu.

# Propojení s cechoví aplikaí [text](https://github.com/czfala-pixel/TRITON-Lobby.git)

# Cechovní žebříček / Statistiky: Jednoduchý leaderboard (třeba za účast na dungeonech, darování do cechovní pokladny nebo aktivitu na Discordu), který členům dává dobrý pocit z progresu.

# Ankety a hlasování: Rychlé hlasování o změně času cechovního dungeonu, rozdělení lootu nebo přijetí nového pravidla.

# Automatický log pro vedení: Tichý kanál, kam bot zapisuje, kdo odešel ze serveru, kdo komu změnil roli nebo smazal zprávu – při řešení sporů v cechu se to občas hodí.

~~# Automatický odesílání přání k narozeninám (/birthday set, /birthday delete. A opět s SQLite)~~
