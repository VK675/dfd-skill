---
name: dfd
description: Data Flow Diagrams (DFD) at every level - context diagram, level 0/1/2, balancing, data dictionary - for students and engineers. Teaches the concepts, interviews the user like a systems analyst before drawing, builds draw.io / Mermaid diagrams from a checked model, and reviews existing DFDs (including .drawio files) against the classic rules. Also covers the industry layer (trust boundaries, STRIDE, PCI/GDPR data-flow maps). Use when the user asks about DFDs, "diagrama de fluxo de dados", "диаграмма потоков данных", context diagrams, or wants a DFD drawn, explained or reviewed.
disable-model-invocation: true
---

# DFD skill

A DFD shows **what data enters a system, where it is transformed, where it rests and where it leaves**. It never shows order, decisions or loops (that is a flowchart / BPMN). Everything in this skill follows from that sentence.

Files (read only what the current step needs):

| File | Read when |
|---|---|
| `references/theory.md` | explaining levels, notations, rules, related models; worked example |
| `references/rules.md` | reviewing: every rule code the checker prints, plus the checks only a human can do |
| `references/intake.md` | Step 0 and checkpoints: questions about the *job* (purpose, help level, conventions, deliverable) |
| `references/questions.md` | interviewing about the *system* before drawing; validating a draft |
| `references/visual.md` | readability rules and the layout workflow (`layout`, `metrics`, `dfd-viewer`) |
| `references/approaches.md` | the skill's own methods: field ledger (G01), `lineage`, `stories`, round-trip `diff`, layout search, help ladder, boundary tests |
| `references/industry.md` | engineer mode: threat modeling, trust boundaries, compliance, keeping DFDs alive |
| `references/model-format.md` | writing the JSON model the scripts read |
| `scripts/dfd.py` | `check`, `layout`, `drawio`, `mermaid`, `metrics`, `import`, `tables` (dictionary, CRUD, event list), `stride`, `lineage`, `stories`, `diff` (stdlib Python 3.9+) |
| `scripts/preview.py` | render a .drawio to PNG so you can look at your own output |
| `agents/dfd-critic.md`, `agents/dfd-stakeholder.md`, `agents/dfd-viewer.md` | fresh-eyes review; role-played interviewee; fresh reader of a rendered PNG |
| `agents/dfd-skill-critic.md` | independent critic of this skill itself (black-box, adversarial, competitors); for maintainers |
| `examples/biblioteca.*` | student example: 3 levels, Portuguese, Yourdon, with tables |
| `examples/webshop.*` | engineer example: Gane–Sarson, trust boundaries, flow annotations, STRIDE sheet |
| `tests/` | `python3 -m unittest discover -s tests` after changing the scripts |

Paths are relative to this skill's folder.

## Step 0 - settle four things before anything else

Ask in one short message, offering defaults so the user can answer "ok" (full list with defaults, later questions and the help ladder: `references/intake.md`, U1–U4 now, the rest when they matter):

1. **Purpose and help level.** Learning the concept / a school or university assignment / a real system (design review, threat model, compliance)? And how much should you do: teach / coach / review / draft?
   - **Graded or practice work → coach mode** (below). Do not produce the diagram the user is supposed to produce.
   - Real system or explicit "draw it for me" → build mode.
2. **Level naming.** Two conventions exist and students lose marks mixing them:
   - `context-is-0` (most Portuguese/Brazilian courses, Lucidchart, Miro): **Nível 0 = Diagrama de Contexto**, Nível 1 = first decomposition.
   - `context-then-0` (DeMarco, Yourdon, most English textbooks): Context diagram, then **Level 0 / Diagram 0** = first decomposition.
   If unsure, use the course template's wording; otherwise label diagrams by content ("Diagrama de contexto", "Decomposição do processo 2").
3. **Notation.** Yourdon–DeMarco (process = circle, store = two parallel lines) or Gane–Sarson (process = rounded rectangle with id strip, store = open-ended box with D1). Default: whatever the course examples use; else Yourdon.
4. **Language** of labels (pt / en / ru) and how many levels are required.

