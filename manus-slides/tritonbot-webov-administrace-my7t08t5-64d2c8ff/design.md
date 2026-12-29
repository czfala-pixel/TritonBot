## Design Concept

Tento report slouží jako technická zpráva a přehled architektury pro vedení či technický tým. Volíme postoj striktního, daty řízeného reportingu, který upřednostňuje fakta a strukturu před vizuální exhibicí. Vizuální kotvou je The Economist (pro analytickou čistotu a datovou hustotu) kombinovaný s principy Edwarda Tufteho (vysoký poměr dat vůči inkoustu, eliminace vizuálního šumu). Z těchto zdrojů přebíráme striktní mřížku, paletu založenou na neutrálních tónech a maximální čitelnost technických informací.

Běžným klišé pro administraci botů a serverů je „cyberpunkový“ vzhled (černé pozadí, neonově modré nebo zelené texty). Tomuto se zcela vyhneme. Místo toho volíme paletu `steady · harbor`, která působí institucionálně a spolehlivě. Teplota je chladná, evokující serverové prostředí a čistý kód. Primární barvou je hluboká přístavní modř na světle šedomodrém pozadí, doplněná o tlumenou cihlovou barvu pro zvýraznění kritických stavů či klíčových metrik. 

Pro typografii je zvolen set Engineered serif (IBM Plex Serif a IBM Plex Sans), který dodává textu přesný, institucionální a inženýrský charakter, ideální pro technickou dokumentaci a reporty.

## Visual Language

*   **Imagery:** Fotografie jsou omezeny na minimum a zobrazují výhradně konkrétní fyzickou realitu serverové infrastruktury (datacentra, detailní záběry na hardwarové zámky nebo stavové diody). Zcela zakázány jsou abstraktní ilustrace, svítící vektory nebo dekorativní výplně. Fotografie slouží pouze jako kontextuální ukotvení na vybraných snímcích, zbytek dokumentu spoléhá na nativní schémata a diagramy.
*   **Containers:** Přístup založený na kartách smíchaný s čistým bílým prostorem. Všechny karty, panely a ohraničení obrázků mají poloměr rohů přesně 0 px (ostré hrany pro technický vzhled). Okraje jsou bez tahů (no stroke) a bez stínů. Akcentní pruh je umístěn vždy vlevo. Jednotná výplň povrchu paralelních karet na snímku je světlý neutrální odstín odvozený z pozadí. Fotografie jsou vkládány bez ohraničení.
*   **Icons:** Solid (vyplněné), používané striktně pro identifikaci systémových komponent (server, databáze, uživatel, zámek) a stavů, nikdy jako prázdná dekorace.
*   **Dataviz:** Tabulky mají čistý design s tenkými horizontálními linkami, bez vertikálních dělicích čar. Grafy a diagramy používají primární barvu pro hlavní datovou řadu či klíčový procesní tok, sekundární řady ustupují do neutrálních šedých tónů. Akcentní barva je vyhrazena pouze pro chyby, upozornění nebo milníky.
*   **Motif:** Tenká 2px horizontální linka v primární barvě umístěná vždy pod hlavním nadpisem snímku, která vizuálně odděluje navigační/titulní zónu od datového obsahu.

## Layout Directives

*   **Global:** Okraje stránky 40 px ze všech stran. Zarovnání textu striktně doleva pro maximální čitelnost. Fixní horní region pro nadpis a motiv. Obsah je vizuálně vyvažován s ohledem na technické diagramy, úmyslný bílý prostor pomáhá oddělit logické bloky.
*   **Cover:** Pouze název, podtitul a meta řádek (datum). Žádný dlouhý text, loga ani navigační prvky.
*   **Table of contents:** (V osnově chybí, pokud by se generoval, musí mít formu strukturované mřížky s jasnými čísly sekcí).
*   **Section dividers:** (V osnově chybí, pokud by se generovaly, pouze číslo sekce a název s jednou vysvětlující větou).
*   **Closing:** Zrcadlí úvodní snímek, obsahuje pouze finální verdikt a kontakt.
*   **Slide map:**

| id | pattern | image layout | cutouts | density |
|---|---|---|---|---|
| cover | titulní snímek s datovým pozadím | cover-band-bottom(server rack in a modern data center) | none | low |
| why | tři cíle projektu | none | none | medium |
| architecture | nativní diagram architektury | none | none | medium |
| security | pět bezpečnostních principů s ilustrací | side@left(macro shot of a server hardware security lock) | none | medium |
| dashboard | šest funkcí rozhraní | none | none | high |
| events | pět funkcí správy akcí | none | none | medium |
| timers | pět funkcí timerů a integrace | none | none | medium |
| deployment | nativní flow diagram nasazení | none | none | high |
| validation | tři výsledky a jedno omezení | inset@right(close up of green glowing server status lights) | none | medium |
| next | roadmapa šesti prioritních kroků | none | none | high |

