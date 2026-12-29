# Příkazy Discord bota

## Tlačítkový panel

### `/panel`

Odešle centrální zprávu s kategoriemi pro nejčastější funkce bota. Panel je persistentní a jeho hlavní tlačítka fungují i po restartu bota.

- **Akce** otevře podpanel s přehledem nadcházejících akcí a formulářem pro vytvoření akce. Nová akce následně obsahuje tlačítka `Jdu`, `Možná` a `Nejdu`.
- **Eventy** otevře dnešní a nejbližší herní rozpis.
- **Moje údaje** zobrazí vlastní přehled docházky, poplatků a dovolené a umožní nastavit dovolenou.
- **Herní nápověda** nabídne témata přes rozbalovací seznam nebo vyhledávací formulář.
- **Administrace** zobrazí administrátorské příkazy; citlivé operace zůstávají chráněné slash příkazy.

Při více než pěti nadcházejících akcích se seznam zobrazí po stránkách pomocí tlačítek **Předchozí** a **Další**. Tlačítko **Vytvořit akci** otevírá modální formulář pro název, začátek a kapacitu.

Hlavní panel a registrační tlačítka u aktivních akcí jsou persistentní. Po restartu se hlavní panel registruje při načtení cogu a tlačítka existujících aktivních akcí se obnoví z databáze.

Panel odešli například příkazem:

```text
/panel
```

Odpovědi z tlačítek jsou soukromé pro uživatele, který na tlačítko klikl. Administrátorské nastavení timerů, evidence a správa existujících akcí zůstávají dostupné přes slash příkazy.

## Evidence docházky a cechovních poplatků

### `/dochazka`

Zapíše členu body docházky. Příkaz vyžaduje oprávnění **Spravovat server**.

Parametry:

- `clen` – člen cechu.
- `body` – hodnota od `-100` do `100`.
- `datum` – nepovinné datum `YYYY-MM-DD`, výchozí je dnešek.
- `poznamka` – nepovinná poznámka.

Příklad:

```text
/dochazka clen:@Karel body:1 datum:2027-01-03 poznamka:Účast na cechovním dungeonu
```

### `/poplatek`

Zapíše nebo aktualizuje cechovní poplatek člena pro dané období. Příkaz vyžaduje oprávnění **Spravovat server**. Částka se zadává v celých Kč; kombinace člen + období je jedinečná, takže opakovaný zápis původní záznam aktualizuje.

Parametry:

- `clen` – člen cechu.
- `obdobi` – například `2027-01`.
- `castka` – částka v Kč.
- `zaplaceno` – ano/ne.
- `poznamka` – nepovinná poznámka.

Příklady:

```text
/poplatek clen:@Karel obdobi:2027-01 castka:100 zaplaceno:ne
/poplatek clen:@Karel obdobi:2027-01 castka:100 zaplaceno:ano poznamka:Platba přijata převodem
```

Druhý příkaz označí stejný lednový poplatek jako zaplacený, místo vytvoření duplicity.

### `/prehled`

Zobrazí souhrn docházky, poplatků a aktivní dovolené. Bez parametru zobrazí vlastní přehled; přehled jiného člena smí zobrazit pouze vedení serveru.

Příklady:

```text
/prehled
/prehled clen:@Karel
```

### `/dovolena`

Zapíše dovolenou od dneška na 1 až 365 dní. Člen si ji může nastavit sám; vedení může nastavit dovolenou i jinému členu. Volitelně lze zadat důvod.

Příklady:

```text
/dovolena dnu:7 duvod:Dovolená mimo město
/dovolena dnu:14 clen:@Karel duvod:Pracovní vytížení
```

Data se ukládají do tabulek `attendance_records`, `guild_fees` a `vacations` v SQLite.

## Tlačítkové akce

### Propojení s TRITON-Lobby

Před prvním použitím musí vedení propojit Discord účet se jménem člena v TRITON-Lobby:

```text
/triton-propojit clen:@Karel jmeno:Karel
```

Jméno musí odpovídat klíči člena v TRITON-Lobby přesně. Při stisknutí **Jdu** se pro datum začátku akce zapíše do Firebase hodnota `2`, tedy výchozí obtížnost **Střední**. Při volbě **Možná** nebo **Nejdu** se hodnota pro daný den nastaví na `0`.

```text
/triton-odpojit clen:@Karel
```

Propojení je uložené lokálně v SQLite podle Discord ID a platí pouze pro konkrétní server.

### `/akce`

Vytvoří embed s názvem akce, časem, kapacitou a tlačítky **Jdu**, **Možná** a **Nejdu**. Čas se zadává v lokálním formátu `YYYY-MM-DD HH:MM`.

Příklady:

```text
/akce nazev:Beraní dungeon cas:2027-01-03 19:00 limit:8
/akce nazev:Guild War cas:2027-01-05 20:30 limit:20 role:@Raid tým
```

Každý člen může svou odpověď kdykoliv změnit opětovným stisknutím jiného tlačítka. Kapacita se kontroluje pouze pro stav **Jdu**. Po restartu bota se tlačítka aktivních akcí obnoví.

Pokud je při vytvoření zadaná `role`, bot použije její členy pro hromadné připomínky. Boti se z připomínek vynechávají.

### Automatické připomínky akcí