Skip any question the conversation, the assignment text or an existing diagram already answers. If an assignment/brief exists, read it first (document analysis) and ask only about gaps.

**Cannot ask (headless, batch, agent run):** do not stop. Write each question you would have asked with the default you chose under **Assumptions** in the deliverable, then continue.

**Sources disagree** (the course's sample answers vs the student's own interviews, brief vs teacher template): the student's own interviews describe *their* company and win for content; the teacher's template wins for format and conventions. Anything still contradictory: mark it "unclear: ask the teacher/client", never decide it silently.

## Modes

### Learn - explain a concept
Use `references/theory.md`. Explain with one small example from the user's own domain, then ask 1–2 check questions ("why can't the Orders store appear on the context diagram?"). One idea per message for beginners. Common confusions to clear early: DFD vs flowchart; external entity vs store (a person *outside* who sends/receives data vs data the system *remembers*); an employee can be an external entity if the system does not do their work for them.

### Elicit - interview before drawing
Use `references/questions.md`. Order: boundary → entities → events (including time-triggered ones) → outputs → stores → data contents → exceptions → (engineer mode) security.
- 3–5 questions per message, plain words ("who sends you information?", never "list the external entities").
- Ask about **data**, not screens and not step order.
- After each block, restate the model so far in a short table and ask "did I get this right?".
- When the user does not know (fictional company), offer 2–3 realistic options labelled as examples, record the choice in an **Assumptions** list.
- Ask for real artefacts first (receipt, form, message, spreadsheet, report): each is an output or a store with its fields (`approaches.md` §9).
- Collect 3–6 **stories** in the user's words: one per main event, at least one exception and one time-triggered case. They become `"stories"` in the model and are replayed against every draft (`dfd.py stories`).
- Build the **event list** (event | type external/temporal | trigger data | response = process | outputs | stores). Each event response becomes a level-1 process; group if more than ~9.
- **Time-triggered events** (daily list, reminder 2 days before, monthly report): no "Clock" entity in Yourdon/Gane–Sarson. The process reads the stores it needs; the trigger is written in the event list (`dfd.py check` notes such processes as T01 so you remember to).
- **Business rules** (max 20 per class, cancel up to 2 h before, 3 no-shows → block) are not flows. They go into the minispec of the process that applies them; the DFD only shows the data the rule needs (bookings, class capacity) and the outcome (refusal notice).
- Draft the context diagram early and refine it; beginners correct a draft faster than they answer a long questionnaire.
- For practice, the user can interview a simulated employee: spawn the `dfd-stakeholder` agent with the case brief (only if the user wants that).

### Build - produce the diagrams
1. Write the model JSON (`references/model-format.md`): entities, stores, data dictionary, one diagram per level with explicit flows.
2. `python3 scripts/dfd.py check model.json` → fix every error; consider each warning and note.
   Then `python3 scripts/dfd.py stories model.json` (every story walks through; processes no story touches are questioned) and, for key outputs, `python3 scripts/dfd.py lineage model.json "Output flow"` (each field traced to where it enters, is calculated, or a grey hole).
3. Read the result as a human too: the checker cannot see grey holes, physical details, vague names, missing events or wrong boundaries (`references/rules.md`, section H).
4. Output:
   - draw.io: `python3 scripts/dfd.py drawio model.json -o name.drawio` (one page per level; busy entities are duplicated and marked `*`).
   - Mermaid: `python3 scripts/dfd.py mermaid model.json -o name.md` (for Obsidian, GitHub, docs).
   Before step 4, lay out the pages: `python3 scripts/dfd.py layout model.json --write` (every decomposition page without `"positions"`: dozens of grid layouts with and without copies of busy entities/stores, run in parallel and judged by the real page metrics; 20 s–3 min). It keeps trust zones free of foreign elements. `--diagram N --all` redoes one page.
