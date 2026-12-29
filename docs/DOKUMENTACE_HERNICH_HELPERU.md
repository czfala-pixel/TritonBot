# Herní helper příkazy

Nové příkazy slouží k rychlému vyhledání rad pro Metin2 Stellaria. Hráči tak nemusí opakovaně hledat stejné informace v chatu.

## Kompletní seznam nových příkazů

### `/pomoc`

Zobrazí podrobnou radu podle vybraného tématu.

Použití:

```text
/pomoc tema:Začátek hry
```

Po zadání příkazu Discord nabídne seznam dostupných témat. Stačí vybrat jedno z nich.

### `/pomoc-hledat`

Vyhledá herní radu podle slova nebo části tématu.

Použití:

```text
/pomoc-hledat dotaz:obsidian
/pomoc-hledat dotaz:runy
/pomoc-hledat dotaz:mount
/pomoc-hledat dotaz:mazlíček
```

Vyhledávání funguje s diakritikou i bez ní. Například tyto dotazy jsou rovnocenné:

```text
/pomoc-hledat dotaz:tezeni
/pomoc-hledat dotaz:těžení
```

## Kompletní seznam dostupných témat

### 1. Začátek hry

Základní postup pro nového hráče od začátku hry po první dungeonovou výbavu.

```text
/pomoc tema:Začátek hry
/pomoc-hledat dotaz:nováček
/pomoc-hledat dotaz:level 50
```

### 2. Osvícenství

Rady k osvícenství, třem úkolům, otázkám a pomůcce.

```text
/pomoc tema:Osvícenství
/pomoc-hledat dotaz:osvícko
/pomoc-hledat dotaz:otázky
```

### 3. Těžení obsidianu

Informace o těžení obsidianu, kopáčích a těžebních postavách.

```text
/pomoc tema:Těžení obsidianu
/pomoc-hledat dotaz:obsidian
/pomoc-hledat dotaz:tezeni
/pomoc-hledat dotaz:ruda
```

### 4. Runy průměr a schopnost

Rady k runám, Royal Switcheru, průměru, schopnosti a eventům na točení run.

```text
/pomoc tema:Runy průměr a schopnost
/pomoc-hledat dotaz:runy
/pomoc-hledat dotaz:Royal Switcher
```

U tohoto tématu jsou dostupné také odkazy na eventové rozpisy.

### 5. Šerpy

Doporučení k první šerpě, dýkám, zvonu, průměru, schopnosti a bonusům.

```text
/pomoc tema:Šerpy
/pomoc-hledat dotaz:šerpa
/pomoc-hledat dotaz:dýky
/pomoc-hledat dotaz:zvon
```

### 6. Šperky a výbava

Přehled doporučených šperků pro průměrnou škodu a poškození schopností.

```text
/pomoc tema:Šperky a výbava
/pomoc-hledat dotaz:šperky
/pomoc-hledat dotaz:průměr
/pomoc-hledat dotaz:schopka
```

### 7. Mount / jezdecké zvíře

Rady k mountům podle levelu, bossů, průměru, příšer a nemrtvých.

```text
/pomoc tema:Mount / jezdecké zvíře
/pomoc-hledat dotaz:mount
/pomoc-hledat dotaz:nemrtvý
```

### 8. Herbaření a zahrádka

Informace o sázení semínek, herbaření, zahrádce, růžích a hnojivech.

```text
/pomoc tema:Herbaření a zahrádka
/pomoc-hledat dotaz:herbaření
/pomoc-hledat dotaz:semínka
/pomoc-hledat dotaz:rosy
```

### 9. Battlepass

Doporučení, jak rychleji plnit battlepass a které aktivity lze přeskočit.

```text
/pomoc tema:Battlepass
/pomoc-hledat dotaz:battlepass
/pomoc-hledat dotaz:rybaření
```

### 10. Mazlíčci

Rady ke krmení mazlíčků, jejich levelování a pozdějšímu vylepšení bonusů.

