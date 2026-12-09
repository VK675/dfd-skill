# 06 - How industry makes architecture / data-flow diagrams readable

Research date: 2026-12-09. Method: WebSearch + WebFetch. Status tags:
- **[V]** verified: I fetched the page and the statement is in its text.
- **[S]** search snippet only: seen in a search result summary, page not read in full. Treat as probable.
- **[X]** looked for it and did NOT find it (do not assume it exists).

## 0. Source status at a glance

| Source | URL | Status |
|---|---|---|
| Azure Well-Architected, "Create architecture design diagrams" | https://learn.microsoft.com/en-us/azure/well-architected/architect-role/design-diagrams | [V] best single source |
| Azure icons page (do/don't) | https://learn.microsoft.com/en-us/azure/architecture/icons/ | [V] |
| C4 diagram review checklist | https://c4model.com/diagrams/checklist | [V] |
| C4 notation page | https://c4model.com/diagrams/notation | [V] |
| MS Learn threat-modeling DFD elements | https://learn.microsoft.com/en-us/training/modules/tm-create-a-threat-model-using-foundational-data-flow-diagram-elements/1b-elements | [V] (shapes are images; text only lists element roles) |
| AWS Architecture Icons page | https://aws.amazon.com/architecture/icons/ | [V] but contains NO drawing rules |
| AWS icon deck: numbered callouts, groups (slideshare copies of the official PPT) | e.g. https://www.slideshare.net/slideshow/awsarchitectureiconsdeckfordarkbg02062024pptx/266328392 | [S] |
| AWS networking best-practices conventions (aws.github.io, community project) | https://aws.github.io/aws-networking-best-practices/community/conventions/ | [V] (a community repo under the AWS GitHub org, not the AWS icon team) |
| "AWS architecture diagrams guidelines" (AWS Community Builder, personal opinion) | https://dev.to/aws-builders/aws-architecture-diagrams-guidelines-595d | [V], NOT official |
| Google Cloud diagram guidance | https://cloud.google.com/blog/topics/developers-practitioners/introducing-google-cloud-architecture-diagramming-tool | [S] only. Claim "user on the left" comes from Google diagram-kit slides seen in search. `docs.cloud.google.com/architecture/blueprints/diagramming-best-practices` returned 404 [X] |
| GOV.UK accessible maps (GDS) | https://services.blog.gov.uk/2023/02/22/why-you-need-to-make-your-maps-accessible | [V]. About service maps, not DFDs. NHS-specific guidance [X] |
| Nielsen Norman Group on diagrams/flowcharts | - | [X] nothing relevant found |
| Atlassian/Confluence diagram tips | - | [X] nothing authoritative found |
| IBM Carbon data-viz colour palettes | https://carbondesignsystem.com/data-visualization/color-palettes/ | [S] (IBM design-language page fetch returned nothing usable) |
| draw.io "Consistency makes technical diagrams easier to read" | https://www.drawio.com/blog/consistent-diagrams | [V] |
| Miro "8 common pitfalls" | https://miro.com/blog/avoid-mistakes-make-diagram/ | [V] |
| Salesforce Trailhead diagramming best practices | https://trailhead.salesforce.com/content/learn/modules/diagramming-essentials/explore-diagramming-best-practices | [V] (generic: clarity, consistency, contrast) |
| Nulab flowchart rules | https://www.nulab.com/learn/design-and-ux/keep-it-simple-follow-flowchart-rules-for-better-diagrams | [V] |
| SSW rules: architecture diagram | https://www.ssw.com.au/rules/architecture-diagram | [V] consultancy, uses draw.io |
| SAP architecture diagram guidance | https://architecture.learning.sap.com/docs/community/diagrams | [V] (thin: same line styles, same icon size, official arrows) |
| Kozar, "The Technique of Data Flow Diagramming" (university text, classic Yourdon/Gane-Sarson style) | https://spot.colorado.edu/~kozar/DFDtechnique.html | [V] |
| Visual Paradigm, layout rules for DFDs | https://skills.visual-paradigm.com/?p=647 | [V] (vendor blog; the ">2 crossings" and ">4 flows per process" numbers are its heuristics, not a standard) |
| Lucidchart DFD tutorial | https://lucid.co/blog/data-flow-diagram-tutorial | [S] |
| OWASP Threat Dragon diagrams doc | https://owasp.github.io/www-project-threat-dragon/docs-1/diagrams | not read (redirect). Trust boundary facts below are [S] |
| Microsoft Threat Modeling Tool: trust boundary drawn as red dotted line | https://learn.microsoft.com/en-us/azure/security/azure-security-threat-modeling-tool-feature-overview | [S] |

Honest gap: AWS has no readable official "how to draw" page that I could fetch. The strongest AWS-specific rules (numbered callouts: black circle, bold white number, linear order) are [S].

## 1. Findings by theme

### 1.1 Direction and where actors go
- Azure WAF, C4 and Kozar do not mandate direction, but Kozar: "Place external entities on the margins or edges of the diagram. Generally move processes from top to bottom and left to right." [V]
- SSW: one data-flow direction across all docs, top-to-bottom recommended; exceptions (analytics, partner sources) go perpendicular to the main flow. [V]
- Nulab: "Always format your flow from left to right or top to bottom"; route return lines beneath so they do not overlap. [V]
- Visual Paradigm: external entities on one edge, processes in the centre, data stores on the opposite side, "so the spatial layout reflects the data path". [V]
- Google kit slides: user elements on the left because the flow starts there. [S]
- Our reading: primary actor on the left (or top), stores at the far right (or bottom), one direction for the whole diagram.

### 1.2 Numbered sequence
- AWS icon deck: numbered callouts "draw attention to process steps", black circle with bold white number, linear order (left-to-right, top-to-bottom or clockwise), one callout size per diagram, explain steps in text outside the diagram. [S]
- AWS community conventions: "Put explanatory text in callouts, not in the image" and short labels under icons. [V]
- Kozar (classic DFD): number processes (1, 2, 3), decompose with decimals (14 -> 14.1...), stores D1, D2... [V]
- Azure WAF says nothing about numbering [X] (I did not find the Azure Architecture Center contributor rules on numbered steps).

### 1.3 Grouping, zones, boundaries
- Azure WAF: "Provide clear... labels for each icon, grouping container, and relationship"; context diagrams "always include an explicit boundary so readers don't have to infer scope". [V]
- SSW: group related components in boxes; show out-of-scope items (legacy, partner, unbuilt) in their own box. [V]
- AWS community builder: group related components in dashed boxes. [V, not official]
- Threat modelling: trust boundary = where trust level changes as data flows (MS Learn [V]); MS Threat Modeling Tool draws it as red dotted line [S]; OWASP DFD guidance: flows crossing boundaries get protocol/encryption annotations (Azure WAF [V]).
- AWS: use preset groups, do not resize group icons. [S]

### 1.4 Lines, arrows, routing
- Azure WAF [V]: always use arrows; for two-way communication draw two separate flows (preferred) or annotate; avoid double-headed arrows; arrow goes from initiator to dependency; "Avoid ambiguous lines".
- C4 [V]: every line unidirectional, labelled with intent matching direction; labels specific, avoid single generic words; label technology/protocol on container-to-container lines.
- Kozar [V]: no arrowheads on both ends; avoid store-to-store, entity-to-entity, entity-to-store flows; name every flow, never "data"; process = one verb + object, "and" in the name signals two functions.
- Line styles: Azure WAF: if solid vs dashed carries meaning (e.g. sync vs async), "include a compact legend" [V]. SSW: solid for data, dotted for auth traffic [V]. AWS conventions: solid for primary, dashed for secondary; open arrowheads; min 1 pt [V]. AWS community builder: dashed for return traffic [V, not official]. draw.io: dashed for optional/external [V]. SAP: same line styles across all diagrams [V].
- Routing: GDS: "Use straight lines and avoid many arrows" [V]. Nulab: avoid long, winding connectors [V]. Visual Paradigm: unavoidable crossing -> slight bend/offset so the path stays followable [V]. draw.io auto-routing redraws when shapes move; use snap-to-point to control attachments [S].

### 1.5 Avoiding crossings
- Duplicate external entities and data stores instead of dragging long lines across (Kozar [V]; UCT notes [S]). Mark duplicates, e.g. asterisk (Visual Paradigm [S]); I found no source for a diagonal-corner marker [X] (it is a Gane-Sarson habit from memory; unverified).
- Reposition when more than two lines cross in one area (Visual Paradigm heuristic [V]); more than four in/out flows on a process -> decompose [V, vendor heuristic].
- Split into levels / focused sub-diagrams (Azure WAF "Layer, don't overload"; draw.io; Nulab one page; GDS one question per map) [V].
- 7 +/- 2 symbols per diagram is cited by Visual Paradigm [S]; not a hard standard.

### 1.6 Colour, icons vs shapes
- Azure WAF [V]: consistent colours, icons, sizes, line weights, arrowheads, border styles; "Avoid relying solely on color... pair color with pattern"; sufficient contrast; do not use vendor logos for generic blocks ("rely on generic shapes").
- C4 [V]: colour consistent within and across diagrams; consider black-and-white printing and colour blindness.
- GDS [V]: muted palette, shades of grey or one colour is fine; colour must not be the only way to identify a group; high contrast to text.
- AWS conventions [V]: text/background contrast at least 4.5:1, double-encode colour; fonts min 12 px, regular weight, avoid thin/light; short centred labels under icons; text and lines in a neutral grey (#7E7E7E) on transparent background; added colours only from brand palette.
- Carbon: graphical elements need 3:1 contrast; categorical colours should be differentiable and not suggest false associations [S].
- Miro: use colour deliberately, e.g. one colour for related steps [V]. Nulab: minimal design, simple palette, neutral background [V].
- Azure icons: do not crop/flip/distort icons; put the product name near the icon [V]. Mixing icon versions is discouraged (community builder [V], not official).
- Our case: DFD is conceptual, so generic shapes (Azure WAF: "technology agnostic blocks", "generic shapes for external systems") fit better than product icons.

### 1.7 Legends, titles, captions, metadata
- C4 [V]: every diagram has a title stating type and scope ("System Context diagram for X"); a key/legend covering shapes, colours, border styles, line types, arrowheads; acronyms explained; each diagram understandable without a narrative.
- Azure WAF [V]: metadata on every diagram: title, description, last-updated date, author, version, external references.
- SSW [V]: naming convention for titles, fixed font/sizes, consistent arrowheads, file location bottom-left, branding/URL bottom-right.
- AWS community builder [V, unofficial]: title states the system and the diagram's purpose.
- draw.io: add a legend if complex or abbreviation-heavy [V].
- Caption content (synthesis, not a quoted rule): title (type + scope), version/date/author, legend, numbered-steps explanation next to the diagram.

### 1.8 Text, whitespace, size
- AWS conventions: labels short; explanatory text out of the image because it is neither accessible nor localisable; alt text required; readable at about 700 px wide [V].
- Miro: do not include too much; "leave plenty of empty space"; do not rely on too much text [V].
- GDS: fit the map on one screen, limit rows/swimlanes/boxes; one question per map [V].
- draw.io: consistent fonts, sizes, label positions; keep labels short; one naming pattern (verb + noun, consistent plurals, consistent numbering); even spacing; keep one level of abstraction; grid + snap + align/distribute tools [V].
- Visual Paradigm test: can a newcomer follow the data path in about 30 s? [V]

### 1.9 What good DFDs look like (and bad ones)
Good (from the sources above, not from a visual inspection of specific published figures):
- Context diagram: one central system, external entities around the edge, every flow named with a noun phrase (Lucid [S]; Kozar [V]; Azure WAF context diagram description [V]).
- Threat-model DFD: the five elements (process, data store, external entity, data flow, trust boundary) and nothing else; flows crossing the boundary annotated with protocol/encryption (MS Learn [V]; Azure WAF [V]).
- Levelled set, each page keeps the same style (C4 via SSW [V]; Kozar numbering [V]).

Bad (explicitly called out): double-headed arrows; unlabelled or "data"-named flows; lines without arrows; mixed abstraction levels; one mega-diagram; colour-only meaning; inaccurate placement just to simplify (Azure WAF "be accurate"); too much text; spaghetti lines with crossings; stores connected to stores / entities to stores (Kozar). I did not find a published "gallery of bad DFDs" worth citing [X].

NOTE on scope: Microsoft Threat Modeling Tool / OWASP Threat Dragon exact stencil shapes were not verified [X]. Classic notation (circle process, two parallel lines store, rectangle entity, dotted boundary) is [S].

## Checklist for a professional-looking DFD

Format: rule - who recommends (URL, status) - how our generator could apply it.

1. **Title with type and scope** (e.g. "Level 0 DFD - Cafeteria IS") - C4 https://c4model.com/diagrams/notation [V]; Azure WAF metadata https://learn.microsoft.com/en-us/azure/well-architected/architect-role/design-diagrams [V] - Always emit a title text cell at top-left from model name + level; fail validation if missing.
2. **Metadata strip: version, date, author** - Azure WAF [V]; SSW https://www.ssw.com.au/rules/architecture-diagram [V] - Small grey footer line at bottom-left, filled from model fields (date auto, author optional).
3. **Legend on every diagram** covering shapes, line styles, arrowheads, colours (compact, only symbols actually used) - C4 [V]; Azure WAF [V]; draw.io https://www.drawio.com/blog/consistent-diagrams [V] - Generate legend box bottom-right by scanning used styles; skip unused entries.
4. **One flow direction for the whole diagram, left-to-right (or top-to-bottom)** - SSW [V]; Nulab https://www.nulab.com/learn/design-and-ux/keep-it-simple-follow-flowchart-rules-for-better-diagrams [V]; Visual Paradigm https://skills.visual-paradigm.com/?p=647 [V] - Layered layout: sources (entities) left, processes centre, stores right; return/exception flows perpendicular or routed below.
5. **Primary actor on the left/top edge; external entities on the margins** - Kozar https://spot.colorado.edu/~kozar/DFDtechnique.html [V]; Google kit slides [S] - Pick the entity with the most outgoing flows / first in the model as column 0; others on outer edges.
6. **Stores on the opposite side from sources, grouped near the processes that use them** - Visual Paradigm [V] - Column assignment rule: entities, processes, stores; place each store in the row of its main writer process.
7. **Every flow is a labelled, single-headed arrow with a specific noun-phrase label; never "data"; no double arrows; two-way = two flows** - Azure WAF [V]; C4 [V]; Kozar [V] - Linter: reject empty/generic labels ("data", "info", "file"); split bidirectional edges; direction = initiator to dependency.
8. **Process names = verb + object, one function, no "and"; numbered 1, 2, 3 (decimals for children); stores D1, D2** - Kozar [V] - Linter warns on "and"/"process" in names; auto-numbering and prefix in labels.
9. **Numbered step callouts for the main scenario** (black circle, white bold number, one size, linear order) with the step text in a caption/side list, not in the diagram - AWS icon deck [S]; AWS community conventions https://aws.github.io/aws-networking-best-practices/community/conventions/ [V] - Optional `step` field on flows; generate small circle on edge midpoint + numbered legend list. Check source first: [S] only for the black-circle style.
10. **Minimise crossings: duplicate external entities/stores rather than long cross-diagram lines; mark duplicates** - Kozar [V]; Visual Paradigm (asterisk marker) [S] - Layout step computes crossings; if a node has far-apart consumers and crossings > 2 in a region, clone it with an asterisk/"(2)" suffix.
11. **Crossing budget: reposition when more than 2 crossings in one area; unavoidable crossings use a small offset/bend** - Visual Paradigm [V] (vendor heuristic) - After layout, count edge intersections; try node-order permutations within layers; report remaining count.
12. **Cap complexity: about 7 +/- 2 processes per level; more than 4 flows on one process -> decompose; split into levels/one page** - Visual Paradigm [S]/[V]; Azure WAF "Layer, don't overload" [V]; GDS [V]; Nulab [V] - Auto-suggest splitting into Level 1 sub-diagrams when thresholds exceeded; keep each page one screen.
13. **Orthogonal, straight-ish routing; no long winding connectors; consistent attach points** - GDS [V]; Nulab [V]; draw.io connectors [S] - Emit `edgeStyle=orthogonalEdgeStyle` with explicit exit/entry points on shape sides; add waypoints only when needed; keep labels on a straight segment.
14. **Line semantics consistent and explained: solid = primary data flow, dashed = secondary/return/async/optional; weight >= 1 pt; open arrowheads** - SSW [V]; AWS conventions [V]; Azure WAF [V] - Fixed style table in generator; dashed only for flows marked `kind: async/return`; always listed in legend.
15. **Trust boundaries as a distinct dashed container (red/dotted in MS tooling), labelled; boundary-crossing flows annotated with protocol/encryption** - MS Learn https://learn.microsoft.com/en-us/training/modules/tm-create-a-threat-model-using-foundational-data-flow-diagram-elements/1b-elements [V]; MS TMT red dotted line [S]; Azure WAF [V] - Zones/swimlanes as dashed rounded rectangles with caption on top; add optional `protocol` field appended to label of crossing flows.
16. **Small, restrained palette; one meaning per colour; never colour-only** (pair with shape/pattern/border) - Azure WAF [V]; C4 [V]; GDS https://services.blog.gov.uk/2023/02/22/why-you-need-to-make-your-maps-accessible [V]; Carbon [S] - 3 to 4 colours max: neutral fill for processes/stores, one accent for the focus/primary flow, one for boundaries; entity vs store vs process also differ by SHAPE; verify grayscale legibility.
17. **Contrast: text 4.5:1, graphic elements 3:1** - AWS conventions [V]; Carbon [S] - Generator computes contrast of fontColor vs fillColor and bumps to white/dark text automatically.
18. **Generic standard DFD shapes, not vendor logos, for a conceptual DFD** - Azure WAF [V] - Use circle/rounded rect for process, rectangle for entity, open-ended rectangle (two parallel lines) for store; no icons unless the user asks for a technical/cloud variant.
19. **Consistent sizes, fonts, spacing; grid-snapped; evenly distributed; fonts >= 12 px, regular weight** - draw.io [V]; AWS conventions [V]; SSW [V] - Fixed grid (e.g. 10 px), same width/height per element type, same font family and size per role, even gaps between columns/rows; generous whitespace.
20. **Short labels; detail goes to a side caption/notes, not into shapes** - AWS conventions [V]; Miro [V]; GDS [V] - Truncate/warn above ~3-4 words per label; move extra text to a legend/notes block.
21. **One abstraction level and one question per diagram** - draw.io [V]; GDS [V]; Azure WAF [V] - Validate that all nodes in a diagram belong to the same level; refuse to mix context-level entities with store-level detail.
22. **Structural DFD rules as a linter** (no entity-to-entity, entity-to-store, store-to-store flows; every process has input and output; every store has at least one in and one out) - Kozar [V]; Lucid [S] - Pre-render validation pass in the generator; fail with readable messages.
23. **Accessibility extras: alt text / description, one-screen fit** - AWS conventions (alt text required) [V]; GDS (one screen) [V] - Write diagram description into draw.io file/document properties; set page size to fit.
24. **Readability test before delivery: can a newcomer trace the main path in about 30 s?** - Visual Paradigm [V] - Final QA step for the dfd-critic agent (render to PNG, review).
25. **Accuracy over prettiness; review with peers; keep source file** - Azure WAF "be accurate", version control [V]; community builder peer review [V, unofficial] - Keep the JSON model next to .drawio; critic agent checks diagram against the brief.

## Open items / not verified
- No official AWS or Google page with drawing rules was fetchable; AWS callout style rests on search summaries of the icon deck [S].
- NN/g and Atlassian: nothing relevant found [X]. NHS service design: nothing found [X]. GOV.UK material covers service maps, used here only for accessibility.
- Carbon palette specifics [S].
- Gane-Sarson diagonal duplicate marker: not sourced [X]; use asterisk (sourced [S]) or a text suffix.
