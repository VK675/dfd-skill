# Perception and cognition of node-link diagrams: evidence for DFD layout and styling

Date: 2026-12-09. Method: WebSearch + WebFetch/pdftotext on primary PDFs where reachable.

Evidence labels used throughout:
- **[V]** verified: I read it in the source text/abstract during this session (URL given).
- **[S-V]** secondary-verified: stated in a paper that cites the primary work (I did not read the primary).
- **[M]** from my background knowledge, NOT verified this session. Treat as lower confidence; check before quoting.
- **[SYN]** my synthesis / inference for DFDs. Not a research finding.

Honest gaps: the full text of Ware et al. 2002 and Moody 2009 was not reachable (publisher 403 / only slides). Exact effect sizes for Ware 2002, Holten & van Wijk 2009 and Xu et al. 2012 were not obtained. No study I found directly tests DFDs; everything is transferred from abstract graphs, UML, or general vision science.

---

## 1. Graph-drawing aesthetics: what has measured effect

### 1.1 Studies and what they found

| Study | Task / method | Finding | Label |
|---|---|---|---|
| Purchase 1997, "Which aesthetic has the greatest effect on human understanding?" (GD 1997, LNCS 1353) https://link.springer.com/doi/10.1007/3-540-63938-1_67 | Performance experiments (abstract graphs), 5 aesthetics | Edge crossings "by far the most important"; bends and symmetry lesser effect; maximising minimum angle and orthogonality no significant effect | [S-V] (quoted in Huang 2008 https://arxiv.org/pdf/0810.4431 and in the JGAA 2002 abstract/intro) |
| Purchase, Allder, Carrington 2002, "Layout Aesthetics in UML", JGAA 6(3) https://jgaa.info/index.php/jgaa/article/download/paper54/2911 | Preference experiments, 70 + 90 students, UML class/collaboration diagrams, plus 6 interview experiments | Priority list common to both diagram types: **arc crossings, orthogonality, information flow, arc bends, text direction (horizontal labels), width of layout, font type**. Orthogonality rose from "no effect" (abstract graphs) to 2nd place in UML. 61-63% preferred the more orthogonal drawing. 54% preferred horizontal labels only. Authors conclude layout algorithms designed for abstract graphs do not necessarily suit semantic diagrams. Caveat: this is PREFERENCE, not task performance. | [V] (read full text) |
| Purchase 2002, "Metrics for graph drawing aesthetics" (J. Visual Languages & Computing) | Formal metrics for 7 aesthetics (crossings, bends, symmetry, minimum angle, orthogonality, ...) | Defines computable metrics usable as cost functions. Useful for automatic checks. | [V] only that the metrics exist (search snippet); details not read |
| Ware, Purchase, Colpoys, McGill 2002, "Cognitive measurements of graph aesthetics", Information Visualization 1(2):103-110 https://research.monash.edu/en/publications/cognitive-measurements-of-graph-aesthetics/ | Shortest-path finding in spring layouts, cognitive-cost estimates | Path length matters most, then path continuity, then edge crossings. Huang 2008 adds: "it is the number of edges that cross the shortest path itself that is important, rather than the total number of edge crossings." Also flagged: number of branches leaving nodes on the path. | [S-V] (abstract via search + Huang quote); millisecond costs NOT obtained |
| Körner et al. (cited in Huang 2008) | Hierarchical graphs, response latency | Planarity (crossings) the most influential variable; slowdown from "general disarrangement" even for elements not involved in crossings | [S-V] |
| Huang 2008, "An Eye Tracking Study into the Effects of Graph Layout" https://arxiv.org/pdf/0810.4431 (journal version Huang, Eades, Hong 2009/2013) | Eye tracking, 16 subjects, path search vs node locating | Small crossing angles slow reading and cause extra back-and-forth eye movements at crossings; near-90-degree crossings only slightly slow but stay smooth. Crossings hurt path-search tasks, little impact on node-locating tasks. Effect of crossings grows with graph size and path length (conjectured, "needs confirmation"). Implication stated: "when crossings are present in the final drawing, crossing angles should be increased to nearly 90 degrees". **Geometric (geodesic)-path tendency:** a path between two nodes is harder to follow when many branches go toward the target; people tend to follow the branch closest to the straight line to the target. | [V] (read text). Note: this preprint is Huang alone; Eades/Hong are co-authors of the later journal version [S-V]. Preliminary study, small N. |
| Dwyer et al. (task-based layout comparisons) | not searched | not verified | [M] not used |

