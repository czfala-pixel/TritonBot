## Design Concept
Tento deck slouží jako formální, vzhůru směřující report o stavu projektu (TritonBot). Odráží administrátorskou perspektivu: je zaměřený na data, identifikaci blokátorů a jasný plán nasazení, bez marketingových přikrášlení. Jako vizuální kotvy volíme The Economist pro informační denzitu a klidnou autoritu a značku Braun pro nekompromisní funkčnost a ostrou geometrii (žádné zaoblené rohy, striktní zarovnání). Paleta a vizuální styl se záměrně vyhýbají klišé „tech/discord bot“ (žádné neonové barvy, tmavé režimy ani fialovo-modré přechody). Místo toho aplikujeme stabilní, chladnou podnikovou paletu („steady · cool white“) s břidlicově modrou a bronzovým akcentem, která komunikuje spolehlivost a dohled. Typografie je postavena na sadě Engineered serif (IBM Plex), která reportu dodává přesný, až institucionální a technický hlas.

## Visual Language
*   **Imagery:** Fotografie jsou minimalizovány a striktně utilitární. Zobrazují pouze reálné, konkrétní objekty z IT prostředí (serverové racky, obrazovky s chybovými logy, bezpečnostní panely), nikdy abstraktní metafory, dekorativní grafiku nebo stylizované "hacker" ilustrace.
*   **Containers:** Přísně kartový systém pro oddělení modulů a rizik. Všechny karty, panely a vložené obrázky mají poloměr rohů přesně 0 px (ostré rohy). Karty využívají jednotnou výplň `surface` a výraznou 4px akcentní linku na levém okraji. Rámované obrázky jsou bez ohraničení (žádný tah, žádný stín).
*   **Icons:** Solid styl, využívány velmi střídmě – primárně jako indikátory stavu (splněno, blokováno, riziko) v seznamech a u KPI metrik.
*   **Dataviz:** Tabulky a grafy s vysokou hustotou informací. Primární datové řady využívají `chart-primary`, sekundární a referenční hodnoty ustupují do `chart-secondary` a šedých tónů. Žádné 3D efekty.
*   **Motif:** Tenká 2px horizontální linka v barvě `divider` oddělující hlavičku od obsahu na každém slidu, fungující jako stabilní technický blueprint.

## Layout Directives
*   **Global:** Okraje stránky 60 px. Čísla stránek a zdrojové poznámky zarovnány dolů. Striktní mřížkové zarovnání obsahu doleva. Skupiny datových bodů a KPI metrik držet vizuálně vyvážené bez zbytečného bílého prostoru.
*   **Cover:** Pouze název, jeden podtitul a meta informace (datum/autor). Žádný body text ani loga partnerů.
*   **Table of Contents:** Neaplikuje se (není v osnově).
*   **Section Dividers:** Neaplikuje se (není v osnově).
*   **Closing:** Neaplikuje se (není v osnově).

**Slide map:**

| id | pattern | image layout | cutouts | density |
|---|---|---|---|---|
| cover | titulní slide s datovým pruhem na horním okraji | cover-strip-top(modern server architecture) | none | low |
| executive | čtyři klíčové KPI metriky v horizontálním rozložení | none | none | medium |
| done | mřížka osmi hotových funkčních modulů s poznámkami | none | none | high |
| tests | přehled čtyř lokálně ověřených testovacích kroků | none | none | medium |
| blockers | seznam čtyř P1 blokátorů vedle obrazovky s logy | side@right(server error log screen) | none | medium |
| roadmap | nativní časová osa pěti etap nasazení bota | none | none | medium |
| risks | šest definovaných rizik s rozhodnutími vedle bezpečnostního panelu | side@left(security access panel) | none | high |
| next | lineární posloupnost šesti nejbližších kroků | none | none | high |

## Design Tokens

**Colors:**

| token | hex | usage |
|---|---|---|
| primary | #304C59 | hlavní nadpisy, klíčové prvky, ikony |
| body-text | #1C2326 | standardní text, odstavce, odrážky |
| secondary-text | #5B6B73 | meta text, poznámky, popisky os |
| background | #F4F7F6 | pozadí všech stránek |
| surface | #E6ECEA | výplň obsahových karet a panelů |
| accent | #C3955E | KPI čísla, varování, akcentní linky na kartách |
| accent-text | #886133 | accent for text under 24 px (added by the slides add-on: accent is 2.25:1 on surface) |
| divider | #D1D8DB | oddělovací čáry, hranice tabulek, motiv |
| chart-primary | #304C59 | chart data series only — never card fills, icons, or non-chart borders |
| chart-secondary | #A2B5BC | chart data series only — never card fills, icons, or non-chart borders |
| chart-secondary-text | #546B74 | chart-secondary for text under 24 px (added by the slides add-on: chart-secondary is 1.77:1 on surface) |

