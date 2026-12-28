# Testování {{BOT_NAME}} na Discord serveru

## Testovací údaje

- Server: `{{SERVER_NAME}}`
- Server ID: `{{SERVER_ID}}`
- Testovací kanál: `#{{CHANNEL_NAME}}`
- Channel ID: `{{CHANNEL_ID}}`
- Datum: `{{DATE}}`
- Verze nebo commit: `{{VERSION}}`

## Předpoklady

- [ ] Bot je online.
- [ ] Slash příkazy jsou synchronizované.
- [ ] Testovací účet administrátora je připravený.
- [ ] Testovací účet běžného člena je připravený.
- [ ] Ověřena časová zóna procesu bota.
- [ ] Ověřena oprávnění bota: View Channel, Send Messages, Embed Links, Read Message History.
- [ ] Pro mazání ověřeno oprávnění Manage Messages.

Výsledek: `PASS / FAIL`
Poznámka: `{{NOTE}}`

## Příkazy a oprávnění

Pro každý příkaz doplň řádek s platnými hodnotami, záporným scénářem a očekávaným oprávněním.

| Příkaz | Platný scénář | Chybný scénář | Běžný člen | Administrátor | Výsledek |
|---|---|---|---|---|---|
| `{{COMMAND_1}}` | [ ] | [ ] | [ ] | [ ] | `PASS / FAIL` |
| `{{COMMAND_2}}` | [ ] | [ ] | [ ] | [ ] | `PASS / FAIL` |

## Persistentní views a tlačítka

- [ ] Zpráva se vytvoří se správnými tlačítky.
- [ ] Každé tlačítko zapíše správný stav.
- [ ] Opakované kliknutí změní stav bez duplicity.
- [ ] Limity a oprávnění se kontrolují.
- [ ] Stav funguje i po restartu bota.

Výsledek: `PASS / FAIL`
Poznámka: `{{NOTE}}`

## Časované úlohy

- [ ] Úloha se spustí před událostí.
- [ ] Úloha se spustí v čase události.
- [ ] Zpráva obsahuje správný název, čas a stav.
- [ ] Opakovaný běh nevytvoří duplicitu.
- [ ] Doručení se uloží do databáze.
- [ ] Po restartu se již odeslaná zpráva neopakuje.
- [ ] Úloha zvládne konec dne a přechod do dalšího dne.
- [ ] Chyba Discord API neshodí proces bota.

Výsledek: `PASS / FAIL`
Poznámka: `{{NOTE}}`

## Úklid a mazání

- [ ] Zprávy mladší než limit zůstanou.
- [ ] Staré zprávy se smažou.
- [ ] Připnuté zprávy zůstanou.
- [ ] Ručně smazaná zpráva nezpůsobí chybu.
- [ ] Databáze odpovídá skutečnému stavu Discordu.
- [ ] Chybějící oprávnění se zobrazí jako řízená chyba.

Výsledek: `PASS / FAIL`
Poznámka: `{{NOTE}}`

## Restart a vypnutí

- [ ] Bot po restartu znovu načte konfiguraci.
- [ ] Persistentní views jsou aktivní.
- [ ] Časované úlohy pokračují.
- [ ] Doručení se neduplikují.
- [ ] Vypnutí deaktivuje nové akce.
- [ ] Opětovné zapnutí funguje bez poškození dat.

Výsledek: `PASS / FAIL`
Poznámka: `{{NOTE}}`

## Závěrečné vyhodnocení

| Oblast | Implementace | Lokální test | Reálný Discord | Zbývá |
|---|---:|---:|---:|---|
| Příkazy | `{{PCT}} %` | `{{PCT}} %` | `{{PCT}} %` | `{{TODO}}` |
| Oprávnění | `{{PCT}} %` | `{{PCT}} %` | `{{PCT}} %` | `{{TODO}}` |
| Persistentní views | `{{PCT}} %` | `{{PCT}} %` | `{{PCT}} %` | `{{TODO}}` |
| Časované úlohy | `{{PCT}} %` | `{{PCT}} %` | `{{PCT}} %` | `{{TODO}}` |
| Integrace | `{{PCT}} %` | `{{PCT}} %` | `{{PCT}} %` | `{{TODO}}` |

### Blokátory P1

- [ ] `{{P1_ITEM}}`

### Úkoly P2

- [ ] `{{P2_ITEM}}`

### Rozšíření P3

- [ ] `{{P3_ITEM}}`

**Výsledek:** `PŘIPRAVENO / PŘIPRAVENO S OMEZENÍMI / NEPŘIPRAVENO`