```text
/pomoc tema:Mazlíčci
/pomoc-hledat dotaz:mazlíček
/pomoc-hledat dotaz:pet
/pomoc-hledat dotaz:stehýnka
```

### 11. Rozložení oken

Tipy k hraní na více oknech, více monitorech a nastavení `Settings.cfg`.

```text
/pomoc tema:Rozložení oken
/pomoc-hledat dotaz:okna
/pomoc-hledat dotaz:Settings.cfg
```

## Časté dotazy

### Proč mi `/pomoc-hledat dotaz:tezeni` zobrazí i Battlepass?

Protože část rady k Battlepassu zmiňuje těžení rudy. Hlavní výsledek je **Těžení obsidianu**; druhý výsledek je související zmínka.

### Musím psát dotazy s diakritikou?

Nemusíš. Dotazy `tezeni` a `těžení` fungují stejně. Stejně fungují například `mazlicek` a `mazlíček` nebo `serpy` a `šerpy`.

### Co mám zadat, když nevím přesný název tématu?

Použij `/pomoc-hledat` s krátkým slovem. Vhodné jsou například `runy`, `obsidian`, `mount`, `výbava`, `herbaření`, `battlepass` nebo `mazlíček`.

### Proč vyhledávání nic nenašlo?

Zkus kratší dotaz. Místo celé věty `jak správně těžit obsidian na kopáčovi` použij `obsidian` nebo `těžení`.

### Jak zobrazím celý návod k tématu?

Použij `/pomoc` a vyber téma ze seznamu. Příkaz `/pomoc-hledat` slouží hlavně k rychlému nalezení souvisejících témat.

### Kde najdu event na točení run?

Použij `/pomoc tema:Runy průměr a schopnost`. Odpověď obsahuje odkazy na eventové rozpisy.

### Jaký je rozdíl mezi průměrem a schopkou?

Průměrná škoda a poškození schopností jsou dvě různé cesty výbavy. Použij `/pomoc tema:Šperky a výbava` nebo `/pomoc-hledat dotaz:průměr` či `schopka`.

### Jaké šperky jsou doporučené na průměr?

Průvodce uvádí náhrdelník z ryzího zlata a granátový náramek. Podrobnosti zobrazí `/pomoc-hledat dotaz:průměr`.

### Jaké šperky jsou doporučené na schopku?

Průvodce uvádí náramek z ryzího zlata a granátový náhrdelník. Podrobnosti zobrazí `/pomoc-hledat dotaz:schopka`.

### Kdy řešit mounta na nemrtvé?

Podle průvodce se mount zaměřený na nemrtvé řeší od levelu 160. Použij `/pomoc tema:Mount / jezdecké zvíře`.

### Musím mít dobré bonusy mazlíčka hned na začátku?

Podle průvodce je důležitější mazlíčka rychle nakrmit alespoň na level 100. Začni příkazem `/pomoc-hledat dotaz:mazlíček`.

### Musím točit runy kdykoliv, když mám materiál?

Průvodce doporučuje točit věci během eventu na točení run a uvádí také Royal Switcher. Použij `/pomoc-hledat dotaz:runy`.

### Kde jsou uložené informace helperů?

Odpovědi jsou uložené přímo v botovi. Příkazy proto fungují rychle a nevyžadují načítání Google tabulky při každém dotazu.

## Když vyhledávání nic nenajde

Zkus kratší nebo obecnější dotaz. Vhodné jsou dotazy `runy`, `šerpy`, `mount`, `výbava`, `herbaření`, `battlepass` a `mazlíček`.

## Zdroj informací

Obsah helperů vychází z průvodce **Ingilingibingii Stellaria Guide**, který je uložený ve veřejně sdílené Google tabulce. Odpovědi jsou uložené přímo v botovi, takže příkazy fungují rychle a nevyžadují načítání tabulky při každém dotazu.
