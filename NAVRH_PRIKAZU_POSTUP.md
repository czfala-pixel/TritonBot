# Návrh příkazu `/postup`

## Cíl

`/postup` má hráči podle jeho levelu rychle říct, na co se má zaměřit, jakou výbavu řešit a co je vhodný další krok. Odpověď má být kratší než celý průvodce a má fungovat bez dotazování na Google tabulku při každém použití.

Příklad použití:

```text
/postup level:50
```

## Doporučené chování

Příkaz přijme level od 1 do 250. Vybere první milník, pro který platí `min_level <= level <= max_level`, a vrátí embed s doporučením.

Hráč zadává pouze level. Příkaz nevyžaduje oprávnění a může být použitý v běžném kanálu nebo v soukromé odpovědi podle nastavení serveru.

## Struktura dat

Do `services/game_guide_service.py` přidej nový datový model:

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class ProgressionStep:
    slug: str
    title: str
    min_level: int
    max_level: int
    summary: str
    priorities: tuple[str, ...]
    equipment: tuple[str, ...]
    activities: tuple[str, ...]
    next_step: str
    related_topic: str
```

Doporučená data vycházejí ze současného průvodce:

```python
PROGRESSION_STEPS = (
    ProgressionStep(
        slug="start",
        title="Začátek hry",
        min_level=1,
        max_level=49,
        summary="Dokonči rozvoj a připrav se na přechod na level 50.",
        priorities=(
            "Dokončit rozvoj.",
            "Připravit základní výbavu.",
            "Naplánovat přechod na level 50.",
        ),
        equipment=(
            "Základní výbava pro levelování.",
            "Postupně řešit průměr nebo schopku podle zaměření.",
        ),
        activities=(
            "Levelování a dokončení rozvoje.",
            "Příprava na první základní dungeony.",
        ),
        next_step="Na levelu 50 začni pravidelně chodit základní dungeony.",
        related_topic="zacatek",
    ),
    ProgressionStep(
        slug="level-50",
        title="Level 50 až 119",
        min_level=50,
        max_level=119,
        summary="Buduj základní výbavu, těž obsidian a připrav runy.",
        priorities=(
            "Farmit Orčí labyrint, Věž, Slizkou a Pavoučí baronku.",
            "Založit jednu až dvě těžební postavy kolem levelu 30.",
            "Začít připravovat runy průměru nebo schopnosti.",
        ),
        equipment=(
            "Granátová výbava ideálně +9.",
            "Jedák s vysokým průměrem a druhý kus se schopností.",
            "Na 6/7 bonusech řešit kritiku a příšery.",
        ),
        activities=(
            "Cooldown farmení základních dungeonů.",
            "Těžení obsidianu.",
            "Osvícenství.",
        ),
        next_step="Od levelu 120 začni řešit vhodnější šperky a specializaci výbavy.",
        related_topic="obsidian",
    ),
    ProgressionStep(
        slug="level-120",
        title="Level 120 až 159",
        min_level=120,
        max_level=159,
        summary="Vyber si zaměření na průměrnou škodu nebo poškození schopností.",
        priorities=(
            "Rozhodnout se mezi průměrem a schopkou.",
            "Dokončovat runy podle zvoleného zaměření.",
            "Zlepšovat šperky a bonusy.",
        ),
        equipment=(
            "Pro průměr: náhrdelník z ryzího zlata a granátový náramek.",
            "Pro schopku: náramek z ryzího zlata a granátový náhrdelník.",
        ),
        activities=(
            "Solo bossové podle síly postavy.",
            "Eventy na točení run.",
            "Průběžné herbaření a zahrádka.",
        ),
        next_step="Od levelu 160 připrav mounta zaměřeného na nemrtvé.",
        related_topic="vybava",
    ),
    ProgressionStep(
        slug="level-160",
        title="Level 160 až 174",
        min_level=160,
        max_level=174,
        summary="Připrav specializaci na nemrtvé a posiluj bossovou výbavu.",
        priorities=(
            "Pořídit mounta zaměřeného na nemrtvé.",
            "Udržovat bonusy na bossy, průměr a příšery.",
            "Pokračovat v runách a špercích podle zvoleného buildu.",
        ),
        equipment=(
            "Mount s bossem, průměrem, nemrtvými nebo ďáblem a příšerami.",
            "Doplňovat kritiku a další potřebné bonusy.",
        ),
        activities=(
            "Silnější bossové a dungeony.",
            "Farmení materiálů pro další upgrade.",
        ),
        next_step="Na levelu 175 připrav tři mounty podle obsahu, který chceš chodit.",
        related_topic="mount",
    ),
    ProgressionStep(
        slug="level-175",
        title="Level 175 a výše",
        min_level=175,
        max_level=250,
        summary="Specializuj tři mounty podle různých typů obsahu.",
        priorities=(
            "Připravit tři různé mounty.",
            "Rozdělit výbavu podle bossů, dungeonů a typů nepřátel.",
            "Dlouhodobě vylepšovat runy, šperky a bonusy.",
        ),
        equipment=(
            "Mounty podle konkrétního obsahu.",
            "Silná průměrová nebo schopková výbava podle buildu.",
        ),
        activities=(
            "Endgame bossové a dungeony.",
            "Dlouhodobé farmení materiálů a vylepšování výbavy.",
        ),
        next_step="Vyber konkrétní endgame obsah a podle něj dolaď mounty a bonusy.",
        related_topic="mount",
    ),
)
```

Rozsahy se nemají překrývat. Pokud hra později změní level cap nebo přidá nový milník, přidej nový záznam mezi existující kroky a doplň test.

## Servisní funkce

Do `services/game_guide_service.py` přidej:

```python
def get_progression_step(level: int) -> ProgressionStep | None:
    if level < 1:
        return None
    return next(
        (
            step
            for step in PROGRESSION_STEPS
            if step.min_level <= level <= step.max_level
        ),
        None,
    )
