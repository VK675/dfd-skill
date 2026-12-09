# Making a DFD easy to read

Evidence-ranked rules for layout and style. Raw research: `research/05-perception.md` (graph-reading studies, Moody), `research/06-industry-visual.md` (Azure, C4, AWS, GOV.UK, Kozar, Visual Paradigm), `research/07-layout-algorithms.md` (Graphviz/ELK/yEd, draw.io internals). Tags: [V] the source was read, [S] only a summary was seen, [SYN] our own synthesis.

## Ranking: what slows readers most

1. **Edge crossings**: the top factor in every controlled study (Purchase 1997, Purchase et al. 2002 [V], Ware et al. 2002 [S], Huang 2008 [V]). Crossings on the path the reader is following hurt more than the total count.
2. **Path length and continuity**: long flows, detours and bends (Ware 2002 [S]). Place partners close together.
3. **Orthogonality / alignment**: second place in UML preference tests (Purchase et al. 2002 [V]). Rows and columns on a grid; straight lines beat curves (Xu 2012 [S]).
4. **Consistent flow direction**: left→right / top→bottom (Purchase 2002 [V]; SSW, Nulab, Kozar [V]). This is a soft rule; alignment beats it when they conflict.
5. **Crossing angle**: if a crossing cannot be avoided, it should be near 90°. Shallow crossings make the eye go back and forth (Huang 2008 [V]).
6. **Labels**: horizontal, readable, on or right beside their own flow, never on a shape, another label or another line (Purchase 2002 [V] for horizontal text; the rest [SYN]).
7. **Element size**: about 7±2 processes per diagram, and split into a lower level beyond that (Moody complexity management [V]; Visual Paradigm, Azure "layer, don't overload" [V]).

## How the skill applies them

| Rule | Done by | Check |
|---|---|---|
| 0 crossings; if any, near 90° | `dfd.py arrange` (simulated annealing on a grid; acute crossings cost more) | `metrics` → `crossings`, `min_crossing_angle` |
| No flow passes through a shape | arrange penalty | `lines_through_shapes` = 0 |
| Short flows, few very long ones | arrange: length + extra cost past 2.2 grid cells | `longest_flow`, `length_cv` |
| Rows and columns | grid placement (320×210 px cells) | positions on the grid |
| Reading direction | `orient` picks the mirror image where 1.0 starts top-left and process→process flows go right/down | look at the PNG |
| Trust zones | arrange penalises any element inside a zone it does not belong to | `zone_intruders` = 0 |
| Copies instead of long lines | `layout` tries them automatically (`arrange --copies CLI=2,D2=2` by hand): each flow uses the nearest copy; copies marked `*`; at most 2–3 per element (evidence mixed: Henry 2008 [S]) | compare `metrics` with and without copies |
| Parallel flows | straight lanes 24 px apart with exact border points (`exitPerimeter=0`); no kinks | zoom the PNG |
| Labels | candidate positions along / beside the flow, scored against shapes, other labels and other lines; nearest-flow test so a label is never read as another flow's | `label_overlaps`, `labels_on_shapes` = 0; `labels_on_other_lines` low |
| Same type = same shape, size, fill | fixed style table | — |
| Survives B/W print | shape carries the type (circle / box / open box); fills are pale, outlines dark | grayscale render |
| Legend, title, footer | every page: title top-left, key (only the symbols used, plus `*` if copies), system · page · version line (C4, Azure [V]) | — |
| Fonts ≥ 12 px | flow labels 12, shapes 13 (AWS conventions [V]) | — |

## Workflow for a dense page (≈8 processes, 40+ flows)

1. `python3 scripts/dfd.py layout model.json --write` does the search for you: for each decomposition page it runs `arrange` with 4 seeds × copy options (none, each entity/store with 4+ flows, the busiest two and three together) in parallel, scores every result with the **real** page metrics and keeps the best (zone intruders, crossings, lines through shapes, labels on shapes, label overlaps, copies, then labels on lines and length). Time-boxed (`--budget`, default 150 s per page, best so far kept; on a 36-flow page with 12 cores: 1 crossing in 150 s, 0 with a longer budget). Entities get a small penalty off the outer ring. Tested on three domains: library (pt, 7 processes), web shop (en, trust zones), clinic (ru, 8 processes / 36 flows: 16 crossings → 0, 3 copies). Manual `arrange --copies ... --seed` stays for experiments.
2. `python3 scripts/dfd.py metrics model.json` → crossings 0, lines through shapes 0, labels on shapes 0.
3. Render (`preview.py --scale 2`), look at it, then give the PNG to a **fresh reader** (`agents/dfd-viewer.md`): first glance, three path-tracing tasks, unattachable labels. A fix is only kept if the metrics stay the same and the reader's problems go away.
4. Last touch: `"label_at"` on one flow, or swap two cells by hand in `"positions"` and re-run `metrics`.

## Do not

- Do not draw decisions, double-headed arrows or unlabeled flows (structural lint: `check`).
- Do not use colour as the only cue. Use 3–4 hues at most, one meaning per colour (Azure, GOV.UK [V]).
- Do not let a page mix abstraction levels.
- Do not keep a duplicate that removes no crossing and shortens no flow.
- Do not rotate text. Do not use fonts under 12 px.

## Open questions to test with real readers

(research/05) Do copies help classmates trace a flow faster? Is grayscale enough, or do pale fills help? Is mid-flow or near-source the best label position?
