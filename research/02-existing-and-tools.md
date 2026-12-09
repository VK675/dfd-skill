# 02 - Existing DFD/draw.io skills and tools (research, 2026-12-09)

Method: `gh search repos/code`, `gh api`, raw file reads and WebFetch of official docs. Everything below with a URL was actually opened (SKILL.md / source read), except where marked "(unverified)". Star counts are as of today. Nothing here was rendered in the draw.io GUI: the draw.io CLI is not installed on this machine (`which drawio` is empty), so the sample file was checked only with `xmllint` + the official XSD (see section 3.6).

---

## 1. Existing skills, agent prompts, MCP servers

### 1.1 DFD-specific skills (closest competitors)

| Repo / file | What it does | Structure | Strengths | Weaknesses | Copy / avoid |
|---|---|---|---|---|---|
| [tractorjuice/arckit-codex `skills/arckit-dfd/SKILL.md`](https://github.com/tractorjuice/arckit-codex/blob/main/skills/arckit-dfd/SKILL.md) (same skill in arckit-kimi, arckit-antigravity, archinex) | Yourdon-DeMarco DFD, levels 0/1/2, outputs `data-flow-diagram` DSL **and** Mermaid, plus process spec table, store table, data dictionary, requirements traceability | One long SKILL.md: notation table, levels table, interview in ONE question round with Recommended defaults, naming rules (Verb+Noun process, plural noun store, noun-phrase flow), numbering (0; 1,2,3; 1.1; D1,D2 stable across levels), quality checklist, output doc template | Best written *rules* I found: naming, numbering, "D-numbers consistent across levels", one-round interview with defaults, states Yourdon's "Figure 0" = ArcKit Level 1 | Tied to ArcKit project layout (`projects/`, doc-control headers, templates) - heavy; no draw.io output; Mermaid is "approximate" (cylinder for store); no balancing check procedure | COPY naming + numbering rules, spec/dictionary tables, one-round interview with defaults. AVOID governance boilerplate |
| [iamcaominhtien/flow `plugins/flow/skills/dfd/SKILL.md`](https://github.com/iamcaominhtien/flow/blob/main/plugins/flow/skills/dfd/SKILL.md) (1 star) | LLM writes a JSON spec; `flow.py build` places boxes, routes lines, validates, emits HTML + `.drawio` | JSON spec (`elements[]` with `kind: external/process/store`, `flows[]` with `from/to/label`), levels 0/1/2 as separate spec files, level 2 has `opens: {spec, process}` | **Closest to what we want.** Script refuses invalid DFDs (flow entity->entity, store->store, entity<->store, process with no output = black hole); warns on 4-7 processes at L1, 3-6 at L2, store only read/written; **balancing check** between L2 and the L1 it opens (flows may be split with `of:`); "never write coordinates yourself"; "do not say it looks good, you have not seen it" | Balancing only L2 vs L1 (not 0 vs 1); text width estimated; author says the draw.io file was only checked in a viewer; icons/themes noise; tiny repo, 1 star | COPY: spec-then-script architecture, refusal rules, balancing semantics (`of:` split), honesty line. AVOID: decorative icon/tone system |
| [simoneonofri/web-standards-review `skills/dfd-mermaid/SKILL.md`](https://github.com/simoneonofri/web-standards-review/blob/main/skills/dfd-mermaid/SKILL.md) | Shostack-style DFD in Mermaid for threat modeling, with a mandatory "dictionary" artifact | Canonical IDs `EE-01, PO-01, DF-01, DS-01, TB-01` separate from Mermaid-safe renderer IDs (`EE1_User`); dictionary row for every element; diagram-vs-dictionary set-equality validation; fixed visual config (thick arrows `==>`, trust boundaries = dashed `subgraph`) | Clean ID discipline; "dictionary must equal model set exactly" is a good machine check; trust boundary = subgraph, no fake nodes | Mermaid only; depends on contracts/schemas of a sibling repo; no levels/balancing; 0 stars | COPY: canonical-ID vs renderer-ID split, set-equality check, TB as container. AVOID: contract-resolution machinery |
| [joshconkel/skills-repo `skills/dfd-threat-model/SKILL.md`](https://github.com/joshconkel/skills-repo/blob/main/skills/dfd-threat-model/SKILL.md) | DFD from a codebase + a project .md; Yourdon-DeMarco; trust boundaries via a 5-check heuristic; STRIDE notes; 2 output files | Workflow: read doc first (treat as hypothesis), grep code for four element types, trust-boundary heuristic (network reachability, ownership, auth-state change, data-classification change...), `references/legend.md`, `references/microservices.md` | Good **code-to-DFD** method (what to grep for), "treat the doc as a hypothesis to verify"; explicit boundary heuristic | Mermaid with CSS hack for open store; L1 only | COPY: code-scan heuristics and trust-boundary checks as a *reference file* |
| [allsmog/randori-plugin `skills/dfd-generation/SKILL.md`](https://github.com/allsmog/randori-plugin/blob/main/skills/dfd-generation/SKILL.md) | PASTA threat-modeling plugin, Mermaid DFD with trust zones | Element->Mermaid table; solid vs dotted arrows for boundary crossing; standard trust-zone table (Untrusted/DMZ/App/Data/Management) | Simple, readable zone table | Uses `[/ /]` parallelogram for entity (non-standard), cylinder for store; Mermaid only | Idea: dotted edge = boundary crossing (but prefer explicit boundary container) |
| [cosmoswafer/rockbot `.agents/skills/dfd-md/SKILL.md`](https://github.com/cosmoswafer/rockbot/blob/main/.agents/skills/dfd-md/SKILL.md) (CC0) | DFDs as `.md` + Mermaid, one dataflow per file, L2/L3 in subdirectories; DFD vs code audit loop | "Verifiable: every flow maps to a real API call/function/DB access"; revise-DFD -> implement -> review cycle; shared data-structure coupling between DFDs | Review-against-code loop; "keep happy path under 5-7 nodes, split rather than grow"; low redundancy | Software-implementation heavy (type-driven design sections) - off-topic for a teaching/review skill | COPY: 5-7 node budget, "verify flows against code" review mode |
| [bilus/dfd `skills/dfd/SKILL.md`](https://github.com/bilus/dfd/blob/main/skills/dfd/SKILL.md) | Condensed text DSL -> SVG/PNG, **linear** flows only | Line-per-node DSL: `[Process]`, `{Entity}`, `\|Store\|`, `> label` | Very compact syntax | "Not for branching"; not real DFD semantics (no levels, no numbering rules) | Shows the minimal-DSL temptation; AVOID, our model must be a graph |
| [FelineStateMachine/diagramzip `skills/data-flow-diagram/SKILL.md`](https://github.com/FelineStateMachine/diagramzip/blob/main/skills/data-flow-diagram/SKILL.md) | Short "when to use / how / review" card | 5-step how + 5-question review checklist | Compact review checklist ("every process has input and output", "flows named with data not 'handles'", "decomposed diagrams balanced") | Renderer-agnostic, no concrete output | COPY checklist wording |
| [naorsabag/openhop `skills/openhop/SKILL.md`](https://github.com/naorsabag/openhop/blob/main/skills/openhop/SKILL.md) (52 stars) | "data flow" in the *runtime* sense: YAML of hops, interactive step-through viewer | YAML + `openhop push`; "Definition of Done" checklist inside SKILL.md; forbids returning a sketch and offering detail later | Strong Definition-of-Done pattern | Not DFD in the structured-analysis sense (sequence of hops, no stores/levels) | COPY: Definition-of-Done checklist block |
| [sethdford/claude-skills `.../data-flow-diagram-security`](https://github.com/sethdford/claude-skills/blob/main/security/threat-modeling/skills/data-flow-diagram-security/SKILL.md), [vinayaklatthe/microsoft-security-skills `skills/threat-modelling`](https://github.com/vinayaklatthe/microsoft-security-skills/blob/main/skills/threat-modelling/SKILL.md) | Threat-modeling skills touching DFDs (listed by `gh search code`; I read only sethdford's 47-line file) | thin prose skills | - | thin | nothing to copy |

Not found at the time (2026-12-09 morning; later corrected, see the end of this file and research/08-09): no DFD-specific MCP server, Cursor rule or custom GPT on GitHub (searches "dfd claude skill", "data flow diagram skill" return the above only). Commercial: [Visual Paradigm AI DFD guide](https://www.visual-paradigm.com/guide/ai-assisted-visual-modeling-top-down-dfd-decomposition/) and [MockFlow DFD generator](https://mockflow.com/ai/data-flow-diagram-generator/) (vendor marketing, not opened in depth). Academic: [CEUR NLP4RE paper on LLM-generated DFDs from user stories](https://ceur-ws.org/Vol-3672/NLP4RE-paper3.pdf) (L1 only; abstract seen via search snippet).

**Key finding (as of the first search; see research/09 for pytm LLM elements, STRIDE-GPT's draw.io editor and jgraph drawio-mcp):** nobody combines (a) all levels 0..2 with *balancing across every parent/child pair*, (b) a teaching mode, (c) a review mode with a rules checklist, and (d) both native `.drawio` (multi-page) and proper Mermaid. `iamcaominhtien/flow` is the nearest, but it is a 1-star plugin, build-only, no review/teach, no Mermaid.

### 1.2 draw.io skills / MCP servers (the output side)

| Project | What it is | Notes for us |
|---|---|---|
| [jgraph/drawio-mcp](https://github.com/jgraph/drawio-mcp) (5.9k stars, official) | 4 routes: hosted MCP app server `https://mcp.draw.io/mcp`, `@drawio/mcp` tool server, **plugins for Claude Code / Codex / Copilot**, project instructions. Tools: `create_diagram` (XML/Mermaid/PlantUML/CSV), `search_shapes` (10k+ shapes -> exact style strings), `get_drawio_reference`, `create_semantic_diagram` | Plugin install: `/plugin marketplace add jgraph/drawio-mcp`. Its skill is a good template for *delivery*, not for DFD semantics |
| [jgraph `plugins/claude-code/skills/drawio/SKILL.md`](https://github.com/jgraph/drawio-mcp/blob/main/plugins/claude-code/skills/drawio/SKILL.md) (386 lines) | Official skill. Pipeline: author Mermaid (-> `drawio -x -f xml -o out.drawio in.mmd`) or XML, **repair pass**, optional `--layout` ELK, export png/svg/pdf with `-e` (embedded XML) | Copy: the **repair pass** (strip text around XML, escape `<`/`&` in attributes), "never XML comments", "edge must have `<mxGeometry relative="1" as="geometry"/>`", "convert Mermaid to .drawio FIRST, then export (direct .mmd->PNG with -e crashes)", CLI locating logic, `--disable-gpu` troubleshooting. Weakness: generic, no DFD notation, no semantic checks |
| [jgraph `shared/xml-essentials.md`](https://raw.githubusercontent.com/jgraph/drawio-mcp/main/shared/xml-essentials.md) | 10-line XML rules: vertex/edge templates, `html=1`, escape HTML, `<br>` not `\n`, orthogonal edges, labels 1-3 words | Short enough to inline in our reference |
| [Agents365-ai/drawio-skill](https://github.com/Agents365-ai/drawio-skill) (11.2k stars, MIT, pushed 2026-12-05) | Architecture-diagram skill from NL/code/Terraform/K8s/SQL/OpenAPI...; `diagramctl.py build model.json --from ir -o x.drawio`; has `references/diagram-ir.md`, `diagram-types.md`, `shapes.md`, `autolayout.md`, `troubleshooting.md` (progressive disclosure), CI "architecture tests", drift diff | **Pattern to copy:** a canonical **IR separating meaning from geometry** (`nodes[] {id,label,kind,properties,provenance}`, `edges[] {id,source,target,label,kind}`; ids stable, never `0`/`1`), generator script builds `.drawio`; `sync` reconciles instead of regenerating (keeps manual layout). I read SKILL.md headings and diagram-ir.md only. No DFD notation |
| [bahayonghang/drawio-skills](https://github.com/bahayonghang/drawio-skills) (303 stars) | "YAML-first, offline-first": `.spec.yaml` -> `.drawio` + sidecars, themes, validation (structure/layout/quality), multi-page bundles | Confirms the spec-first approach is what popular skills converge on. Heavy (Trellis scaffolding, academic overlay) |
| [lgazo/drawio-mcp-server](https://github.com/lgazo/drawio-mcp-server) (1.5k), [simonkurtz-MSFT/drawio-mcp-server](https://github.com/simonkurtz-MSFT/drawio-mcp-server), [Sujimoshi/drawio-mcp](https://github.com/Sujimoshi/drawio-mcp), [yohasacura/drawio-mcp](https://github.com/yohasacura/drawio-mcp) | Community MCPs: drive a *live* draw.io (browser extension) or write XML files programmatically | Not needed: our skill can be file-based; an MCP adds install friction |
| Also seen (names only, not read): marianfoo/btp-drawio-skill, little-hands/claude-drawio-skill, sparklabx/drawio-ai-kit, tam159/next-role `.claude/skills/drawio-skill` | niche drawio skills | - |
| [anthropics/skills](https://github.com/anthropics/skills/tree/main/skills) | Official repo has no diagram/DFD/draw.io skill (listing: algorithmic-art, brand-guidelines, canvas-design, claude-api, doc-coauthoring, docx, frontend-design, internal-comms, mcp-builder, pdf, pptx, skill-creator, slack-gif-creator, theme-factory, web-artifacts-builder, webapp-testing, xlsx...) | Gap is real; `skill-creator` is the format reference |

### 1.3 What we should beat
1. Most existing DFD skills are **build-only** (correction 2026-12-09, critic round 1: iamcaominhtien/flow refuses invalid specs and checks L2-vs-L1 balancing; izar/tm_skills lints pytm models); none found teaches (explains why a rule exists, walks a student from context diagram to L2) or **reviews** an existing diagram with a numbered rule list.
2. Balancing is rarely checked, and only L2-vs-L1 in the best case. We check every parent/child pair, including Level 0 vs Level 1.
3. Mermaid output is "approximate" (cylinder store, wrong shapes). Mermaid now has a real `datastore` shape (section 4) - use it with a fallback.
4. draw.io output is either absent or single-page. We emit **one page per level, with cross-page links**.
5. Few ship a *machine-checked* model (flow and pytm-based skills do, partly): ID uniqueness, no black holes/miracles, no entity<->entity flows, label rules. A small Python validator makes the skill deterministic instead of "trust the LLM".

---

## 2. Tools that model DFDs (schemas = inspiration for our intermediate format)

| Tool | Source | Element model |
|---|---|---|
| **OWASP pytm** (1.2k stars) [repo](https://github.com/OWASP/pytm), [README](https://raw.githubusercontent.com/OWASP/pytm/master/README.md) | Python "threat model as code"; `tm.py --dfd` emits Graphviz dot, `--seq` PlantUML, `--report`, `--json` | Classes: `TM, Element, Server, ExternalEntity, Datastore, Actor, Process, Dataflow, Boundary, Lambda, LLM, Agent`. `Boundary("User/Web")`; `user.inBoundary = B`; `Dataflow(src, dst, "label")`. Elements have `inBoundary`, `inputs`, `outputs`, plus security attributes. **Flat, object-reference model, boundary is an attribute of the element** - nice and simple |
| **Threagile** (794 stars) [repo](https://github.com/Threagile/threagile), [example yaml](https://github.com/Threagile/threagile/blob/master/demo/example/threagile.yaml) | YAML threat model, generates data-flow diagram + data-asset diagram + risks | `technical_assets:` each with `id`, `type: external-entity / process / datastore`, `technology`, `internet`, ratings; `communication_links` nested in the asset (target, protocol, data_assets_sent/received, `readonly`); top-level `data_assets:` (the *data dictionary*, with CIA ratings) and `trust_boundaries:` with `technical_assets_inside:` and `trust_boundaries_nested:` (nesting!). Separation of **data assets** from **flows** is worth copying |
| **OWASP Threat Dragon** (1.7k stars) [repo](https://github.com/OWASP/threat-dragon), [schemas dir](https://github.com/OWASP/threat-dragon/tree/main/td.vue/src/assets/schema), [schema docs](https://github.com/OWASP/threat-dragon/blob/main/docs/development/schema.md) | Web/desktop editor; JSON model `{version, summary{title,owner,description,id}, detail{diagrams[], contributors, reviewer, ...}}`; each diagram has `diagramType` (e.g. `STRIDE`) and `diagramJson.cells[]` (AntV X6 format) | Cell `type` values (verified from `ThreatDragonModels/demo-threat-model.json`): `tm.Actor`, `tm.Process`, `tm.Store`, `tm.Flow` (has `source`/`target`), `tm.Boundary` (source/target - a boundary is a *line/curve*, not a container). Cells carry `threats[]`, size/position. Also being migrated to the Threat Model Library (TML) schema: Trust Zone / Trust Boundary / Control / Threat objects |
| **Microsoft Threat Modeling Tool** [feature overview](https://learn.microsoft.com/en-us/azure/security/azure-security-threat-modeling-tool-feature-overview), [DFD elements](https://learn.microsoft.com/en-us/training/modules/tm-create-a-threat-model-using-foundational-data-flow-diagram-elements/1b-elements) | Windows desktop, `.tm7` | Five parent stencils: **process, external interactor, data store, data flow, trust boundary**; warns about unconnected elements. I could not verify the `.tm7` file format (proprietary, undocumented in what I read) |
| **data-flow-diagram (pbauermeister/dfd)** [repo](https://github.com/pbauermeister/dfd) (22 stars, GPLv3), PyPI `data-flow-diagram` | Text DSL -> Graphviz -> SVG/PNG/PDF; Yourdon SA/SD + SA/RT | `process ID Label`, `entity`, `store`, `control`, `channel`; flows `A --> B label`, `<->`, `::>` signals; `style context` draws the context bubble as a circle. Used as output format by ArcKit. Our IR can export to it cheaply (optional) |
| **ArcKit DSL + Mermaid** | see 1.1 | Same four types + numbering rules |
| **Mermaid / PlantUML** | see section 4 | no native DFD; flowchart shapes |
| **Visio Gane-Sarson template** [MS doc](https://support.microsoft.com/en-us/visio/create-a-gane-sarson-data-flow-model-diagram) | Reference for Gane-Sarson shapes (rounded process, open-ended store) | notation reference only |

**Common denominator** (what an IR must hold): element types {external entity | process | data store}, flows with source/target/label, trust boundary as grouping/overlay (not classic Yourdon - an addition from threat modeling), stable IDs, optional security attributes. Everything else is annotation.

---

## 3. draw.io technical details

### 3.1 File format (verified: [file-format reference](https://www.drawio.com/docs/reference/file-format/), [AI-generation FAQ](https://www.drawio.com/doc/faq/ai-drawio-generation), [style reference for AI](https://www.drawio.com/docs/reference/diagram-generation/style-reference/))
- `mxfile` > one `diagram` per page (attrs `id` unique in the file, `name` = tab label) > `mxGraphModel` > `root` > `mxCell`s.
- Every page needs `<mxCell id="0"/>` and `<mxCell id="1" parent="0"/>`. Cell ids unique **per page**; `vertex="1"` xor `edge="1"`.
- **Uncompressed XML is accepted** ("draw.io opens both forms"; saves plain unless `compressed="true"`). The official FAQ says AI should generate plain XML, never Base64/deflate. A bare `<mxGraphModel>` also opens, but multi-page requires the full `mxfile` wrapper.
- Edges must reference existing `source`/`target` ids and contain a child `<mxGeometry relative="1" as="geometry"/>` (jgraph skill: a self-closing edge cell does not render).
- Edge label = the edge's `value`. Label background: `labelBackgroundColor=#FFFFFF;` (or `defaultLabelBackgroundColor=page`).
- Escape HTML in `value`: `&lt;br&gt;` for a line break with `html=1` in style; never `\n`. No XML comments. Style: `key=value;` pairs, booleans `0/1`, unknown keys are silently ignored (typos fail silently).
- Non-rectangular shapes need matching `perimeter=` (e.g. `ellipsePerimeter`) or edges attach to the bounding box.
- Children of a container: `parent="<container id>"`, coordinates relative to the container. An edge belongs to the innermost container holding both endpoints (jgraph skill).
- **Page links**: wrap a cell in `<UserObject id=".." label="1.0 Take Order" link="data:page/id,<diagram id>">` - target is the diagram **id**, not name (style reference, section Multiple pages). Handy for "drill-down" process -> child page.
- Official XSD: https://www.drawio.com/xsd/mxfile-1.0.xsd (structure only; style strings are not validated).

### 3.2 DFD shapes (verified in jgraph source: [`Sidebar-DFD.js`](https://github.com/jgraph/drawio/blob/dev/src/main/webapp/js/diagramly/sidebar/Sidebar-DFD.js), [`mxDFD.js`](https://github.com/jgraph/drawio/blob/dev/src/main/webapp/shapes/mxDFD.js))
The sidebar library is "Data Flow Diagrams" (More Shapes > Software; [blog](https://www.drawio.com/blog/data-flow-diagrams)). Verbatim style strings from the source:

| DFD element | draw.io style string (from Sidebar-DFD.js) |
|---|---|
| External entity / terminator, plain | `html=1;dashed=0;whiteSpace=wrap;` (listed as "Activity / Process / Entity / External Interactor") |
| External entity with ID badge | `html=1;dashed=0;whiteSpace=wrap;shape=mxgraph.dfd.externalEntity` (the sidebar adds a child cell "Id", `autosize=1;part=1;resizable=0;strokeColor=inherit;fillColor=inherit;gradientColor=inherit;`) |
| Process, Yourdon circle | `shape=ellipse;html=1;dashed=0;whiteSpace=wrap;aspect=fixed;perimeter=ellipsePerimeter;` |
| Data store, open on both sides (Yourdon, two parallel lines) | `html=1;dashed=0;whiteSpace=wrap;shape=partialRectangle;right=0;left=0;` |
| Data store, open on one side (Gane-Sarson style) | `html=1;dashed=0;whiteSpace=wrap;shape=partialRectangle;right=0;` |
| Data store with ID compartment | `html=1;dashed=0;whiteSpace=wrap;shape=mxgraph.dfd.dataStoreID;align=left;spacingLeft=3;points=[[0,0],[0.5,0],[1,0],[0,0.5],[1,0.5],[0,1],[0.5,1],[1,1]];` |
| Cylinder data store (not DFD-canonical) | `shape=cylinder;whiteSpace=wrap;html=1;boundedLbl=1;backgroundOutline=1;` |
| Directional connector | `endArrow=classic;html=1;` |

- **Gane-Sarson process (rounded rect with ID band) is NOT in the built-in library.** (My source read shows no such entry.) We would construct it ourselves, e.g. `rounded=1;arcSize=12;whiteSpace=wrap;html=1;` with label `1.0<br>Name`, or a `swimlane;swimlaneCorners=1;...startSize=20` for a real ID band. Constructed by me from documented keys, **not** verified against a rendering - needs a visual test.
- Trust boundary (our addition, not in the DFD library): a dashed container, e.g. `rounded=0;whiteSpace=wrap;html=1;fillColor=none;dashed=1;dashPattern=8 8;strokeColor=#666666;verticalAlign=top;align=left;container=1;` (keys from the style reference: `dashed`, `dashPattern`, `container`; the full string is my assembly, untested visually).

### 3.3 Edge styles
From the style reference: `edgeStyle=orthogonalEdgeStyle;rounded=1;` (right angles), `curved=1`, `elbowEdgeStyle;elbow=horizontal`, straight if omitted. Pin sides with `exitX/exitY/entryX/entryY` (0..1). Two opposing flows between the same pair (A->B and B->A) overlap on straight edges: use orthogonal style with different exit/entry points, or `Array as="points"` waypoints, or set offset `y` in the label geometry. Bidirectional single arrow: `startArrow=classic;endArrow=classic`.

### 3.4 Auto-layout (draw.io Desktop CLI), per [jgraph skill](https://github.com/jgraph/drawio-mcp/blob/main/plugins/claude-code/skills/drawio/SKILL.md)
- `drawio -x -f xml --layout horizontalFlow -o out.drawio in.drawio` - presets `verticalFlow, horizontalFlow, verticalTree, horizontalTree, radialTree, organic` (ELK); custom: `--layout '[{"layout":"elkLayered","config":{"elk.direction":"RIGHT"}}]'`; `--layout libavoid` = orthogonal edge re-routing only. Needs a recent desktop build; I did not test it (not installed here). Without desktop, we compute coordinates ourselves in the generator script (simple layered layout: entities at the edges, processes in the middle, stores between - the same placement heuristic as `iamcaominhtien/flow`).
- draw.io also converts **Mermaid -> editable .drawio** with its own parser/layout (`drawio -x -f xml -o out.drawio in.mmd`; or the plugin's `scripts/mermaid-to-drawio.js` using Chrome/Chromium) - a cheap fallback path that gives auto-layout for free, but loses DFD shapes (cylinder/rect only unless we post-process styles).

### 3.5 CLI export (sources: [drawio-desktop README](https://github.com/jgraph/drawio-desktop), `src/main/electron.js`, jgraph skill)
```bash
drawio -x -f pdf -a -e -b 10 -o out.pdf in.drawio        # all pages (-a: pdf/svg/html/json only), embed XML (-e)
drawio -x -f png -p 2 -e -b 10 -s 2 -o l1.png in.drawio  # one page (1-based) per PNG; loop over pages
drawio -x -f svg --optimize-svg -o out.svg in.drawio
```
Other flags (jgraph skill): `-t` transparent PNG, `--width/--height`, `--disable-gpu` when "GPU process isn't usable" (VMs/CI), `--layout`. `electron.js` also implements a page range option (`pageRange`). On headless Linux the Electron app typically needs a display (xvfb) or `--disable-gpu` - from the troubleshooting row of the jgraph skill; xvfb itself not verified. On this machine, `drawio` is not installed (Arch: install from AUR/flatpak; not checked) so the skill must degrade gracefully: deliver `.drawio` + Mermaid and tell the user how to export.

### 3.6 Minimal verified-looking `.drawio` (circle process, entity, open data store, two labelled arrows)
Style strings are the verbatim ones from `Sidebar-DFD.js` (3.2); the file passes `xmllint --noout`, validates against the official XSD (`xmllint --schema mxfile-1.0.xsd`: "validates"), and a script confirmed unique ids, existing parents/sources/targets and an `mxGeometry` on each edge. **Not opened in draw.io** (not installed). Saved as `/home/Sunless/Projects/dfd-skill/research/minimal-dfd.drawio`.

```xml
<mxfile host="app.diagrams.net" compressed="false">
  <diagram id="dfd-l1" name="Level 1">
    <mxGraphModel dx="800" dy="500" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="827" pageHeight="583" math="0" shadow="0">
      <root>
        <mxCell id="0"/>
        <mxCell id="1" parent="0"/>
        <mxCell id="ee1" value="Customer" style="html=1;dashed=0;whiteSpace=wrap;" vertex="1" parent="1">
          <mxGeometry x="40" y="140" width="120" height="60" as="geometry"/>
        </mxCell>
        <mxCell id="p1" value="1.0&lt;br&gt;Take Order" style="shape=ellipse;html=1;dashed=0;whiteSpace=wrap;aspect=fixed;perimeter=ellipsePerimeter;" vertex="1" parent="1">
          <mxGeometry x="280" y="110" width="120" height="120" as="geometry"/>
        </mxCell>
        <mxCell id="ds1" value="D1&amp;nbsp;&amp;nbsp;Orders" style="html=1;dashed=0;whiteSpace=wrap;shape=partialRectangle;right=0;left=0;" vertex="1" parent="1">
          <mxGeometry x="520" y="140" width="140" height="60" as="geometry"/>
        </mxCell>
        <mxCell id="f1" value="Order details" style="edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;endArrow=classic;labelBackgroundColor=#FFFFFF;" edge="1" parent="1" source="ee1" target="p1">
          <mxGeometry relative="1" as="geometry"/>
        </mxCell>
        <mxCell id="f2" value="New order" style="edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;endArrow=classic;labelBackgroundColor=#FFFFFF;" edge="1" parent="1" source="p1" target="ds1">
          <mxGeometry relative="1" as="geometry"/>
        </mxCell>
      </root>
    </mxGraphModel>
  </diagram>
</mxfile>
```
Multi-page = append more `<diagram id="dfd-l0" name="Level 0"> ...own mxGraphModel with its own cells 0 and 1... </diagram>` siblings. Drill-down link: replace the process cell with `<UserObject id="p1" label="1.0&lt;br&gt;Take Order" link="data:page/id,dfd-l2-1"><mxCell style="..." vertex="1" parent="1"><mxGeometry .../></mxCell></UserObject>` (pattern from the style reference; not tested here).
Known simplification in the sample: process is 120x120 circle, which fits ~2 label lines; long names need a bigger circle or `fontSize`.

---

## 4. Mermaid for DFDs

- No DFD diagram type. Everyone uses `flowchart` ([ArcKit](https://github.com/tractorjuice/arckit-codex/blob/main/skills/arckit-dfd/SKILL.md), [randori](https://github.com/allsmog/randori-plugin/blob/main/skills/dfd-generation/SKILL.md), [dfd-mermaid](https://github.com/simoneonofri/web-standards-review/blob/main/skills/dfd-mermaid/SKILL.md), [joshconkel](https://github.com/joshconkel/skills-repo/blob/main/skills/dfd-threat-model/SKILL.md)).
- Shape mapping used in practice: entity `["Name"]` (rectangle), process `(("1.0 Name"))` (circle) or rounded `("...")` for Gane-Sarson, store `[("D1 Name")]` (cylinder) or `[["D1 Name"]]`, flow `-->|label|`, trust boundary = `subgraph`.
- **Newer shape syntax**: `A@{ shape: datastore, label: "D1 Orders" }` - documented in the current [Mermaid flowchart docs](https://github.com/mermaid-js/mermaid/blob/develop/packages/docs/syntax/flowchart.md) ("Datastore (Top and bottom border)"; alias `data-store` in [`flow-shapes.ts`](https://github.com/mermaid-js/mermaid/blob/develop/packages/shared/src/parser/flow-shapes.ts)); e2e fixture says "v12 shape 'datastore'". That docs page says the expanded `@{ shape: ... }` syntax started in v11.3.0, but **the exact version that added `datastore` I could not verify** (ArcKit claims 11.15.0 - unverified). Other usable shapes from the same page: `circle`, `dbl-circ`, `stadium`, `lin-rect`, `cyl`. That means a faithful Yourdon store (two parallel lines) is possible in Mermaid, but older renderers (GitHub's embedded Mermaid may lag - not checked) will reject it: provide a fallback `[("...")]`.
- Other limits: edge-label placement is automatic; two opposite flows between the same pair render as two curved lines but crowd; no multi-page (one diagram per code fence, so one fence per level); layout is non-deterministic across renderers; circle size grows with text; `subgraph` boundaries cannot be nested with edges to the subgraph itself reliably (general Mermaid caveat, not verified here); ids must be Mermaid-safe (use dfd-mermaid's canonical-ID vs renderer-ID split); use `<br/>` in labels and quote labels with parentheses.
- Mermaid is therefore the **preview / docs / GitHub-friendly** output; `.drawio` is the **editable** output.

---

## 5. Recommendations for our skill

### 5.1 Structure (progressive disclosure, like Agents365 and jgraph)
```
dfd/
  SKILL.md                 # <= ~200 lines: modes, workflow, Definition of Done, pointers
  references/
    notation.md            # Yourdon-DeMarco vs Gane-Sarson, symbol table, 4 element types (+ trust boundary as security overlay)
    levels-and-balancing.md# L0/L1/L2 rules, 7+-2, numbering (0; 1,2; 1.1), D-numbers stable, balancing algorithm
    rules-checklist.md     # numbered review rules R1..Rn (black hole, miracle, gray hole, entity<->entity, store<->store, entity<->store, unnamed flows, verb-only labels)
    teaching.md            # step-by-step lesson script, worked example, common student mistakes
    code-to-dfd.md         # grep heuristics + trust-boundary 5-check (from joshconkel)
    drawio.md              # XML rules, verbatim style table (3.2), repair pass, CLI export, page links
    mermaid.md             # shape mapping, datastore + fallback, one fence per level
  scripts/
    dfd_model.py           # load/validate IR (JSON/YAML), balancing + rules checks, prints numbered findings
    to_drawio.py           # IR -> multi-page .drawio (own layout), XSD-light checks
    to_mermaid.py          # IR -> Mermaid per level
    export.sh              # detect drawio CLI; pdf/png/svg; graceful fallback
  assets/mxfile-1.0.xsd?   # optional, for offline validation
  examples/                # context + L1 + L2 sample IR and their outputs
```
Modes in SKILL.md: **teach** (explain + guide, user draws; matches the user's "teach, don't do" habit), **build** (from description/code -> IR -> files), **review** (parse existing .drawio/Mermaid/IR -> findings by rule number). Interview pattern from ArcKit: ask everything in one round, each question with a recommended default, list assumptions in the closing summary.

### 5.2 Intermediate format (IR)
One JSON/YAML file for the whole system, levels as *views* over one model (better than one spec per level: balancing and stable IDs come for free; Agents365's IR and pytm/Threagile both keep one model):
```yaml
system: {id: SYS, name: Online Shop}
notation: yourdon        # or gane-sarson
elements:                # external entities, stores: global; processes: hierarchical ids
  - {id: E1, type: entity, name: Customer}
  - {id: D1, type: store,  name: Orders, pii: true}
  - {id: P1, type: process, name: Take Order, parent: P0}      # P0 = whole system
  - {id: P1.1, type: process, name: Validate Basket, parent: P1}
boundaries:                      # optional trust boundaries (security overlay)
  - {id: TB1, name: Internet, contains: [E1]}
flows:
  - {id: F1, from: E1, to: P1, data: "Order details", dict: [item_id, qty, address]}
levels:                          # which process each diagram decomposes
  - {page: "Level 0", process: P0}
  - {page: "Level 1", process: P0, children: true}
  - {page: "Level 2: P1", process: P1}
```
Design notes (each borrowed): canonical IDs separate from renderer IDs + dictionary set-equality (dfd-mermaid); data dictionary separate from flows (Threagile `data_assets`); provenance (file:line) for code-derived elements (Agents365); flows are stored once at the lowest level they exist and *derived upward* by the script, or stored at each level and checked for balance - decide one (recommend: store per-level and check, because teaching/review of hand-drawn diagrams needs exactly that check); `of:` split markers for one parent flow divided into several child flows (flow plugin).

### 5.3 Output formats
1. **.drawio (primary)**: multi-page, uncompressed, one page per level, `UserObject` page links on decomposable processes, verbatim shape styles from 3.2, repair pass after writing, XSD check if available, ELK layout only if CLI present, otherwise built-in layered layout in `to_drawio.py`.
2. **Mermaid (preview)**: one fence per level; `datastore` shape with `[(...)]` fallback; thick arrows and TB subgraphs per dfd-mermaid.
3. Optional: PDF/PNG via CLI when present; optional `data-flow-diagram` DSL export (cheap, ArcKit does it).
4. Review mode input: accept `.drawio` (parse styles back to element types: ellipse -> process, `partialRectangle` -> store, else entity), Mermaid, or IR.

### 5.4 What to beat (concrete)
- Deterministic validator (script, not prose): refuses entity<->entity, store<->store, entity<->store flows; black hole, miracle; unnamed/verb-only flow labels; 7+-2 warnings; D-numbers consistent; **full balancing across every parent/child pair** (flow set, direction, label; allow `of:` splits). Cite rule numbers in review output.
- Teaching mode with graded steps and common-mistake catalogue; no competitor has one.
- Never claim "looks good" without rendering or at least validating (flow plugin's honesty line); say explicitly when nothing was rendered.
- Do not put governance/project boilerplate (ArcKit) or decorative themes (flow/Agents365) in the core path.
- Keep SKILL.md short; push detail into references (Agents365, jgraph pattern).

### 5.5 Open items / to verify before building
- Visual test of the sample in real draw.io (install desktop or open in app.diagrams.net) - confirm `partialRectangle` with `left=0;right=0` looks like two parallel lines, label inside circle fits.
- Design and visually test Gane-Sarson process + trust-boundary container styles (3.2).
- Test `UserObject` page-link syntax and `--layout` flags with a real CLI.
- Confirm which Mermaid version first shipped `datastore`, and whether GitHub's renderer supports it.
- Check licences if code/text is reused: ArcKit repos (licence not checked), flow (not checked), rockbot dfd-md is CC0, Agents365 and bahayonghang MIT, pbauermeister/dfd GPLv3 (do not copy code).


## Corrections after critic round 1 (2026-12-09)
- DFD/threat-model MCP servers now exist: @modular-intelligence/threat-modeling (DFD validation, unencrypted boundary crossings) and OWASP ThreatAtlas (threat knowledge base, CI gate). See research/08-critic-round1.md for the full competitor table.
- "Many Portuguese/Brazilian courses use Nível 0 = contexto" rests on few sources (Lucid/Miro pt pages + the user's own course); SKILL.md no longer says "most" and no longer infers the convention from the language.