## Design Tokens

*   **Colors:**

| token | hex | usage |
|---|---|---|
| primary | #0C4A7A | hlavní nadpisy, klíčové tvary, aktivní prvky diagramů |
| body-text | #15232F | běžný text, odstavce, odrážky |
| secondary-text | #4A5D6E | popisky, meta informace, podřízený text |
| page-background | #F1F6F8 | barva pozadí všech snímků |
| card-surface | #E5EBED | výplň obsahových karet a panelů |
| divider | #D0DCE2 | tenké dělicí linky v tabulkách a okraje nativních tvarů |
| accent | #DA6D5D | chybové stavy, kritická upozornění, klíčové metriky |
| accent-text | #B93C2A | accent for text under 24 px (added by the slides add-on: accent is 2.75:1 on card-surface) |

*   **Text roles:**

| role | family | size (px) | weight | color | applies_to |
|---|---|---|---|---|---|
| display | IBM Plex Serif | 64 | 700 | primary | cover title |
| heading | IBM Plex Serif | 36-44 | 700 | primary | page titles |
| body | IBM Plex Sans | 22-26 | 400 | body-text | paragraphs and bullets |
| data | IBM Plex Sans | 28-36 | 700 | primary | KPIs and key metrics |
| caption | IBM Plex Sans | 14-18 | 400 | secondary-text | sources, notes, meta info |
| code | JetBrains Mono | 18-20 | 400 | body-text | technical terms, paths, code snippets |

## Guardrails

*   **Forbidden:** 
    *   Nepoužívejte tmavý režim, neonové barvy ani "hacker/cyber" estetiku.
    *   Žádné zaoblené rohy u karet nebo tvarů – udržujte striktně ostré hrany.
    *   Nenahrazujte nativní diagramy (architektura, deployment) prostými textovými odrážkami.
    *   Žádné abstraktní dekorativní fotografie (vždy pouze konkrétní hardwarové/fyzické scény, pokud je obraz použit).
*   **Size floors:** body ≥20px, caption ≥14px, chart labels ≥14px, code ≥16px.

## Color contrast
Checked by the slides add-on against the Colors table (WCAG contrast: text under 24 px — under 19 px at font-weight 700+ — needs 4.5:1; larger text and meaningful graphics need 3:1).
Text under 24 px uses only colors whose row says "any text" or the listed smaller-text variant (the -text rows added to the Colors table); card titles, subheads and labels under 24 px count as smaller text unless their font-weight is 700+. Keep the original accent hex for fills, lines, charts and large numerals. Text on a card, tag or icon tile filled with one of these colors uses the token its row gives "as a fill" — never another accent.

| token | hex | lowest contrast on the deck's backgrounds | text use |
|---|---|---|---|
| primary | #0C4A7A | 7.66:1 on card-surface | any text; as a fill, text on it: page-background (8.46:1) |
| body-text | #15232F | 13.27:1 on card-surface | any text |
| secondary-text | #4A5D6E | 5.65:1 on card-surface | any text |
| accent | #DA6D5D | 2.75:1 on card-surface | graphics and fills only; use #B93C2A (accent-text) for any text; as a fill, text on it: body-text (4.81:1) |

## Image frames
Before writing a page with frames, follow visuals/generation.md relative to the Slides SKILL.md and obtain its assets. Use the listed coordinates (px, x and y from the top left) only on the 1280×720 reference canvas. On any other canvas, reflow all frames, text boxes and panels within the actual page bounds, keeping each listed aspect_ratio. Generate one image per frame with exactly the listed aspect_ratio and place each image in its own frame (cover-fit); never reuse one image for several frames. Text boxes are where the layout expects the page text; when a layout lists no title box, the page title goes at the top of its first text box, in the same column — page titles and source notes never run across an image frame.
A text box given as w×h is available space beside the image, not a fill target. Estimate at the Text role sizes; keep each heading with its lines and each note with its group, about one line apart. Center the stack in the usable box unless intentional whitespace is specified. Leave spare space around it: do not add filler, force sizes up or pin a note to the bottom.

| id | layout | image frame(s): x, y, w×h → aspect_ratio | text box(es): x, y, w×h or width (lines) |
|---|---|---|---|
| cover | cover-band-bottom | 0, 272, 1280×448 → 21:9 | 60, 34, 1160 wide — title (at most 2 lines, never one word on a line), one subtitle line, one meta line |
| security | side@left | 0, 0, 480×720 → 2:3 | 540, 120, 680×544 |
| validation | inset@right | 748, 65, 472×590 → 4:5 | 60, 120, 600×535 |
