from __future__ import annotations

from dataclasses import dataclass
import unicodedata


@dataclass(frozen=True)
class GuideEntry:
    slug: str
    title: str
    aliases: tuple[str, ...]
    summary: str
    details: tuple[str, ...]
    links: tuple[str, ...] = ()

    @property
    def searchable_text(self) -> str:
        return " ".join((self.slug, self.title, *self.aliases, self.summary, *self.details))


GUIDE_ENTRIES: tuple[GuideEntry, ...] = (
    GuideEntry(
        "zacatek",
        "Začátek hry",
        ("start", "nováček", "level 50", "level 1"),
        "Po rozvoji se posuň na level 50 a začni na cooldown farmit základní dungeony.",
        (
            "Základ pro první postup tvoří Orčí labyrint, Věž, Slizká a Pavoučí baronka.",
            "Z dungeonů si postupně nadropuj výbavu pro svůj level a vylepšuj ji na granátové věci +9.",
            "Vyplatí se mít jedák s vysokým průměrem a druhý kus se schopností.",
            "Na 6/7 bonusech se zaměř na kritiku a příšery. HUčko se podle průvodce na tomto místě netočí.",
        ),
    ),
    GuideEntry(
        "osvicenstvi",
        "Osvícenství",
        ("osvícko", "otázky", "pomůcka"),
        "Osvícenství má tři části a vyplatí se mít teleport přímo k NPC.",
        (
            "Při pěti správných odpovědích z pěti se podle průvodce vyplatí dokoupit pokus za 2b.",
            "Vlastní kopáč šamanka usnadní pravidelné osvícenství i buffování.",
        ),
    ),
    GuideEntry(
        "obsidian",
        "Těžení obsidianu",
        ("těžení", "ruda", "důl", "kopáč"),
        "Obsidian se hodí průběžně až do maximálního levelu.",
        (
            "Vyplatí se založit jednu až dvě další postavy, dostat je na level 30 a poslat je těžit.",
            "Obsidian slouží jako výdělek i jako materiál pro další výbavu.",
            "Průvodce doporučuje kopáče šamanku kvůli vlastnímu buffu.",
        ),
    ),
    GuideEntry(
        "runy",
        "Runy průměr a schopnost",
        ("runa", "prům", "schopka", "switcher", "royal switcher"),
        "Runy se vyplatí točit hlavně během eventu na točení run.",
        (
            "Odemkni si titul pro zjednodušené točení run, tedy Royal Switcher.",
            "Cíl je mít 3x3 věci; slabé kombinace mají podle průvodce nízkou prodejní cenu.",
            "Aktuální eventový rozpis je dostupný na odkazech níže.",
        ),
        ("https://osviceni-stellarka.rf.gd/eventy.html", "https://eventy.g6.cz"),
    ),
    GuideEntry(
        "serpy",
        "Šerpy",
        ("šerpa", "plátno", "dýky", "zvon"),
        "První šerpa může být základní; později se vyplatí řešit vhodnou zbraň a bonusy.",
        (
            "Pro HU charakter průvodce doporučuje dýky, pro MHU charakter zvon.",
            "Jako levný základ uvádí Krvežíznivou dýku od levelu 170.",
            "Doporučený cíl pro dýku je přibližně 59 průměru a 24 schopnosti.",
            "Na 6/7 bonusech se hodí kritika a příšery.",
        ),
    ),
    GuideEntry(
        "vybava",
        "Šperky a výbava",
        ("šperky", "náramek", "náhrdelník", "průměr", "poškození schopností"),
        "Výbavu vybírej podle toho, zda stavíš průměrnou škodu nebo poškození schopností.",
        (
            "Na průměrnou škodu průvodce uvádí náhrdelník z ryzího zlata a granátový náramek.",
            "Na poškození schopností uvádí náramek z ryzího zlata a granátový náhrdelník.",
            "Tato kombinace se podle průvodce výrazněji vyplatí od levelu 120.",
            "Na schopkové výbavě je uveden cap kritiky 380; průměrová a PVP výbava cap nemá.",
        ),
    ),
    GuideEntry(
        "mount",
        "Mount / jezdecké zvíře",
        ("mounti", "jezdec", "nemrtvý", "ďábel"),
        "Mount vybírej podle levelu a typu obsahu, který farmíš.",
        (
            "Do levelu 160 stačí základní mount s průměrem, příšerami a bossy.",
            "Od levelu 160 se hodí mount zaměřený na nemrtvé.",
            "Od levelu 175 průvodce počítá se třemi různými mounty podle obsahu.",
        ),
    ),
    GuideEntry(
        "herbareni",
        "Herbaření a zahrádka",
        ("herbaření", "zahrádka", "semínka", "rosy", "hnojivo"),
        "Sázej semínka od začátku a průběžně leveluj herbaření.",
        (
            "Herbaření stačí držet na hlavní postavě.",
            "Přebytky semínek lze prodat na tržnici.",
            "Později se hodí pro craft silnějších ros pro hlavní postavu i buffy.",
            "S hnojivy není potřeba spěchat, pokud nemáš dostatek yangů.",
        ),
    ),
    GuideEntry(
        "battlepass",
        "Battlepass",
        ("battle pass", "bp", "rybaření", "metiny"),
        "Battlepass lze urychlit přeskočením některých aktivit za DM a následným běžným hraním.",
        (
            "Průvodce doporučuje přeskočit rybaření a těžení rudy za DM.",
            "Metiny lze dělat v Zeleném údolí.",
            "Zbytek se dá dokončit běžným hraním podle aktuálního battlepassu.",
        ),
    ),
    GuideEntry(
        "mazlicek",
        "Mazlíčci",
        ("mazlíček", "pet", "krmení", "stehýnka"),
        "Mazlíčka začni krmit co nejdříve a dostaň ho alespoň na level 100.",
        (
            "Podle průvodce není na začátku rozhodující, jaké bonusy mazlíček má.",
            "Jako výhodné krmení jsou uvedena stehýnka.",
            "Později lze mazlíčka přetočit do lepších bonusů.",
        ),
    ),
    GuideEntry(
        "okna",
        "Rozložení oken",
        ("obrazovky", "settings.cfg", "více oken"),
        "Rozložení oken si nastav podle počtu monitorů a postav, které současně hraješ.",
        (
            "Průvodce zmiňuje hraní tří oken na jedné obrazovce i rozložení na dvou obrazovkách.",
            "Konfigurace hry je uvedena jako `Stellaria -> Settings.cfg`.",
        ),
    ),
)


def normalize(value: str) -> str:
    """Odstraní diakritiku a sjednotí text pro hledání."""
    normalized = unicodedata.normalize("NFKD", value)
    return "".join(char for char in normalized if not unicodedata.combining(char)).casefold().strip()


def get_entry(slug: str) -> GuideEntry | None:
    key = normalize(slug)
    return next((entry for entry in GUIDE_ENTRIES if normalize(entry.slug) == key), None)


def search_entries(query: str, limit: int = 5) -> tuple[GuideEntry, ...]:
    query = normalize(query)
    if not query or limit < 1:
        return ()
    matches = [entry for entry in GUIDE_ENTRIES if query in normalize(entry.searchable_text)]
    return tuple(matches[:limit])
