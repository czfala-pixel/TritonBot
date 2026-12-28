
## Evidence docházky a cechovních poplatků

### `/dochazka`

Zapíše členu body docházky. Příkaz vyžaduje oprávnění **Spravovat server**.

- `clen` – člen cechu.
- `body` – hodnota od `-100` do `100`.
- `datum` – nepovinné datum `YYYY-MM-DD`, výchozí je dnešek.
- `poznamka` – nepovinná poznámka.

### `/poplatek`

Zapíše nebo aktualizuje poplatek člena pro dané období. Příkaz vyžaduje oprávnění **Spravovat server**. Částka se zadává v celých Kč; kombinace člen + období je jedinečná, takže opakovaný zápis původní záznam aktualizuje.

- `clen` – člen cechu.
- `obdobi` – například `2027-01`.
- `castka` – částka v Kč.
- `zaplaceno` – ano/ne.
- `poznamka` – nepovinná poznámka.

### `/prehled`

Zobrazí souhrn docházky, poplatků a aktivní dovolené. Bez parametru zobrazí vlastní přehled; přehled jiného člena smí zobrazit pouze vedení serveru.

### `/dovolena`

Zapíše dovolenou od dneška na 1 až 365 dní. Člen si ji může nastavit sám; vedení může nastavit dovolenou i jinému členu. Volitelně lze zadat důvod.

Data se ukládají do tabulek `attendance_records`, `guild_fees` a `vacations` v SQLite.