**Text roles:**

| role | family | size (px) | weight | color | applies_to |
|---|---|---|---|---|---|
| display | IBM Plex Serif | 64 | 700 | primary | cover title |
| heading | IBM Plex Serif | 36 | 700 | body-text | page titles |
| body | IBM Plex Sans | 22 | 400 | body-text | paragraphs, standard lists |
| data | IBM Plex Sans | 44 | 700 | accent-text | KPI figures |
| caption | IBM Plex Sans | 16 | 400 | secondary-text | sources, notes, footers |
| code | JetBrains Mono | 18 | 400 | secondary-text | filenames, technical commands |

## Guardrails
*   **Forbidden:** Zcela se vyvarujte "tech" klišé jako je neonová modrá, fialové přechody nebo tmavé pozadí evokující herní styl.
*   **Forbidden:** Nepoužívejte zaoblené rohy na žádném prvku (kartách, grafech, obrázcích) – report vyžaduje ostrý, institucionální vzhled.
*   **Forbidden:** Žádné abstraktní dekorativní ikony nebo vektorové ilustrace nahrazující chybějící data; pokud není k dispozici konkrétní graf, použijte text v kartách.
*   **Size floors:** body ≥20px, caption ≥14px, table text ≥14px. Při nedostatku místa na slidech s vysokou hustotou (např. *done*, *risks*) zredukujte padding karet dříve, než snížíte velikost písma pod 20px.

## Color contrast
Checked by the slides add-on against the Colors table (WCAG contrast: text under 24 px — under 19 px at font-weight 700+ — needs 4.5:1; larger text and meaningful graphics need 3:1).
Text under 24 px uses only colors whose row says "any text" or the listed smaller-text variant (the -text rows added to the Colors table); card titles, subheads and labels under 24 px count as smaller text unless their font-weight is 700+. Keep the original accent hex for fills, lines, charts and large numerals. Text on a card, tag or icon tile filled with one of these colors uses the token its row gives "as a fill" — never another accent.

| token | hex | lowest contrast on the deck's backgrounds | text use |
|---|---|---|---|
| primary | #304C59 | 7.61:1 on surface | any text; as a fill, text on it: background (8.45:1) |
| body-text | #1C2326 | 13.31:1 on surface | any text |
| secondary-text | #5B6B73 | 4.62:1 on surface | any text |
| accent | #C3955E | 2.25:1 on surface | graphics and fills only; use #886133 (accent-text) for any text; as a fill, text on it: body-text (5.90:1) |
| chart-primary | #304C59 | 7.61:1 on surface | any text; as a fill, text on it: background (8.45:1) |
| chart-secondary | #A2B5BC | 1.77:1 on surface | graphics and fills only; use #546B74 (chart-secondary-text) for any text; as a fill, text on it: body-text (7.49:1) |

## Image frames
Before writing a page with frames, follow visuals/generation.md relative to the Slides SKILL.md and obtain its assets. Use the listed coordinates (px, x and y from the top left) only on the 1280×720 reference canvas. On any other canvas, reflow all frames, text boxes and panels within the actual page bounds, keeping each listed aspect_ratio. Generate one image per frame with exactly the listed aspect_ratio and place each image in its own frame (cover-fit); never reuse one image for several frames. Text boxes are where the layout expects the page text; when a layout lists no title box, the page title goes at the top of its first text box, in the same column — page titles and source notes never run across an image frame.
A text box given as w×h is available space beside the image, not a fill target. Estimate at the Text role sizes; keep each heading with its lines and each note with its group, about one line apart. Center the stack in the usable box unless intentional whitespace is specified. Leave spare space around it: do not add filler, force sizes up or pin a note to the bottom.

| id | layout | image frame(s): x, y, w×h → aspect_ratio | text box(es): x, y, w×h or width (lines) |
|---|---|---|---|
| cover | cover-strip-top | 0, 0, 1280×320 → 4:1 | 60, 404, 900 wide — title (at most 2 lines, never one word on a line), one subtitle line, one meta line |
| blockers | side@right | 800, 0, 480×720 → 2:3 | 60, 120, 680×544 |
| risks | side@left | 0, 0, 480×720 → 2:3 | 540, 120, 680×544 |