5. Look at it: `python3 scripts/dfd.py metrics model.json` (targets: 0 crossings, 0 lines through shapes, 0 labels on shapes, 0 zone intruders), then `python3 scripts/preview.py name.drawio` and Read the PNGs (the window is sized to each page). For a report use `--scale 2`.
   Before delivering a dense page, give the PNG to the `dfd-viewer` agent (fresh reader, path-tracing tasks) when its fresh eyes can change the result; keep a fix only if `metrics` stays as good and the reader's problems go away (`references/visual.md`). Last touches: `"label_at"` on one flow, or swap two cells in `"positions"` (`references/model-format.md`). Tell the user that dragging shapes in draw.io is fine; the model stays the source of truth.
6. Deliver with: the data dictionary, the event list, the CRUD matrix (`python3 scripts/dfd.py tables model.json -o tables.md` drafts all three: fill every `?` and confirm the event types), the assumptions, and a short "how to read it" paragraph per level (one sentence per flow if the course template asks for it).
   Page titles follow `levels`; to match a course's own wording exactly, set `"title"` on a diagram in the model.

### Review - check an existing DFD
- **.drawio file:** `python3 scripts/dfd.py import file.drawio [level1.drawio ...] --check -o model.json`. The import notes catch drawing problems the rules cannot: arrows not attached to shapes, labels that are loose text boxes instead of arrow labels, two-headed arrows, flowchart diamonds, unnumbered processes. Shapes are classified by style (ellipse/rounded = process, partialRectangle/cylinder = store, other boxes = entity): confirm the classification with the user if the notation is unusual.
- **Image or PDF:** read it, transcribe into the model JSON yourself (say what you read), then run `check`.
- **Text/table description:** same, transcribe then check.
- Then the human pass (`references/rules.md` H-checks) and the walkthrough questions (`references/questions.md` §Validation). If the brief or interviews give cases, write them as `"stories"` and run `dfd.py stories`; for an output whose content looks wrong, `dfd.py lineage` shows where each field would have to come from.
- Comparing versions, or a student's model with a reference answer: `dfd.py diff old.json new.json` (matches by names, so ids may differ).
- **Brief coverage:** list the events, outputs and nouns the brief / interviews mention and tick each against the diagram; then the reverse: every flow and process should trace back to a source line. Missing items are gaps; untraceable ones are scope creep (ask, do not delete).
- A .drawio written by `dfd.py` itself has no drawing notes by construction: judge only content.
- Report: most serious first; for each problem say *where*, *why it is wrong* (the reason, not just the rule) and *one way to fix it*. Point to the user's own sources (interview answers, brief) when a flow or entity contradicts them; quote them in their original language. In coach mode use the coach reply format below instead.
- Spelling and accents: one summary line at most. Content first.
- Optional fresh eyes: the `dfd-critic` agent, for a final review before submission or a design review. It starts cold and costs tokens: say why before spawning it.

### Audit against an implementation (code, a website, an API)
When a system already exists, compare its real boundary with the context diagram:
1. Per external role, list what the person or system **enters** (forms, uploads, API requests, webhooks) and what it **receives** (pages, receipts, labels, SMS/e-mail, exports, reports). Read the data layer and the screens, not every file.
2. Table: role | data in | data out | on the diagram? (yes / hidden inside a bundled label / missing). Then the reverse list: flows the diagram shows that the code does not do.
3. For each mismatch decide with the user which side is wrong: the diagram (it forgot real data) or the implementation (it misses a need from the interviews).
4. Coach mode: boundary flows only. Do not derive internal processes or stores from the code for the student, that would hand them their level 1.