### 1.2 Ranking by measured effect (my synthesis of the above)

1. **Edge crossings** (specifically crossings on the paths being read) - top in every study: Purchase 1997, Purchase 2002 (UML), Ware 2002, Körner, Huang. [V/S-V]
2. **Path length / edge length** - Ware 2002 ranks it first for shortest-path tasks, i.e. nodes that are connected should be close. [S-V]
3. **Path continuity (few bends, straight-through paths)** - Ware 2002; bends rank above orthogonality in abstract-graph studies but below it in UML. [S-V, V]
4. **Orthogonality / grid structure** - no effect in abstract performance tests, 2nd in UML preference. Relevant to us because DFDs are semantic diagrams. [V]
5. **Consistent flow direction (top-to-bottom, left-to-right)** - 3rd in UML preference ("information flow"); subjects preferred orthogonality over consistent flow when they conflicted. [V]
6. **Crossing angle** (when crossings are unavoidable) - near 90 degrees better. [V, preliminary]
7. **Symmetry** - weak/inconclusive effect in 1997; not in UML list. [S-V]
8. **Horizontal text, narrower layout, font** - lowest of the UML list. [V]
9. **Minimum angle between edges at a node (angular resolution)** - no significant effect in Purchase 1997. [S-V]

[SYN] Caveat: Huang's own conjecture and the JGAA authors both say the evidence base is thin and task-dependent. Crossings matter most for path-following tasks (the main DFD task: "where does this data go?").

### 1.3 Other edge/label topics

- **Arrowheads.** Holten & van Wijk, CHI 2009 "A user study on visualizing directed edges in graphs" https://bibtex.github.io/CHI-2009-HoltenW.html: standard arrowheads were less effective at conveying direction than alternatives, and tapered edges performed best; follow-ups (Holten, Isenberg, Fekete, van Wijk 2010; extended 2011) re-tested tapering. [S-V]; I did not obtain numbers. [SYN] Tapering is not available in a DFD notation, so the practical takeaway is: make arrowheads large and clear, and do not rely on very short edges where the head is hidden. (Purchase 2002 UML also found directional labels on arcs helped readers: 88% of those who liked them cited readability. [V])
- **Curved vs straight.** Xu, Rooney, Passmore, Ham, Nguyen, IEEE TVCG 2012 "A user study on curved edges in graph visualization" https://ieeevis.org/year/2012/paper/infovis/user-study-curved-edges-graph-visualization: significant performance differences; a later citing paper reports straight edges gave shorter times and fewer errors than curved ones. [S-V, weak: I only saw a truncated sentence]. [SYN] Combined with Ware's continuity finding: prefer straight segments; if a curve is needed, use gentle ones. DFD tradition also uses straight lines for flows.
- **Label placement.** I did NOT find a controlled study of edge-label placement. What is verified: Purchase 2002 found horizontal-only text preferred by 54% [V]. [SYN] Placement rules below are synthesis (labels adjacent to their own edge, not touching other edges/nodes).

---

## 2. Moody, "The Physics of Notations" (IEEE TSE 35(6), 2009, pp. 756-779) https://ieeexplore.ieee.org/document/5353439

