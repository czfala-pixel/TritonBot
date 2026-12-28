# Herní příkazy pro administrátory a moderátory

## Přehled návrhu

Další rozšíření helperů má hráčům odpovědět na tři nejčastější praktické otázky:

- **Kam se mám posunout podle levelu?** — `/postup`
- **Jakou výbavu mám řešit?** — `/vybava`
- **Kde získám konkrétní předmět nebo materiál?** — `/drop`

Všechny tři příkazy mají být veřejné, bez zvláštního oprávnění. Odpovědi mají být krátké, přehledné a založené na lokálních datech bota.

## `/postup`

### Účel

Zobrazí doporučený postup podle levelu hráče. Odpověď obsahuje priority, výbavu, aktivity a další milník.

### Použití

```text
/postup level:50
/postup level:120
/postup level:160
/postup level:175
```

### Datové milníky

- Level 1–49: dokončení rozvoje a příprava na level 50.
- Level 50–119: základní dungeony, obsidian, osvícenství a první runy.
- Level 120–159: volba mezi průměrem a schopkou, šperky a specializace.
- Level 160–174: mount zaměřený na nemrtvé a silnější bossová výbava.
- Level 175+: tři mounti podle endgame obsahu a dlouhodobé vylepšování.

### Odpověď bota

Embed má obsahovat:

- název levelového milníku,
- krátké shrnutí,
- priority,
- doporučenou výbavu,
- aktivity,
- další krok,
- odkaz na související `/pomoc` téma.

### Stav návrhu

Datový model a přesná implementace jsou popsány v `NAVRH_PRIKAZU_POSTUP.md`. Příkaz zatím není implementovaný v cogu.

## `/vybava`

### Účel

Zobrazí doporučení podle herního stylu. Příkaz zkrátí opakované dotazy k průměru, schopce, šperkům, šerpám a mountům.

### Použití

```text
/vybava styl:průměr
/vybava styl:schopka
/vybava styl:pvp
```

Doporučené volby pro první verzi:

- `prumer` — průměrná škoda,
- `schopka` — poškození schopností,
- `pvp` — PVP výbava.

### Datová struktura

```python
@dataclass(frozen=True)
class EquipmentGuide:
    slug: str
    title: str
    suitable_for: str
    recommended_items: tuple[str, ...]
    bonuses: tuple[str, ...]
    mounts: tuple[str, ...]
    notes: tuple[str, ...]
```

První verze může vycházet z těchto dat:

- Průměr: náhrdelník z ryzího zlata, granátový náramek, průměr, příšery, bossové.
- Schopka: náramek z ryzího zlata, granátový náhrdelník, poškození schopností, kritika, příšery.
- PVP: zatím pouze obecné doporučení a informace, že PVP výbava nemá uvedený cap kritiky.

### Odpověď bota

Embed má zobrazit styl, doporučené předměty, důležité bonusy, vhodné mounty a krátkou poznámku k levelu. PVP varianta se nemá tvářit jako kompletní návod, dokud nebudou doplněna konkrétní data.

### Stav návrhu

Příkaz je navržený, ale není implementovaný. Před implementací je potřeba potvrdit konkrétní PVP doporučení.

## `/drop`

### Účel

Najde, kde se získává konkrétní předmět nebo materiál a k čemu slouží. Tím řeší dotazy typu „kde získám obsidian?“ nebo „na co je Royal Switcher?“

### Použití

```text
/drop predmet:obsidian
/drop predmet:Krvežíznivá dýka
/drop predmet:Royal Switcher
```

### Datová struktura

```python
@dataclass(frozen=True)
class DropEntry:
    slug: str
    name: str
    aliases: tuple[str, ...]
    source: tuple[str, ...]
    required_level: int | None
    purpose: str
    related_topics: tuple[str, ...]
```

Každý záznam by měl obsahovat název, alternativní názvy, zdroj, požadovaný level, účel a související helper témata.

### První datová sada

Z aktuálního průvodce lze připravit základní záznamy pro:

- obsidian — těžební důl, těžební postavy kolem levelu 30, materiál pro další výbavu,
- Krvežíznivou dýku — doporučená zbraň pro šerpu od levelu 170,
- Royal Switcher — zjednodušené točení run, používat hlavně během eventu na runy,
- stehýnka — doporučené krmení mazlíčka,
- semínka — zahrádka, herbaření a pozdější craft ros.

### Odpověď bota

Embed má obsahovat název předmětu, kde jej získat, k čemu slouží, doporučený level, případnou poznámku a související `/pomoc` témata.

### Stav návrhu

Příkaz je navržený, ale není implementovaný. Pro kvalitní první verzi bude potřeba doplnit strukturovaná data o dropu z konkrétních bossů a dungeonů.

## Doporučené pořadí práce

1. Implementovat `/postup`, protože využije současná levelová doporučení.
2. Implementovat `/vybava` pro průměr a schopku.
3. Doplnit PVP data a rozšířit `/vybava`.
4. Připravit strukturovanou databázi pro `/drop`.
5. Implementovat `/drop` a otestovat aliasy i dotazy bez diakritiky.

## Provozní poznámky

Po přidání příkazů je potřeba:

- načíst nový cog v hlavním spouštěcím souboru,
- synchronizovat slash příkazy,
- spustit unit testy,
- otestovat embed odpovědi na testovacím Discord serveru,
- doplnit hráčskou dokumentaci a FAQ.