### Engineer mode (real systems)
Read `references/industry.md`. Usually one or two levels, scoped to one feature or service. Add on demand: trust boundaries, flow annotations (data type, protocol, authentication, encryption), data classification (PII, card data, secrets), STRIDE per element / per boundary-crossing flow ending in work items, compliance maps (PCI DSS 1.2.4 account-data flows, GDPR Article 30 records). In the model: `boundaries` (named zones with member ids; processes inherit their parent's zone) and per-flow `data`, `protocol`, `auth`, `encrypted` (see `references/model-format.md`). The .drawio then shows dashed zones and red boundary-crossing flows; `python3 scripts/dfd.py stride model.json -o threats.md` gives the worksheet (every element + every crossing flow, STRIDE letters to consider, columns for threat / mitigation / owner). Keep the diagram in the repo (Mermaid or the JSON model), with owner and date, and refresh it when a new service, data path, boundary or third party appears.

## Coach mode (assignments, learning)

The user learns by doing. You:
- explain, ask, review, point to the rule and the reason;
- give **one next step at a time** and wait;
- never draw their graded diagram or write their flow names for them. Use a *different* domain for examples (the skill's library example, a gym, a clinic) so nothing can be copied;
- may run `dfd.py import --check` on their file and translate the findings into plain hints ("look at the arrow from Gerente: is anything attached at its end?").

If the user explicitly asks you to draw it, say once that it is their graded work, then follow their decision.

**Coach reply format** (resolves "report everything" vs "one step at a time"):
1. One line: overall state (what already works, so they keep it).
2. The **3 most important** problems in full: where → why it matters (cite the rule or their own interview line) → a hint as a *question* ("where does the price on the Fatura come from?"). Never the corrected name, arrow or diagram.
3. The rest as a short checklist (one line each, no fixes), so nothing is hidden.
4. **One** next step to do now. Wait for them before going further.
Naming the arrow that is wrong is fine; naming what it should be is not.

## Hard rules (the checker enforces most; you enforce all)

- Every flow has a process at one end at least: no entity→entity, entity→store, store→store.
- Every flow is named with a **noun** for the data (Pedido, Fatura, Order details). Unnamed flows only to/from a store when they move the whole record.
- Processes are **verb + object** (Registar encomenda, Validate payment) and numbered: 1.0, 2.0 … then 2.1, 2.2 … Numbers are ids, not order.
- Context diagram: exactly one process, no stores.
- Each process has at least one input and one output (no black hole, no miracle) and its outputs can be made from its inputs (no grey hole).
- Every store is written by some process and read by some process somewhere in the model.
- **Balancing:** a child diagram has exactly the parent process's inputs and outputs, same entities, same names, or parts defined in the data dictionary (`Pedido = Dados do cliente + Produto + Data`). Stores used only inside one process may first appear in its child (local stores).
- 3–9 processes per diagram; stop decomposing when a process can be described in about one page of structured English (a minispec).
- No decisions, diamonds, loops, start/end symbols, "if" labels or physical details (Excel, e-mail, WhatsApp) in a logical DFD. Those belong in the minispec, a flowchart or a physical DFD.

## Done when

- [ ] Level naming, notation and language match the course or team convention; every page is titled.
- [ ] Context diagram: one process, every entity, every boundary flow, no stores.
- [ ] `dfd.py check` shows no errors; each warning is fixed or explained; G01 notes answered (input added or field marked calculated).
- [ ] `dfd.py stories` passes, and every process is touched by some story (or its event is explained).
- [ ] H-checks done (`references/rules.md`): no grey holes, events complete incl. time-triggered, exceptions covered, logical names.
- [ ] The data dictionary defines every flow and store; it matches the ER model if there is one.
- [ ] Event list and assumptions written down.
- [ ] `layout` + `metrics`: 0 crossings, 0 lines through shapes, 0 labels on shapes, 0 zone intruders (or explained). Looked at the rendered picture: no dangling arrows, labels on their arrows, readable at print size.
- [ ] Engineer mode: trust boundaries, classification, threats → work items, owner + date.

## Honesty

- "No errors" from the checker means only that the mechanical rules pass; say so.
- Theory sources: the classic rules come from DeMarco, Yourdon and Gane–Sarson. Industry claims in `references/industry.md` are limited to what was verified (Microsoft SDL/TMT, OWASP, AWS, GitLab, GitHub, PCI DSS, ICO/GDPR); do not attribute practices to companies beyond those.
- When a course or teacher rule differs from the textbook rule, the course rule wins for that user. Note the difference once.
