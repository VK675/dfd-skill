# 07 - Layout algorithms for DFDs (research)

Scope: how practical tools lay out and route diagrams, what we can port to a stdlib-only Python script (`scripts/dfd.py`, `layout()` ~line 416, `arrange()` ~986, edge emission in `to_drawio()` ~533), and how draw.io treats ports and labels.

Evidence legend: **[V]** verified in a source I actually read this session (URL given); **[K]** general knowledge, not re-verified here, test before relying on it. No claim is made about things I could not open (flagged "not verified").

---

## 1. Layered (Sugiyama) layout

### What the tools do
- **Graphviz dot** (Gansner, Koutsofios, North, Stephen, "A Technique for Drawing Directed Graphs", https://www.graphviz.org/documentation/TSE93.pdf) **[V]**, four passes:
  1. Rank assignment by **network simplex**, minimising weighted edge length with edge-length constraints; first the graph is made acyclic; "multiple edges are merged into one edge whose weight is the sum" for ranking (section 2).
  2. Vertex ordering per rank: **weighted median** sweeps (up/down alternating) plus **transpose** (swap adjacent nodes while crossings drop), iterated with a "keep best" copy. The paper says the median method "consistently performs better than the barycenter method".
  3. Coordinate assignment (priority/auxiliary-graph network simplex).
  4. Edge routing as splines.
  - Flat edges (same rank): "we try to aim them all in the same direction across the rank ... flat edges generally point from left to right" (section 3). Edge labels on inter-rank edges are "off-center virtual nodes", so the label gets its own space and cannot collide with nodes; flat-edge labels are harder (section 5/6).
- **ELK Layered** (https://eclipse.dev/elk/reference/algorithms/org-eclipse-elk-layered.html) **[V]**: defaults GREEDY cycle breaking, NETWORK_SIMPLEX layering (alternatives Coffman-Graham, MinWidth), LAYER_SWEEP crossing minimisation (+ greedy switch), BRANDES_KOEPF node placement, ORTHOGONAL edge routing. Has port constraints, port sorting, edge-label placement (CENTER, MEDIAN_LAYER strategy, label side selection SMART_DOWN), edge label spacing 2, node spacing 20.
- Wikipedia summary (https://en.wikipedia.org/wiki/Layered_graph_drawing) **[V]**: cycle removal = feedback arc set, NP-complete, greedy heuristics; longest-path layering gives the minimum number of layers; crossing minimisation NP-complete even one layer at a time, so average/median sweeps + adjacent swaps; **Brandes-Koepf** coordinate assignment is linear time and gives at most two bends per edge.

### Cycles
Layered layout needs a DAG. Standard fix: pick a feedback arc set (greedy: dot uses DFS-based reversal [V paper sec. 2.1 title "Making the graph acyclic"]; ELK GREEDY [V]), draw reversed edges against the flow. DFDs are full of 2-cycles (request/confirmation) and loops through stores (write then read). Reversing one of the pair is harmless because for ranking dot already merges parallel/antiparallel multi-edges into one weighted edge [V]. So: **rank on the undirected-collapsed "pair graph"**, not on individual flows.

### Fit for DFDs
- Good: gives one reading direction (left-to-right), short edges (min total length), crossings reduced by median sweeps, labels can get reserved space (virtual node trick).
- Weak: DFD flows are mostly bidirectional pairs, so "direction" comes from *roles*, not edges. Better rank seeds than raw edge direction **[K, design judgement]**: entities that mainly send (sources) leftmost, entities that mainly receive rightmost, stores in the column of the process that writes them, processes in the middle by data-flow order (process number 1, 2, 3... usually follows the business sequence and is a free hint).
- Level-0/context diagram (1 process, N entities) is not layered at all: it is a star; keep the current two-column approach or use a radial/two-sided layout.
- Variants for data-flow/BPMN **[not verified in sources read here]**: ELK is used for Sprotty/node-RED-like editors and, via draw.io's own MCP, as a post-layout step (see below); Camunda/bpmn.io has its own layered-ish layouter, not researched. Treat "used by BPMN tools" as unverified.
- draw.io itself exposes `postLayout: "elk"` and `routing: "libavoid"` in its MCP reference (https://cdn.jsdelivr.net/npm/@drawio/mcp@1.5.0/src/xml-reference.md) **[V]**; that doc says libavoid keeps vertex positions and recomputes only connectors. These are options in the draw.io MCP, not in plain `.drawio` XML, so they do not help a stdlib script producing XML.

### Simplified implementation for us
Because we already have an SA grid placer with crossing counting, a full Sugiyama is unnecessary. Use Sugiyama as the **initial placement + objective term** (see plan #3): layer = column, order inside a column by median sweeps, then let the existing annealer refine with a "flow direction" penalty.

```
rank_assign(pair_graph):            # longest-path, then balance
    break cycles: DFS from sources (entities with most out-flow), reverse back-edges
    layer[v] = 0 for sources; layer[v] = max(layer[u]+1 for u in preds)
    # optional tightening (cheap network-simplex substitute):
    repeat: for v with all-succ layers > layer[v]+1 and fewer in than out edges: layer[v] += 1
order(layers):
    init order by DFS; best = copy
    for it in range(24):
        sweep down then up: pos[v] = median(pos of neighbours in adjacent layer) (keep v in place if none)
        sort layer by pos; transpose: swap adjacent pair if crossings(layer pair) drops
        keep best by total crossings
coords: x = layer * Dx; y = rank-in-layer * Dy, then relax: y[v] = median(neighbour y), resolve overlaps by min gap
```
Long edges (span > 1 layer): insert dummy points; draw as polyline through dummy y-coordinates only if orthogonal mode is on; in straight mode prefer re-ranking or duplicating the node (existing feature).

---

## 2. Orthogonal layout and routing

- **Topology-shape-metrics (Tamassia)** **[V via search snippets: https://www.ac.tuwien.ac.at/files/pub/Mutzel02b.pdf and https://arxiv.org/pdf/2008.10373]**: planarization (embedding; insert dummy vertices at crossings), orthogonalization (angles/bends via min-cost flow, bend-minimal for a *fixed* embedding; over all embeddings it is NP-hard), compaction (coordinates). It is the basis of yEd's orthogonal layout (that attribution is **[K]**, not verified). Too heavy for us: min-cost flow plus planarization is hundreds of lines and gains little on 6-12 node diagrams.
- **libavoid** (Wybrow et al., "Orthogonal connector routing", GD 2009; "Seeing Around Corners", Diagrams 2014; https://www.adaptagrams.org/documentation/libavoid.html **[V]**: "fast, object-avoiding orthogonal and polyline connector routing"). The page does not describe the algorithm; from the paper titles and my background **[K, not verified]**: orthogonal visibility graph + A* with bend/segment penalties, then "nudging" to separate overlapping parallel segments. This is the right model to copy for a routing pass: a small grid/visibility A* with a bend penalty, and a nudging step that spreads shared channels.
- **draw.io orthogonalEdgeStyle**: the draw.io MCP reference says it is for "Flowcharts, architecture, network diagrams, BPMN" and that the built-in router has "no awareness of other shapes, so a wire will run straight across any box between its endpoints" **[V, xml-reference.md above]**. So `orthogonalEdgeStyle` gives bends but not obstacle avoidance; we must supply waypoints (`<Array as="points">`) ourselves for anything non-trivial. (I could not open the official drawio.com doc page; 404.)
- **ELK** defaults to ORTHOGONAL routing and has separate spacings for edge-edge (10), edge-node (10) between layers **[V]**.
- **When orthogonal beats straight** **[K + design judgement]**: dense diagrams with many nodes in a grid, long edges that must go around shapes, parallel flows between the same pair (lanes are natural in a channel), and when bends are in the same direction as reading. Straight is better when nodes are few, edges short, and nodes are circles (an orthogonal edge must meet a circle at a tangent-less point, usually at 0/90/180/270, limiting ports to 4). Recommendation: **keep straight edges as default; make orthogonal an option for the lower levels (>= 6 nodes)** and only when both endpoints are aligned or one bend suffices (L-shape/Z-shape), which needs no router, just 1-2 waypoints.

Cheap orthogonal routing for us:
```
route(edge):  # shapes on a grid
    candidates = [straight, L(x-first), L(y-first), Z(mid-x), Z(mid-y)]
    cost = 1000*node_hits + 100*crossings_with_placed_edges + 10*bends + length
           + 200*overlap_with_collinear_placed_segment
    pick min; place edges longest-first; spread collinear shared segments by +-lane offset
```

---

## 3. Port assignment and parallel edges

### In other tools
- Graphviz: `headport/tailport` default `center`: "the edge is aimed towards the center of the node, and then clipped at the node boundary" (https://www.graphviz.org/docs/attrs/headport/) **[V]**. The docs page said nothing about parallel edges; dot's paper says "For multiple flat edges, a spline is computed for the first one, and succeeding edges are drawn by adding..." (line 1309 of the PDF, truncated in my read) **[V, partial]**: the idea is one routed curve and the others derived as offsets, i.e. a bundle.
- ELK: PortConstraints, PortAlignment JUSTIFIED (ports spread evenly along the side), PortSorting, port spacing 10 **[V]**. Ports on a side are ordered to avoid crossings; that is the model: **side first, then order along the side by angle/position of the neighbour**.

### In draw.io XML (verified in mxGraph source)
From `mxGraph.getConnectionConstraint` and `getConnectionPoint` (https://raw.githubusercontent.com/jgraph/mxgraph/master/javascript/src/js/view/mxGraph.js) **[V]**:
- The constraint exists only if both `exitX` and `exitY` (or entry) are present.
- `exitPerimeter` / `entryPerimeter` default **true**; `exitDx/Dy` default 0.
- Point = `bounds.x + X*bounds.width + dx`, `bounds.y + Y*bounds.height + dy` (bounds = perimeter bounds of the vertex, so relative to the shape's bounding box, also for ellipses).
- If perimeter is true, this point is then **projected onto the perimeter** with the shape's perimeter function (`view.getPerimeterPoint(vertex, point, false)`), i.e. moved toward the centre line: that is what makes parallel lanes converge/kink. If perimeter is false, the exact point is used (only rotation/direction is applied). In `mxGraphView.getFixedTerminalPoint` the result is used as the terminal point as-is (the comment mentions rounding disabled because it broke label positions).
- Conclusion: **draw.io does respect exact boundary points on ellipses when `exitPerimeter=0;entryPerimeter=0`**, but it does not check that the point is on the curve; our code must compute a point that is really on the ellipse (the existing `port()` does: `t = sqrt(r^2 - off^2)`). Add `exitDx=0;exitDy=0` as we already do.
- The draw.io desktop app may use `Graph.js` overrides; I only read mxGraph core. **Test in the real app** for the final claim.

### Why the current lanes can still kink (hypotheses, **not verified**; check by rendering)
1. Context level uses a single waypoint (`<Array as="points">` at the lane midpoint): that is a deliberate bend, and with the other end floating (no ports) the line is aimed at the centre, so lanes join the shape at converging angles.
2. Ports for lower levels are computed from centre-to-centre direction `u`; if a node is moved afterwards or `positions` pinned with different sizes, ports are stale.
3. Rectangles (entity, store): the lane offset can push a port past the corner when `off` > half the side; clamp.
4. Store (`partialRectangle`) and process use different perimeters; only rectangle/ellipse are exact.

### Recommended port scheme
```
for each node v:
    for each incident edge e (grouped by neighbour w):
        angle[e] = atan2(w.center - v.center)
    sides: for rect nodes pick side by angle octant (E,S,W,N); for circles choose any angle
    order edges on each rect side by projected coordinate of neighbour (avoids crossings, ELK-style)
    spread: positions on the side at (k+1)/(n+1) of the side length minus margin, min spacing 20 px
    circles: spread ports symmetrically around angle[group], step = 2*asin(lane_gap/(2r))
    parallel pair (a<->b, n lanes): lane offsets o_k = (k-(n-1)/2)*gap applied on BOTH ends with the same normal
        => parallel straight lines; arrowheads end exactly on the border
```

---

## 4. Edge label placement

### Literature
- Edge label placement (ELP) is NP-hard; Kakoulis and Tollis proved it and gave an algorithm for hierarchical drawings; penalties cover labels on wrong edge and overlap between labels (search result summaries: https://link.springer.com/content/pdf/10.1007/978-3-540-31843-9_16.pdf, patent https://patents.google.com/patent/US6091424) **[V via summaries only; I did not read the paper bodies]**. A survey statement: methods are greedy/exhaustive search, physical models like simulated annealing, and integer programming. Yifan Hu, "Visualizing Graphs with Node and Edge Labels" (https://arxiv.org/pdf/0911.0626) **[V, intro read]**: ELP "assume[s] the geometry of the graph, other than the labels, is fixed", goal is minimising overlaps and keeping the label-edge association unambiguous; related work includes truncating labels and reserving vertical space during layout; and an MILP/heuristic family. dot uses virtual nodes (above).
- Pattern commonly used in practice: **candidate positions per label -> penalty per candidate -> pick by greedy / SA over a conflict graph**. That structure is cheap to implement and is what I recommend.

### draw.io label geometry (verified in mxGraphView.js: https://raw.githubusercontent.com/jgraph/mxgraph/master/javascript/src/js/view/mxGraphView.js) **[V]**
For an edge with `<mxGeometry relative="1">`:
- `x` in **[-1, 1]**: position along the edge by arc length: `dist = round((x/2 + 0.5) * length)`; -1 = source, 0 = middle, 1 = target.
- `y`: perpendicular offset in px from the line at that point (along the segment normal).
- `<mxPoint as="offset" x= y=>`: extra offset in px added in absolute x/y after the above (`nx*gy + offsetX`, `ny*gy - offsetY` in the code).
- So **to put a label beside the line**: choose `x` (along) and `y` = +/-(label half-height + 4) (perpendicular), or use the offset point. `y` is rotated with the line, which is exactly what we want; the offset is not. Label is centred on the resulting point; label size is not stored, so we must estimate the box (current code: `len*6.2+10` width, fontSize 11).
- Set `labelBackgroundColor=none` when the label is beside the line (existing code does), keep white only when on the line.
- Label text box width: set via style `whiteSpace=wrap;` and no width in geometry (edge labels have no width attribute; line breaks via `&#10;` as we do). **[K]**

### Algorithm for us
```
for each edge: compute polyline P (straight: 2 points), length L
candidates(e): for t in [0.25,0.35,0.5,0.65,0.75] (x = 2t-1), side in [+1,-1], and "on line" (y=0) -> 11 cands
    box = rect centred at point(t) + side*(h/2+4)*normal, size (w_text, h_text)
penalty(c) = 1000*overlap_area(c.box, any node box)      # pad nodes by 4
           + 1000*overlap(c.box, other already-placed label)
           + 300*crossing(c.box, any other edge segment)  # segment-rect intersection
           + 50*dist_to_own_edge_mid_normalised + 20*(side==-1)  # prefer midpoint, upper side
           + 400*(c.box nearer to another edge than to its own)   # association ambiguity
greedy: order edges by number of candidates with penalty<1000 ascending (most constrained first)
        pick min-penalty candidate given placed labels
improve: 2000 iterations of SA/ICM: re-pick random edge's candidate, accept if total drops (or by Metropolis)
emit: x = 2t-1, y = side*(h/2+4)  (relative geometry, perpendicular), no offset
```
Pure stdlib, <100 lines, runs in ms. Parallel pairs: the two labels naturally go on the outer sides of their own lane.

---

## 5. Metrics we can compute (all stdlib)

Sources: Purchase 2002, "Metrics for Graph Drawing Aesthetics", J. Visual Languages & Computing 13 (https://innovis.cpsc.ucalgary.ca/innovis/uploads/Courses/InformationVisualizationDetails2009/Purchase2002.pdf; formulas not read, only the title/abstract via search) **[V partial]**; Dunne and Shneiderman 2009 (crossing angle, node occlusion, edge tunneling, https://www.cs.umd.edu/users/ben/papers/Dunne2009Improving.pdf) **[V partial]**; Huang et al. 2013 (crossing angle resolution: larger smallest crossing angle better, https://arxiv.org/pdf/1306.2404) **[V partial]**. The formulas below are mine, simple and standard.

| Metric | Definition | Target |
|---|---|---|
| crossings | count proper segment intersections between edges not sharing an endpoint (code has `_seg_cross`) | 0 |
| crossing angle | min over crossings of acute angle; score = angle/90 | >= 60 deg ideal, bad < 30 |
| bends | number of waypoints, or 0 for straight | 0 straight; <=2 orth |
| edge length | mean, and CV = std/mean; also max/min ratio | CV < 0.5; no edge > 2.5x median |
| edge-node overlap | segment (or its label-free polyline) intersecting a non-endpoint node box padded by 6 px | 0 |
| label-label overlap | area of intersection between label boxes | 0 |
| label-node overlap | label box vs node boxes | 0 |
| label-edge crossings | label box vs edges other than its own | 0 |
| angular resolution | min angle between edges at a node (Purchase) | > 20 deg |
| parallelism | for each parallel group, max angle difference between lanes | < 1 deg |
| grid conformance | share of nodes with x or y equal to a column/row centre (+-2 px); alignment count = number of node pairs with same cx or cy | high |
| flow direction | fraction of edges whose dx > 0 (L-to-R) [or dy > 0], computed on the "main" direction of each pair (treat the pair as one, use sender-role direction); also share of edges with |dx| > 2|dy| (near-horizontal) and slope uniformity | >= 0.8 |
| long diagonals | count of edges whose angle to nearest axis is between 15 and 75 deg | 0 or few |
| compactness | bounding-box area / sum node area, aspect ratio near 1.4 (landscape page) | - |

Combine into one cost used by the annealer and printed as a report (`--metrics`): `cost = 1000*node_edge + 500*label_overlap + 100*crossings + 20*long_diagonals + 10*bends + 30*(1-flow_ratio)*E + length_CV*50 + alignment_penalty`. Weights are starting guesses, tune on tests/examples.

---

## Implementation plan for our script

Ranked by (benefit x certainty) / effort. Effort: S < 1 h, M ~ half a day, L > 1 day.

### 1. Metrics module and `--metrics` report (S) - do first
Benefit: makes every later change measurable; lets the annealer and tests assert "0 label overlaps, 0 node-edge hits, flow >= 0.8". Pseudocode: see section 5; reuse `_seg_cross`, `_seg_hits_box`; add `rect_overlap`, `seg_rect_hit`, `angle_between`. Add to `tests/test_dfd.py` as assertions on `examples/`.

### 2. Label placement post-pass with candidates + greedy + SA (M)
Benefit: directly fixes label-label and label-shape collisions; labels beside the line instead of on it; highest visible gain. Uses draw.io geometry verified in section 4 (`x` along in [-1,1], `y` perpendicular px, no offset). Pseudocode: section 4. Needs edge polylines and node boxes after layout, so run it as the last step before XML emission; replace `stagger`/`side`/`label_at` ad-hoc logic but keep `label_at` as a user override.

### 3. Flow-direction objective + layered seed for the annealer (M)
Benefit: gives a reading direction and shorter edges; removes most long diagonals. Add to `arrange()` cost: `+ w_flow * (#edges against main direction)` and `+ w_diag * (#edges with 15 < angle < 75 deg)` and `+ w_len * sum(len)`. Seed with the layered placement (section 1 pseudocode: pair-graph ranks, entities-as-sources left, sinks right, stores next to their writer, median ordering) instead of random. Edges between ranked pair use the same direction; antiparallel flows count as one pair.

### 4. Port assignment rewrite: side-first, ordered, exact on border, same-normal parallel lanes (M)
Benefit: removes kinks where lanes join shapes, evenly spaced ports, arrowheads on the border, lanes truly parallel. Always emit `exitX/exitY/entryX/entryY` with `exitDx=0;exitDy=0;...Perimeter=0` for every edge (not only parallel ones) so draw.io never re-projects (verified behaviour, section 3); drop the single waypoint at the context level in favour of ports. Pseudocode in section 3. Verify by exporting a PNG with draw.io CLI/preview.py and inspecting pixels near ports (hypotheses in section 3 are untested).

### 5. Node-edge overlap repair (S-M)
Benefit: no line through an unrelated shape. For each edge hitting a non-endpoint node box: (a) first try swapping/moving in the annealer (cost term weight 1000), (b) else add a one-waypoint detour at box corner + 10 px margin, (c) else duplicate the node (existing feature). Cheap, uses `_seg_hits_box`.

### 6. Grid/alignment snapping and uniform spacing (S)
Benefit: neat look. After placement snap x to layer columns, y to a 10 px grid, equalise gaps; add alignment bonus to cost (count of aligned centres). draw.io `gridSize=10` already set.

### 7. Optional orthogonal mode for lower levels (M-L)
Benefit: clearest reading for dense diagrams, bundled lanes. Enable only with `--ortho`. Candidate routes straight/L/Z with the cost from section 2, edges placed longest-first, collinear overlaps nudged by lane offset; emit `edgeStyle=orthogonalEdgeStyle;rounded=0;` plus explicit `<Array as="points">` so draw.io does not re-route (the router ignores other shapes, source in section 2). Ellipse ports limited to 4 compass points, so only good for rectangles; processes would use 4-port ellipses (works but limits lanes to 1-2 per side). Risk: moderate; keep off by default.

### 8. Full Sugiyama with dummy nodes / network simplex (L) - not recommended now
Benefit over #3 is marginal for <= 12 nodes with an annealer already counting crossings. Revisit only if diagrams grow beyond ~20 nodes.

### Expected combined effect
#1 + #2 + #4 address the three user-visible problems (label collisions, kinks) at M effort total; #3 addresses diagonals and reading direction; #5-#6 polish. Suggested order of work: 1 -> 2 -> 4 -> 3 -> 5 -> 6 -> (7).

---

## Sources actually read
- Gansner et al., dot paper: https://www.graphviz.org/documentation/TSE93.pdf (full text read via pdftotext, selected sections)
- ELK Layered reference: https://eclipse.dev/elk/reference/algorithms/org-eclipse-elk-layered.html
- Layered graph drawing (Wikipedia): https://en.wikipedia.org/wiki/Layered_graph_drawing
- Data-flow diagram (Wikipedia): https://en.wikipedia.org/wiki/Data-flow_diagram (levels, store/flow rules, 3-9 processes per diagram)
- Graphviz headport: https://www.graphviz.org/docs/attrs/headport/
- mxGraph source: https://raw.githubusercontent.com/jgraph/mxgraph/master/javascript/src/js/view/mxGraph.js (getConnectionConstraint/getConnectionPoint) and .../mxGraphView.js (getPoint, getFixedTerminalPoint)
- draw.io MCP XML reference: https://cdn.jsdelivr.net/npm/@drawio/mcp@1.5.0/src/xml-reference.md
- libavoid overview: https://www.adaptagrams.org/documentation/libavoid.html (no algorithm detail on the page)
- Hu, labels in graph drawing: https://arxiv.org/pdf/0911.0626 (intro and related work)
- Search-result summaries only (bodies not read): Kakoulis/Tollis ELP, Purchase 2002, Dunne/Shneiderman 2009, Huang 2013, Tamassia TSM.

## Not verified / open
- Official draw.io docs page on orthogonal edge style (404); mxEdgeStyle.OrthConnector behaviour with fixed ports.
- draw.io desktop overrides of mxGraph (Graph.js) for ellipse constraints; test with a rendered export.
- Purchase's exact formulas; BPMN-tool layouters; yEd's algorithm details; libavoid internals.
