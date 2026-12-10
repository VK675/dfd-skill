# Making a DFD easy to read

Evidence-ranked rules for layout and style. Raw research: `research/05-perception.md` (graph-reading studies, Moody), `research/06-industry-visual.md` (Azure, C4, AWS, GOV.UK, Kozar, Visual Paradigm), `research/07-layout-algorithms.md` (Graphviz/ELK/yEd, draw.io internals). Tags: [V] the source was read, [S] only a summary was seen, [SYN] our own synthesis.

## Ranking: what slows readers most

1. **Edge crossings**: the top factor in every controlled study (Purchase 1997, Purchase et al. 2002 [V], Ware et al. 2002 [S], Huang 2008 [V]). Crossings on the path the reader is following hurt more than the total count.
2. **Path length and continuity**: long flows, detours and bends (Ware 2002 [S]). Place partners close together.
3. **Orthogonality / alignment**: second place in UML preference tests (Purchase et al. 2002 [V]). Rows and columns on a grid; straight lines beat curves (Xu 2012 [S]).
4. **Consistent flow direction**: left→right / top→bottom (Purchase 2002 [V]; SSW, Nulab, Kozar [V]). This is a soft rule; alignment beats it when they conflict.
5. **Crossing angle**: if a crossing cannot be avoided, it should be near 90°. Shallow crossings make the eye go back and forth (Huang 2008 [V]).
6. **Labels**: horizontal, readable, on or right beside their own flow, never on a shape, another label or another line (Purchase 2002 [V] for horizontal text; the rest [SYN]).
7. **Element size**: about 3–9 processes per diagram (this skill's working range; Visual Paradigm gives 7±2 [S]), and split into a lower level beyond that (Moody complexity management [V]; Azure "layer, don't overload" [V]).

## How the skill applies them

| Rule | Done by | Check |
|---|---|---|
| 0 crossings; if any, near 90° | `dfd.py arrange` (simulated annealing on a grid; acute crossings cost more) | `metrics` → `crossings`, `min_crossing_angle` |
| No flow passes through a shape | arrange penalty | `lines_through_shapes` = 0 |
| Short flows, few very long ones | arrange: length + extra cost past 2.2 grid cells | `longest_flow`, `length_cv` |
| Rows and columns | grid placement (320×210 px cells; a page with label stacks also gets a 520×360 grid, a candidate the search ranks against the others) | positions on the grid |
| Reading direction | `orient` picks the mirror image where 1.0 starts top-left and process→process flows go right/down | look at the PNG |
| Trust zones | arrange penalises any element inside a zone it does not belong to | `zone_intruders` = 0 |
| Copies instead of long lines | `layout` tries them automatically (`arrange --copies CLI=2,D2=2` by hand): each flow uses the nearest copy; copies marked `*`; at most 2–3 per element (evidence mixed: Henry 2008 [S]) | compare `metrics` with and without copies |
| Context page (one system, entities around it) | `layout` lays it out itself (no saved positions): entities on the left and right (horizontal arrows) or on top and bottom (vertical arrows), one lane per flow, spaced by `ctx_pitch` (26 px, or the tallest label of the entity + 8 px); the system a circle just big enough | `labels_detached` 0, `crossings` 0; slanted arrows: none |
| Parallel flows | straight lanes, up to 32 px apart, with exact border points (`exitPerimeter=0`); no kinks | zoom the PNG |
| Labels | **on their own arrow** (the white label background cuts the line): the only placement that a reader can attach to one flow on a diagonal. Beside an arrow only when no clear spot on the arrow exists (a diagonal is penalised for it); beside a vertical arrow the box touches it along one side. The gap from the label **box** to its own arrow is at most 6 px, and no other arrow is as close (`labels_detached`). The engine searches t along the arrow (grid of 0.1), keeps 3 px clear of other arrows and avoids the dashed outline of a trust zone (`labels_on_zone_lines`); a saved `label_at` is a preference, not an order | `labels_detached` = 0, `label_gap_max` ≤ 6, `labels_on_other_lines` = 0, `labels_on_zone_lines` (as low as the zones allow), `label_overlaps` = 0, `labels_on_shapes` = 0 |
| Same type = same shape, size, fill | fixed style table | — |
| Survives B/W print | shape carries the type (circle / box / open box); fills are pale, outlines dark | grayscale render |
| Legend, title, footer | every page: title top-left, key (only the symbols used, plus `*` if copies), system · page · version line (C4, Azure [V]) | — |
| Fonts ≥ 12 px | flow labels 12, shapes 13 (AWS conventions [V]) | — |

## Workflow for a dense page (≈8 processes, 40+ flows)

1. `python3 scripts/dfd.py layout model.json --write` does the search for you: for each decomposition page it runs `arrange` with 4 seeds × copy options (none, each entity/store with 4+ flows, the busiest two and three together) in parallel, scores every result with the **real** page metrics and keeps the best (zone intruders, crossings, lines through shapes, labels on shapes, label overlaps, copies, then labels on other lines, labels on zone outlines, detached labels and length). Time-boxed (`--budget`, default 150 s per page, best so far kept; on a 36-flow page with 12 cores: 1 crossing in 150 s, 0 with a longer budget). Entities get a small penalty off the outer ring. Tested on three domains: library (pt, 7 processes), web shop (en, trust zones), clinic (ru, 8 processes / 36 flows: 16 crossings → 0, 3 copies). Manual `arrange --copies ... --seed` stays for experiments.
2. `python3 scripts/dfd.py metrics model.json` → crossings 0, lines through shapes 0, labels on shapes 0.
3. Render (`preview.py --scale 2`), look at it, then give the PNG to a **fresh reader** (`agents/dfd-viewer.md`): first glance, three path-tracing tasks, unattachable labels. A fix is only kept if the metrics stay the same and the reader's problems go away.
4. Last touch: `"label_at"` on one flow, or swap two cells by hand in `"positions"` and re-run `metrics`.
5. Polish a page that is nearly right: `layout model.json --diagram N --refine --write`. It moves one element at a time by 16 px (eight directions), judges every move on the real page ranking in parallel, and keeps a move only when the ranking strictly improves, so the page never gets worse. One evaluation of a dense page takes about a second, so a round of moves takes tens of seconds and the search stops after `--budget` seconds. It only makes small moves: a page that needs a different arrangement is better redone with step 1 (`--diagram N --write`).

## Do not

- Do not draw decisions, double-headed arrows or unlabeled flows (structural lint: `check`).
- Do not use colour as the only cue. Use 3–4 hues at most, one meaning per colour (Azure, GOV.UK [V]).
- Do not let a page mix abstraction levels.
- Do not keep a duplicate that removes no crossing and shortens no flow.
- Do not rotate text. Do not use fonts under 12 px.

## Open questions to test with real readers

(research/05) Do copies help classmates trace a flow faster? Is grayscale enough, or do pale fills help? Is mid-flow or near-source the best label position?

## Why labels looked detached (2026-12-10, the Gerente bundle on the context page)

Two causes, both on the context page:

1. **Lanes too narrow for two-line labels.** A flow label has two lines when the flow carries tags (`name` and `[protocol · auth]`), so it is 36 px high. At 26 px lanes the next arrow runs through the box: "on the arrow" was impossible, so the label went beside it, its centre 21 px from its own arrow. `ctx_pitch` now spaces the lanes by the tallest label + 8 px.
2. **The metric measured the centre.** A wide label beside a diagonal arrow touches it at one corner, so its centre is `w/2 · sin(angle)` away (about 35 px for 150 px at 45°). A wide label beside a vertical arrow touches it along one side, yet its centre is 78 px away. The metric now measures the gap from the label box and asks whether another arrow is as close (`ATTACH_GAP` = 6 px; `label_gap_max` and `labels_detached`). Tests: `tests/test_dfd.py` (`ContextLabels`, `LabelDistance`).

Still open (measured 2026-12-10 on pages with saved positions, which the engine does not re-place):

- **Diagonal bundles.** A label is an axis-aligned box, so on a diagonal the neighbouring parallel arrow crosses one corner of it. Every detached label measured so far is of this kind (a neighbouring arrow inside the box), not a wrong side. Counts: `examples/biblioteca.json` page 1 has 2, `examples/webshop.json` page 1 has 2, the school file's Nível 1 page has 4. Wider lanes do not fix it: lanes of each pair set to the tallest label + 8 px changed no page. Re-running `layout` on the school file's Nível 1 page (120 s budget) gave 9 crossings where the saved page has 0, so do not re-run the search on a page that is already clean; move one element by hand (`positions`), or give the search more time. A straight-preference term in `arrange` is the next real step.
- **Trust-zone outlines.** `labels_on_zone_lines` counts labels that touch a dashed zone outline. The penalty is in place and works partly: `examples/support_agent.json` page 0 has 4 (was 5), `examples/webshop.json` page 1 has 5 (was 8). These are arrows that run through a gap between two zones narrower than the label; a wider gap between the zones is the fix.