```

Tato funkce má být jediným místem, které rozhoduje o výběru milníku. Cog nemá obsahovat vlastní podmínky pro levely.

## Návrh cogu

Do `cogs/game_guide.py` přidej nový slash příkaz:

```python
@app_commands.command(
    name="postup",
    description="Zobrazí doporučený postup podle levelu.",
)
@app_commands.describe(level="Tvůj aktuální level, 1 až 250")
async def progression(
    self,
    interaction: discord.Interaction,
    level: app_commands.Range[int, 1, 250],
) -> None:
    step = get_progression_step(level)
    if step is None:
        await interaction.response.send_message(
            "Pro tento level zatím nemám připravený postup.", ephemeral=True
        )
        return

    embed = discord.Embed(
        title=f"Postup pro level {level}: {step.title}",
        description=step.summary,
        color=discord.Color.gold(),
    )
    embed.add_field(
        name="Priority",
        value="\n".join(f"• {item}" for item in step.priorities),
        inline=False,
    )
    embed.add_field(
        name="Výbava",
        value="\n".join(f"• {item}" for item in step.equipment),
        inline=False,
    )
    embed.add_field(
        name="Aktivity",
        value="\n".join(f"• {item}" for item in step.activities),
        inline=False,
    )
    embed.add_field(name="Další krok", value=step.next_step, inline=False)
    embed.set_footer(
        text=f"Související nápověda: /pomoc tema:{step.related_topic}"
    )
    await interaction.response.send_message(embed=embed)
```

Do importu přidej `get_progression_step`. Příkaz bude součástí současného `GameGuideCog`, takže nebude potřeba nový cog.

## Ukázka odpovědi bota

Pro příkaz:

```text
/postup level:160
```

bot odešle embed přibližně v tomto tvaru:

```text
Postup pro level 160: Level 160 až 174

Připrav specializaci na nemrtvé a posiluj bossovou výbavu.

Priority
• Pořídit mounta zaměřeného na nemrtvé.
• Udržovat bonusy na bossy, průměr a příšery.
• Pokračovat v runách a špercích podle zvoleného buildu.

Výbava
• Mount s bossem, průměrem, nemrtvými nebo ďáblem a příšerami.
• Doplňovat kritiku a další potřebné bonusy.

Aktivity
• Silnější bossové a dungeony.
• Farmení materiálů pro další upgrade.

Další krok
Na levelu 175 připrav tři mounty podle obsahu, který chceš chodit.

Související nápověda: /pomoc tema:mount
```

## Chování při chybě

Discord díky `app_commands.Range[int, 1, 250]` nepustí hodnotu mimo rozsah. Servisní funkce má přesto vracet `None` pro neplatný level, aby byla bezpečná i při použití z testů nebo jiného kódu.

Pokud hráč zadá level, pro který není připravený milník, odpověď má být krátká a nemá vypsat prázdný embed.

## Testy

Do `tests/test_game_guide_service.py` přidej:

```python
def test_progression_step_uses_correct_boundaries(self):
    self.assertEqual(get_progression_step(1).slug, "start")
    self.assertEqual(get_progression_step(50).slug, "level-50")
    self.assertEqual(get_progression_step(120).slug, "level-120")
    self.assertEqual(get_progression_step(160).slug, "level-160")
    self.assertEqual(get_progression_step(175).slug, "level-175")


def test_progression_step_rejects_invalid_level(self):
    self.assertIsNone(get_progression_step(0))
    self.assertIsNone(get_progression_step(-1))
```

Ověř také, že každý milník má `min_level <= max_level`, rozsahy na sebe navazují a každý `related_topic` existuje v `GUIDE_ENTRIES`.

## Doporučené pořadí implementace

1. Přidat `ProgressionStep` a data do servisní vrstvy.
2. Přidat `get_progression_step`.
3. Přidat `/postup` do `GameGuideCog`.
4. Přidat unit testy hranic levelů.
5. Spustit všech 37+ testů a kontrolu syntaxe.
6. Na testovacím Discordu ověřit příkazy `/postup level:50`, `/postup level:120`, `/postup level:160` a `/postup level:175`.
7. Po ověření doplnit příkaz do hráčské dokumentace a FAQ.

## Rozšíření do budoucna

- `/postup level:160 styl:schopka` pro personalizaci podle buildu.
- Tlačítko „Zobrazit související nápovědu“ místo textového odkazu.
- Automatické doporučení dalšího kroku podle uloženého levelu hráče.
- Samostatná data pro konkrétní bossy, dungeony a dropy.