- **30 minut před začátkem** bot upozorní členy cílové role, kteří na akci zatím neodpověděli.
- **15 minut před začátkem** bot upozorní pouze členy, kteří zvolili **Jdu**.
- Každá připomínka se uloží do SQLite a po restartu se neposílá znovu.
- Po začátku se aktivní akce označí jako ukončená.

Pro připomínky musí mít bot v kanálu oprávnění posílat zprávy a správně načtené členy cílové role.

### `/akce-upravit`

Upraví název, čas, kapacitu nebo cílovou roli existující akce. Použít ho může autor akce nebo člen s oprávněním **Spravovat server**.

```text
/akce-upravit event_id:12 nazev:Upravený dungeon cas:2027-01-03 20:00 limit:10
```

ID akce je uvedeno v patičce jejího embedu.

### `/akce-zrusit`

Zruší akci bez odstranění historie účastníků a deaktivuje její tlačítka.

```text
/akce-zrusit event_id:12
```

### `/akce-seznam`

Zobrazí aktivní nadcházející akce na aktuálním serveru.

```text
/akce-seznam pocet:5
```

### `/akce-ucastnici`

Zobrazí seznam účastníků rozdělený podle odpovědi. Volitelně může vedení nebo autor akce pingnout účastníky se stavem **Jdu**.

```text
/akce-ucastnici event_id:12
/akce-ucastnici event_id:12 ping:ano
```

### `/akce-smazat`

Po potvrzení trvale odstraní akci, její registrace i původní Discord zprávu. Použít ho může autor akce nebo vedení serveru.

```text
/akce-smazat event_id:12
```

## Plán dalšího rozvoje akcí

Základ tlačítkového zapisovače i automatických připomínek je v projektu již implementovaný. Další práce bude probíhat v těchto krocích:

1. Otestovat `/akce` a připomínky na skutečném Discord serveru včetně oprávnění bota, restartu a plné kapacity.
2. Doplnit ochranu proti akcím s překrývajícím se časem nebo alespoň přehlednější upozornění při kolizi.
3. Zvážit příkaz pro ruční ukončení akce a možnost zobrazit historii účastníků.
4. Propojit dovolenou z bodu 3 s akcemi tak, aby byl člen během aktivní dovolené automaticky nastaven na **Nejdu**, případně aby se na něj neposílaly připomínky.
5. Přidat detailnější nastavení připomínek, pokud nebude pevné schéma 30/15 minut vyhovovat jednotlivým serverům.

## Automatické herní event timery

### `/eventy-nastavit`

Nastaví kanál, předstih a dobu úklidu automatických herních eventů. Vyžaduje oprávnění **Spravovat server**.

```text
/eventy-nastavit kanal:#eventy predstih:15 uklid:7
```

### `/eventy-vypnout`

Vypne automatické timery na aktuálním serveru.

```text
/eventy-vypnout
```

### `/eventy-uklid`

Změní počet dní, po kterých se mažou staré timerové zprávy evidované botem. Běžné zprávy členů zůstávají zachované.

```text
/eventy-uklid dny:3
```

### `/eventy-rozpis` a `/eventy-dnes`

První příkaz zobrazí zbývající dnešní nebo nejbližší eventy, druhý vypíše celý rozpis dne včetně již proběhlých eventů.

```text
/eventy-rozpis
/eventy-dnes
```

### `/eventy-upozorneni`

Osobní upozornění se týkají pravidelných serverových eventů z týdenního rozpisu, například Gladiator arény nebo dropů. Bot posílá upozornění soukromě do DM pouze na vybrané eventy.

```text
/eventy-upozorneni nastav event:<vyber> zapnout:Ano
/eventy-upozorneni seznam
/eventy-upozorneni vse zapnout:Ano
```

Volbou `zapnout:Ne` se konkrétní upozornění vypne. Veřejné hromadné timerové zprávy se v tomto režimu neposílají.

## Narozeniny

Každý uživatel si může uložit den a měsíc narození. Administrátor nastaví kanál, do kterého bot každý den v 9:00 podle českého času (Europe/Prague) odešle přání.

### `/birthday set`

```text
/birthday set day:17 month:5
```

### `/birthday remove`

Odstraní vlastní uložené narozeniny.

### `/birthday channel`

Vyžaduje oprávnění **Spravovat server**.

```text
/birthday channel channel:#narozeniny
```

### `/birthday disable`

Vypne automatická narozeninová přání na serveru.


## Herní helper příkazy

### `/pomoc`

Zobrazí rychlou radu podle tématu z průvodce Metin2 Stellaria.

```text
/pomoc tema:Začátek hry
/pomoc tema:Runy průměr a schopnost
/pomoc tema:Mount / jezdecké zvíře
/pomoc tema:Mazlíčci
```

Dostupná témata zahrnují začátek hry, osvícenství, obsidian, runy, šerpy, výbavu, mounty, herbaření, battlepass, mazlíčky a rozložení oken.

### `/pomoc-hledat`

Vyhledá herní radu podle slova nebo části tématu. Vyhledávání ignoruje velikost písmen i diakritiku.

```text
/pomoc-hledat dotaz:obsidian
/pomoc-hledat dotaz:Royal Switcher
/pomoc-hledat dotaz:mazlíček
```

Data jsou uložená lokálně v botovi, takže odpovědi fungují i při dočasné nedostupnosti Google tabulky.