Source status: I could read only a lecture-slide summary (https://cs.uwaterloo.ca/~jmatlee/Teaching/CS846/Schedule/Jan30/Kevin.pdf) and a slide/outline listing (https://fr.slideshare.net/slideshow/visual-notation/72150732), not the paper. Principle names and one-line definitions are [V] via those; numeric thresholds are [M].

Moody's frame [V]: cognitive effectiveness = speed, ease, accuracy of processing by the human mind. Perceptual processing (automatic, fast, parallel) vs cognitive processing (slow, effortful, sequential); good notations offload work from cognition to perception ("computational offloading"). Eight visual variables (shape, size, colour, brightness, orientation, texture, horizontal and vertical position) [M for the exact list; slide says "eight visual variables"].

| # | Principle | Meaning [V] | What it means concretely for a DFD [SYN] |
|---|---|---|---|
| 1 | Semiotic clarity | 1:1 mapping symbol-construct. Anomalies: redundancy, overload, excess, deficit | One symbol per concept. Process = circle only; entity = rectangle only; store = two parallel lines only. Do not reuse circles for other things (e.g. "start" nodes); do not use decorations with no meaning; every concept the case needs must have a symbol (e.g. a legend entry for any non-standard element). |
| 2 | Perceptual discriminability | Symbols easily told apart; driven by visual distance = number of visual variables that differ and size of difference; shape is the primary variable; redundant coding, perceptual popout, textual differentiation | The three node types already differ in shape (circle / rectangle / two lines). Add a second cue (e.g. fill: white process, light grey entity, none for store) so they remain distinct in B/W and for colour-blind readers. Avoid near-identical shapes (rounded rectangle vs rectangle). |
| 3 | Semantic transparency | Form suggests meaning (icons, transparent relationships) | Arrows with direction already transparent. Don't invent abstract encodings. Prefer words over cryptic codes in labels ("Order" not "D3") where space allows; IDs only as supplement. |
| 4 | Complexity management | Explicit mechanisms: modularisation and hierarchy/levels | Levelled DFD: context diagram, then level 0, then level 1 per process. Split when a diagram grows past the size limits in section 4. |
| 5 | Cognitive integration | Support integrating information across diagrams (conceptual and perceptual integration) | Numbering that links parent process to child diagram (process 3 -> 3.1, 3.2); repeat the parent's boundary flows on the child; same name = same thing across levels; keep stores/entities in the same relative position where possible. |
| 6 | Visual expressiveness | Use the full range of visual variables; use colour deliberately | Use only the few variables that carry meaning (shape + one of fill/line weight). Moody's point is to use more variables, but [SYN] for a B/W-printed school report "full range" must stay redundant, not colour-dependent. |
| 7 | Dual coding | Complement graphics with text (annotations, hybrid symbol+text) | Every node and every flow carries a text label; processes numbered AND named. Short notes only where needed. |
| 8 | Graphic economy | Keep the number of distinct symbols cognitively manageable | Our core set is 3 node types + 1 flow type; keep it so. Do not add extra symbol types (e.g. different arrows for different data kinds) unless essential. Moody's numeric guideline (about 6 +/- 2 distinct symbols) [M]. |
| 9 | Cognitive fit | Different visual dialects for different tasks, audiences (expert vs novice), media | Offer a "print/B&W school-report" style and a "screen" style; novice audience (teacher, classmates) favours labels in plain language, a legend, and fewer elements. |

[M] Moody also gives the "magical number" argument (7 +/- 2) as the basis for graphic economy and for diagram-size limits, and he recommends redundant coding (shape plus colour) so notations survive monochrome and colour-blindness. I did not verify the page-level wording; consistent with the slide statement "visual distance can be increased using redundant coding" [V].

---

## 3. Visual attention, reading order, Gestalt

### 3.1 Pre-attentive features and visual hierarchy
- Treisman & Gelade 1980 (feature integration theory) https://www.cs.princeton.edu/courses/archive/spring08/cos598B/Readings/TreismanGelade1980.pdf: single features (colour, orientation, size, luminance, motion) are processed in parallel and "pop out"; conjunctions need serial attention. [S-V via Wolfe & Utochkin summary https://search.bwh.harvard.edu/new/pubs/WolfeHorowitzNRN04.pdf; I read search summaries, not the papers]
- [SYN] DFD use: whatever should be seen first (the central system / the entities / the main flow) should differ from the rest in exactly one pre-attentive feature (size, or a heavier outline, or a fill). If many things "pop", nothing does.
- Reading order and position: top-left start, centre fixation bias, "Z-pattern". I did not verify these this session. Background [M]: left-to-right readers start top-left; scene viewing shows a tendency to fixate near the centre (Tatler 2007); the Z/F-pattern claims come largely from web-usability work (Nielsen) and are weakly supported for diagrams. Verified instead: Purchase et al. 2002 found readers prefer information flow top-to-bottom and left-to-right (definition adopted from Eades & Sugiyama 1990) and ranked "information flow" 3rd [V]. So the safe rule is to lay out in the direction people already expect, rather than to rely on a Z-pattern model.

### 3.2 Gestalt
Sources: Palmer & Rock 1994 (uniform/element connectedness, Psychon. Bull. Rev., https://link.springer.com/content/pdf/10.3758/BF03200760.pdf), Palmer lab on common region https://palmerlab.berkeley.edu/pdf/Palmer.pdf, review Wagemans et al. 2012 https://ruccs.sas.rutgers.edu/images/archive/personal-manish-singh/papers/Wagemans_etal_2012_I.pdf. Verified this session [V via search summaries]: common region (elements inside the same bounded area group together), uniform/element connectedness (elements linked by lines/shared border group together), classic Wertheimer set (proximity, similarity, common fate, good continuation, closure). Palmer and Rock argue connectedness is a strong grouping cue.

[SYN] DFD translation:
- Connectedness: arrows already link; this is the dominant cue, so spurious lines (long boundary lines, decorative frames) create false groupings.
- Proximity: nodes linked by heavy traffic should sit close (matches Ware's path-length effect [S-V]). Keep spacing between unrelated clusters larger than within clusters.
- Common region: a system boundary box or a subsystem box groups its processes; use light enclosure, and only for real groupings.
- Similarity: same node type = same shape/size/fill/font. Different sizes for the same type signal false importance.
- Good continuation: flows that pass straight through (Ware's continuity [S-V]) read as one path; avoid zigzags.
- Alignment to a grid: [M] general design advice; supported indirectly by the orthogonality preference [V] (Purchase 2002: 35% of orthogonal-preferrers cited the grid structure, 51% "more structured" look). Whitespace: [SYN].

---

## 4. Cognitive load

- **Chunking / capacity.** Cowan 2001 (Behav. Brain Sci.) https://memory.psych.missouri.edu/assets/doc/articles/2001/cowan-bbs-2001.pdf: capacity is about 4 chunks on average (3-5), and Miller's 7 +/- 2 was more a rough estimate [S-V via search summary]. [SYN] Practical reading: a reader holds about 4 items while following a path; so limit the number of distinct items competing at any point (e.g. flows leaving one node).
- **Diagram size limits.** I found no empirical node-count threshold for DFD/ER diagrams (search returned none). Huang's conjecture (crossings matter more as graph size and path length grow) [V, unconfirmed] and Huang, Hong, Eades 2006/2009 (cognitive-load/mental-effort measure; complexity of representation, data and task all affect load) [S-V] are the closest. The classic DFD rule of "about 7 +/- 2 processes per diagram" is textbook convention [M] (not verified here); Moody ties diagram limits to 7 +/- 2 [M]. Treat as a heuristic, not a measured threshold.
- **Legend.** No controlled study found. [SYN] Moody's dual coding / cognitive fit support text support for novices [V principle names]. Cheap to include when any non-obvious symbol or style is used.
- **Numbering and naming.** [SYN] from Moody's cognitive integration and semiotic clarity [V names]: unique numbers per process, one name per thing, same wording for a flow across levels. Not tested empirically in what I found.
- **Duplicated nodes.** Evidence is mixed and indirect. Henry, Bezerianos, Fekete, InfoVis 2008 https://www.lri.fr/~anab/publications/Henry-InfoVis2008.pdf compared readability with/without node duplication (NodeTrix) and gave guidelines on when to duplicate [S-V; findings not read]. A later hybrid-visualisation study https://arxiv.org/pdf/2108.10270 reports participants said duplication made drawings harder to read and cluster density harder to judge [S-V]. A TU Wien vertex-splitting study (Ehlers 2023, 52 participants, ~12-node graphs) exists but results not read. Standard DFD practice (a second marker, often a slash or double line, for a duplicated entity/store) is convention [M]. [SYN] Duplicates trade a crossing/long edge for a "where is the other copy?" search. Given crossings dominate [V], duplicating a heavily connected entity or store to avoid long crossing edges is defensible, but only with an explicit marker, identical label, and at most 2 to 3 copies. Flag as a judgement call.
- **Line weight.** No study found. [SYN]/[M]: weight is an ordered visual variable good for ranking, not for categories.
- **Label placement relative to edges.** No controlled study found (see 1.3). [SYN]

---

## 5. Colour

Verified this session: Okabe-Ito 8-colour palette (Okabe and Ito, "Color Universal Design", https://jfly.uni-koeln.de/color/ ) is widely cited as unambiguous to colour-blind and non-colour-blind viewers [S-V, via https://cmap-docs.readthedocs.io/en/latest/catalog/qualitative/okabeito:okabeito/ and https://www.datawrapper.de/blog/colorblindness-part2 in search results]. Also: ColorBrewer's colour-blind-safe qualitative sets are small (max about 4 in the filtered option) [S-V from a search result, weakly]. Ware's "about 6 to 10 distinguishable colours for labelling" figure from "Information Visualization: Perception for Design" is [M], not verified.

[SYN] rules:
- Colour is a redundant second channel, never the only one (Moody: redundant coding [V principle]). The diagram must be fully readable in grayscale because school reports are printed B/W.
- Use at most 3 to 4 hues for categories (our categories: process, entity, store, perhaps boundary), pale fills with dark outline and dark text. Fill luminance differences (e.g. 95% / 85% / white) must survive grayscale.
- Use Okabe-Ito hues if saturation is needed; do not use red/green as the sole distinction.
- Reserve a saturated colour for emphasis of one thing (pre-attentive pop-out [S-V]); do not use saturation for all types.
- Text/background contrast: WCAG 2.x requires 4.5:1 for body text (https://www.w3.org/TR/WCAG21/#contrast-minimum) [M from memory of the standard, not fetched]. Black or very dark text on light fills gives this easily.

---

## Rules for our DFD generator (prioritised)

Priority = strength of evidence times impact on readability. "Check" = how we can verify automatically on the generated draw.io/JSON model.

**P1. Minimise edge crossings, especially on flows between the same two nodes' neighbourhoods; target 0 for small diagrams.**
Why: crossings are the top factor in Purchase 1997, Purchase et al. 2002, Ware 2002, Körner, Huang 2008 [V/S-V]. Ware: crossings on the path matter more than total [S-V].
Check: compute segment-intersection count over all routed edges (excluding shared endpoints); fail above 0 for diagrams with up to about 8 nodes, report count otherwise. Also report crossings per edge.

**P2. Keep crossings (if unavoidable) near 90 degrees and never at shallow angles; never let a flow pass through a node box or run along another flow.**
Why: Huang 2008: small angles cause slow, back-and-forth eye movement [V, preliminary].
Check: for each crossing, compute the angle; flag < 60 degrees. Check no edge segment intersects any node bounding box other than its endpoints; flag collinear overlaps.

**P3. Place connected nodes close together; short, direct flows; heavy-traffic neighbours adjacent.**
Why: path length is the strongest factor in Ware 2002 [S-V]; proximity Gestalt [S-V].
Check: total and maximum edge length; flag edges longer than about 2 times the median.

**P4. Orthogonal routing on a grid, with the fewest bends; straight lines preferred where a straight line is possible without crossing.**
Why: orthogonality ranked 2nd in UML preferences [V]; bends and continuity cost in Ware 2002 [S-V]; straight edges outperformed curved in Xu et al. 2012 [S-V, weak]. Circles make pure orthogonal routing awkward, so connect at the 4 compass points (top/bottom/left/right) of every node.
Check: all segments axis-aligned; bends per edge (flag > 2); nodes' centres on a common grid (snap to e.g. 10 px); connection points at compass positions.

**P5. Consistent flow direction: inputs/entities on the left, outputs on the right or a single dominant direction (left-to-right or top-to-bottom); data stores toward the bottom or middle.**
Why: "information flow" 3rd in UML priority list, definition top-to-bottom and left-to-right [V]. Where flow conflicts with orthogonality, the study found orthogonality won [V], so flow is a soft rule.
Check: fraction of edges whose direction agrees with the main axis (aim >= 80%); count of back-edges.

**P6. Same node type = same size, shape, fill, font; sizes grow only with label length, within narrow limits.**
Why: Gestalt similarity [S-V]; Moody semiotic clarity and perceptual discriminability [V].
Check: variance of width/height per type; one shape/fill per type; no two types share a shape.

**P7. Make the three node types differ by shape AND a second cue (fill/line) so they survive grayscale and colour-blindness.**
Why: Moody discriminability and redundant coding [V principle; thresholds M]; school reports printed B/W [user's context].
Check: render to grayscale; verify pairwise luminance difference between type fills (e.g. at least 10% L) and that shape differs; run a CVD simulation (deuteranopia/protanopia) and check fills remain distinct.

**P8. Colours: at most 3 to 4 hues, pale fills, dark outlines/text, Okabe-Ito hues if saturated; colour never carries meaning alone; one accent colour reserved for emphasis.**
Why: pre-attentive pop-out dilutes when many things pop [S-V/SYN]; Okabe-Ito [S-V]; redundant coding [V].
Check: count distinct fill/stroke hues in the file (cap 4); contrast ratio text vs fill >= 4.5:1 [M standard]; grayscale distinctness (see P7).

**P9. Horizontal, unrotated text everywhere; each flow label sits on or beside its own edge, centred on the longest segment, not touching other lines or nodes; labels use consistent font and size (node text larger than flow text).**
Why: horizontal text preferred by 54% (UML, 7th priority) [V]; label placement guidance itself is synthesis [SYN]. Directional/clear labelling on arcs was valued [V].
Check: no rotated text; label bounding boxes do not overlap any other label, node or edge segment; distance from label to its own edge < small threshold and greater to any other edge; label contained within slack of the edge.

**P10. Clear arrowheads on every flow, large enough to see in print, placed on a segment long enough to show them; no bidirectional single lines when two separate labelled flows are meant.**
Why: Holten & van Wijk: arrowhead-only encoding is weaker than other cues, so do not weaken it further with tiny heads or hidden ends [S-V]; direction clarity matters to the task [SYN].
Check: final segment length >= about 2 times arrowhead length; arrowhead not under a node border/label; each flow edge has a defined direction.

**P11. Limit size per diagram: aim for about 7 +/- 2 processes (hard cap about 9 to 10) and keep any node's degree low (aim <= 5); split into levels with parent-child numbering otherwise.**
Why: working memory about 4 chunks (Cowan 2001 [S-V]); Moody complexity management and cognitive integration [V]; Huang: crossings' cost grows with size [V, conjecture]. Exact thresholds are heuristics [M]/[SYN].
Check: count processes, nodes, edges per diagram; node degree; trigger "split" warning. Verify child numbering matches parent (3 -> 3.1...).

**P12. Group with whitespace and, where meaningful, a light common-region box (system boundary); gaps between unrelated groups larger than within; uniform minimum spacing; align nodes in rows/columns.**
Why: Gestalt proximity/common region/connectedness [S-V]; grid structure cited by participants preferring orthogonal layout [V].
Check: minimum node-to-node gap; row/column alignment (count of distinct x/y centres vs nodes); boundary box contains only the nodes of its group.

**P13. Consistent naming and numbering: unique process numbers, verb-phrase process names, noun-phrase entities/stores/flows, the same data flow keeps the same name at every level and place.**
Why: Moody semiotic clarity, cognitive integration, dual coding [V names]; effect sizes untested [SYN].
Check: uniqueness of IDs and names; same-name flows have matching endpoints across levels; no unlabeled flows or nodes.

**P14. Legend only when something non-obvious is used (duplicate marker, colour accent, boundary box, numbering scheme); small, in a corner, not inside the flow area.**
Why: dual coding and cognitive fit for novices [V names]; no direct empirical test [SYN].
Check: presence of legend iff the model uses a non-standard symbol; legend bounding box does not overlap the diagram.

**P15. Duplicates of a node (entity/store) only to avoid a long or crossing flow; mark every copy identically and visibly (e.g. a slash corner or "(2)"), keep at most 2 to 3 copies, and keep the label identical.**
Why: duplication results are mixed/indirect (Henry et al. 2008; hybrid-viz study; vertex-splitting study) [S-V]; crossings dominate readability [V]; marker follows semiotic clarity [V]. Judgement call [SYN].
Check: count copies per name (<= 3); all copies carry the marker; a duplicate is created only if it removes at least one crossing or shortens an edge by a threshold (the generator can test both layouts and compare scores).

**P16. Line weight: one weight for flows (about 1.5 to 2 pt, readable when printed), a slightly heavier outline for external entities or the boundary only if hierarchy is intended; no dashed/dotted styles for decoration.**
Why: no direct evidence; line weight as an ordered variable [M]; semiotic clarity (no symbol without meaning) [V].
Check: stroke-width set has at most 2 distinct values; minimum stroke >= 1 pt for print.

### Suggested composite score (for the generator's layout search) [SYN]
cost = 100 x crossings + 20 x shallow-angle crossings + 10 x edges through nodes + 3 x bends + 1 x total edge length (normalised) + 5 x back-edges + 5 x label overlaps. The weights only encode the evidence ordering (crossings >> path length/continuity > orthogonality/flow > labels); they are NOT empirically derived and should be tuned on real test diagrams (e.g. with the dfd-critic agent and a human reader).

### Open questions that could be tested cheaply with our own readers
1. Does a 2-to-3 copy duplicated entity help or confuse a classmate tracing a flow?
2. Does grayscale-only versus light colour fills change comprehension speed of the same diagram?
3. Where should flow labels go (mid-edge vs near source) for fastest tracing?
