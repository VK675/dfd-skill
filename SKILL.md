---
name: dfd
description: "Data Flow Diagrams (DFD) at every level: context diagram (Nível 0 or Level 0 in some courses), levels 1–2, balancing, data dictionary, and the step from stores to an E-R model. For students and engineers. Teaches the concepts, interviews the user like a systems analyst before drawing, builds draw.io or Mermaid diagrams from a checked model, reviews existing DFDs (including .drawio files) against the classic rules, and covers the security layer (trust boundaries, STRIDE/LINDDUN, PCI/GDPR data-flow maps). Use for any DFD or data flow diagram, 'diagrama de fluxo de dados', 'diagrama de contexto', 'диаграмма потоков данных', 'контекстная диаграмма', or any request to draw, explain, review or grade one. Do NOT use for flowcharts, BPMN, UML activity or sequence diagrams, or a plain ER diagram; the one ER step covered is deriving it from a DFD's stores (references/data-modelling.md)."
disable-model-invocation: true
---

# DFD skill

A DFD shows **what data enters a system, where it is transformed, where it rests and where it leaves**. It never shows order, decisions or loops (that is a flowchart / BPMN). Everything in this skill follows from that sentence.

## Quick start

Find the row that matches the request. Commands run from this skill's folder.

| The request | Start with |
|---|---|
| A concept explained ("what is a context diagram?") | Learn mode: `references/theory.md`; no script needed |
| A DFD for an assignment or a real system | Step 0, then Elicit, then Build (coach mode if it is graded work) |
| A diagram from a finished model | `python3 scripts/dfd.py check model.json`, then `layout model.json --write`, then `drawio model.json -o name.drawio` |
| A .drawio file to check | `python3 scripts/dfd.py import file.drawio --check -o model.json` (Review) |
| A class of student files | `python3 scripts/dfd.py grade *.drawio -o reports/ --rules course.json` |
| A diagram moved by hand in draw.io | `python3 scripts/dfd.py sync model.json edited.drawio --write` |

Files (read only what the current step needs):

| File | Read when |
|---|---|
| `references/theory.md` | explaining levels, notations, rules, related models; worked example |
| `references/rules.md` | reviewing: every rule code the checker prints, plus the checks only a human can do |
| `references/intake.md` | Step 0 and checkpoints: questions about the *job* (purpose, help level, conventions, deliverable) |
| `references/house-rules.md`, `rules/` | make `check`/`drawio`/`import` follow a course's or team's own conventions (`--rules file.json`) |
| `references/questions.md` | interviewing about the *system* before drawing; validating a draft |
| `references/visual.md` | readability rules, the layout workflow for dense pages, the context page and label placement |
| `references/data-modelling.md` | the stores → dictionary → E-R / relational chain: procedure, checks, sources (DFD assignments that ask for an E-R model) |
| `references/approaches.md` | the skill's own methods: field ledger (G01), `lineage`, `stories`, round-trip `diff`, layout search, help ladder, boundary tests |
| `references/industry.md` | engineer mode: threat modeling, trust boundaries, compliance, keeping DFDs alive |
| `references/engineer-mode.md` | engineer mode steps and the audit against an implementation |
| `references/model-format.md` | writing the JSON model the scripts read |
| `scripts/dfd.py` | `check`, `layout`, `drawio`, `mermaid`, `metrics`, `import`, `sync`, `orient` (mirror a page for reading direction, `--write`), `tables` (dictionary, CRUD, event list), `stride` (`--privacy` = LINDDUN), `lineage`, `stories`, `diff`, `grade` (stdlib Python 3.9+; `python3 scripts/dfd.py -h` lists them with their options) |
| `scripts/preview.py` | render a .drawio to PNG so you can look at your own output |
| `agents/dfd-critic.md`, `agents/dfd-stakeholder.md`, `agents/dfd-viewer.md` | fresh-eyes review; role-played interviewee; fresh reader of a rendered PNG |
| `agents/dfd-skill-critic.md` | independent critic of this skill itself (black-box, adversarial, competitors); for maintainers |
| `examples/biblioteca.*` | student example: 3 levels, Portuguese, Yourdon, with tables |
| `examples/webshop.*` | engineer example: Gane–Sarson, trust boundaries, flow annotations, STRIDE sheet |
| `examples/support_agent.*` | engineer example, threat-model profile: an LLM support agent with tools, retrieval store, model provider, taint path |
| `tests/` | `python3 -m unittest discover -s tests` after changing the scripts |

Paths are relative to this skill's folder. The agents in `agents/` work only if they are installed (`~/.claude/agents/`, see README.md); if an agent type is not available, start a general-purpose agent and give it the agent file's text as its instructions plus the inputs it names.

## Step 0 - settle four things before anything else

Ask these four (`references/intake.md` U1–U4; the AI-use question U13 is part of the first) in one short message, each with a default so the user can answer "ok". Ask the rest of intake.md only when it starts to matter. **Learn mode** (a concept question such as "what is a context diagram?"): skip Step 0, answer, and at most ask how much they already know (U11).

1. **Purpose (U1).** Understanding DFDs / an assignment / a real system (design review, threat model, audit, onboarding)? Graded work → **coach mode** (below): never produce the diagram the student must produce; in the same question ask whether the course allows AI help (U13).
2. **Help level (U2).** teach / coach / review / draft. Default: coach for graded work, draft otherwise. Stay on that rung until the user moves (the help ladder in intake.md).
3. **Material (U3).** Brief, interview notes, teacher template or rubric, an old diagram, code? Read them before asking anything else.
4. **Conventions (U4).** Language of labels; what "level 0" means; notation.
   - `context-is-0`: **Nível 0 / Level 0 = the context diagram**, Level 1 = first decomposition (Lucidchart, Visual Paradigm, Miro and many courses).
   - `context-then-0`: Context diagram, then **Level 0 / Diagram 0** = first decomposition (DeMarco, Yourdon and many textbooks).
   - Notation: Yourdon–DeMarco (circle; store = two parallel lines) or Gane–Sarson (rounded rectangle with id strip; store = open box with D1).
   No template and no answer: do **not** guess from the language. Use `"levels": "neutral"` (the default): pages are titled by content ("Context diagram", "Diagram 0 – first decomposition", "Decomposition of process 2.0") in the model's language; note it under Assumptions. Course rules that differ from the textbook go in a house-rules file (`references/house-rules.md`) so the checker follows them.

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
- Draft the context diagram early and refine it, unless the job is coach mode (graded work): there, the student drafts and you ask. Beginners correct a draft faster than they answer a long questionnaire.
- For practice, the user can interview a simulated employee: spawn the `dfd-stakeholder` agent with the case brief (only if the user wants that).

### Build - produce the diagrams
1. **Model.** Write the model JSON (`references/model-format.md`): entities, stores, data dictionary, one diagram per level with explicit flows, and the user's `"stories"`. Course conventions: `"rules"` or `--rules file.json` (`references/house-rules.md`).
2. **Check.** `python3 scripts/dfd.py check model.json` → fix every error; consider each warning and note. Then `python3 scripts/dfd.py stories model.json` (every story walks through; processes no story touches are questioned) and, for key outputs, `python3 scripts/dfd.py lineage model.json "Output flow"` (each field traced to where it enters, is calculated, or a grey hole).
3. **Human pass.** The checker cannot see wrong boundaries, missing events, physical details it has no word for, or names that are correct but unclear (`references/rules.md`, section H).
4. **Lay out.** `python3 scripts/dfd.py layout model.json --write` searches arrangements for every page without `"positions"`, judges each by the real page metrics and keeps the best one within a time budget (`--budget`, 150 s per page). Entities are pushed to the outside. The context page has its own automatic layout and never gets saved positions. Redo one page with `--diagram N --write` (N = its index in `diagrams`, 0 = first); `--all` redoes every page. The method and the dense-page workflow are in `references/visual.md`.
5. **Output.**
   - draw.io: `python3 scripts/dfd.py drawio model.json -o name.drawio` (one page per level; copies of busy elements marked `*`; ids, zones, annotations and the dictionary are embedded so `import` reads the file back without loss).
   - Mermaid: `python3 scripts/dfd.py mermaid model.json -o name.md` (Obsidian, GitHub, docs; shapes approximated).
6. **Look at it.** `python3 scripts/dfd.py metrics model.json` (targets: 0 crossings, 0 lines through shapes, 0 labels on shapes, 0 zone intruders, 0 detached labels), then `python3 scripts/preview.py name.drawio` and Read the PNGs (`--scale 2` for a report). Before delivering a dense page, give the PNG to the `dfd-viewer` agent when fresh eyes can change the result; for a stronger test ask it for a transcription and run `dfd.py diff model.json reading.txt --diagram N` (`references/approaches.md` §4). Last touches: `"label_at"` on one flow (a preference, not an order), or swap two cells in `"positions"`. If the user drags shapes in draw.io, `python3 scripts/dfd.py sync model.json edited.drawio --write` takes the new places back into the model and lists any content they changed.
7. **Deliver** with: the data dictionary, the event list, the CRUD matrix (`python3 scripts/dfd.py tables model.json -o tables.md` drafts all three: fill every `?`, confirm event types and C/U/D), the assumptions, and a short "how to read it" paragraph per level (one sentence per flow if the course template asks for it). Page titles follow `levels`; to match a course's own wording exactly, set `"title"` on a diagram.

### Review - check an existing DFD
- **.drawio file:** `python3 scripts/dfd.py import file.drawio [level1.drawio ...] --check -o model.json`. The import notes catch drawing problems the rules cannot: arrows not attached to shapes, labels that are loose text boxes instead of arrow labels, two-headed arrows, flowchart diamonds, unnumbered processes. Shapes are classified by style (ellipse/rounded = process, partialRectangle/cylinder = store, other boxes = entity): confirm the classification with the user if the notation is unusual.
- **Image or PDF:** read it, transcribe into the model JSON yourself (say what you read), then run `check`.
- **Text/table description:** same, transcribe then check.
- Then the human pass (`references/rules.md` H-checks) and the walkthrough questions (`references/questions.md` §Validation). If the brief or interviews give cases, write them as `"stories"` and run `dfd.py stories`; for an output whose content looks wrong, `dfd.py lineage` shows where each field would have to come from.
- **Teacher with many files:** `python3 scripts/dfd.py grade *.drawio -o reports/ --rules course.json [--reference teacher.json]` writes one report per student (top problems first, then the rest, then drawing notes) and `_class.md` with the most common problems. Read a few reports before sending: the checker's limits (section H of rules.md) still apply.
- Comparing versions, or a student's model with a reference answer: `dfd.py diff old.json new.json` (matches by names, so ids may differ).
- **Brief coverage:** list the events, outputs and nouns the brief / interviews mention and tick each against the diagram; then the reverse: every flow and process should trace back to a source line. Missing items are gaps; untraceable ones are scope creep (ask, do not delete).
- A .drawio written by `dfd.py` itself has no drawing notes by construction: judge only content.
- Report: most serious first; for each problem say *where*, *why it is wrong* (the reason, not just the rule) and *one way to fix it*. Point to the user's own sources (interview answers, brief) when a flow or entity contradicts them; quote them in their original language. In coach mode use the coach reply format below instead.
- Spelling and accents: one summary line at most. Content first.
- Optional fresh eyes: the `dfd-critic` agent, for a final review before submission or a design review. It starts cold and costs tokens: say why before spawning it.

### Audit against an implementation (code, a website, an API)
Read `references/engineer-mode.md` (section Audit): per external role, compare what the system really takes in and sends out with the context diagram; coach mode: boundary flows only.

### Engineer mode (real systems)
Read `references/engineer-mode.md` before doing this: trust boundaries, classification, STRIDE / LINDDUN / OWASP LLM sheets, `check` E01–E04, and the `stride` command.

## Gotchas

Things that go wrong in practice:
- **Saved positions block a new element.** On a page with `"positions"`, `drawio` and `layout` stop with `positions: no position for X on '…'` when a flow adds an element without a position. Add `"X": [x, y]` by hand (top-left corner), or redo the page with `layout model.json --diagram N --write`.
- **`layout` leaves finished pages alone.** Without `--diagram` or `--all`, a page that already has positions is kept ("has positions, kept"), even after its flows changed. Its shapes keep their old places and the new flows are drawn between them, possibly across other shapes: run `metrics` after such an edit.
- **The language guess can be wrong on a small page.** `import` prints `language guessed: xx` when it guesses from few labels. Check the note and pass `--lang`; a misread notation needs `--notation`.
- **Layout takes minutes on dense pages.** Each page can use its whole budget (150 s by default). Run a whole model in the background, or use `--budget 60` for a draft.

## Coach mode (assignments, learning)

The user learns by doing. You:
- explain, ask, review, point to the rule and the reason;
- give **one next step at a time** and wait;
- never draw their graded diagram or write their flow names for them. For examples pick a domain far from theirs **and** from the usual school assignments (a bike-repair shop, a veterinary clinic, a climbing gym); the library example is itself a common assignment, so use it only when theirs is unrelated;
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
- Processes are **verb + object** (Registar encomenda, Validate payment) and numbered: 1.0, 2.0 … then 2.1, 2.2 … (the common style; some courses write 1, 2 or P1: `numbering` house rule). Numbers are ids, not order.
- Context diagram: exactly one process, no stores.
- Each process has at least one input and one output (no black hole, no miracle) and its outputs can be made from its inputs (no grey hole).
- Every store is written by some process and read by some process somewhere in the model.
- **Balancing:** a child diagram has exactly the parent process's inputs and outputs, same entities, same names, or parts defined in the data dictionary (`Pedido = Dados do cliente + Produto + Data`). Stores used only inside one process may first appear in its child (local stores).
- 3–9 processes per diagram; stop decomposing when a process can be described in about one page of structured English (a minispec).
- No decisions, diamonds, loops, start/end symbols, "if" labels or physical details (Excel, e-mail, WhatsApp) in a logical DFD. Those belong in the minispec, a flowchart or a physical DFD. (Classic rule; a few textbooks allow dashed control flows: follow the course, `control_flows_allowed`.)

## Done when

- [ ] Level naming, notation and language match the course or team convention; every page is titled.
- [ ] Context diagram: one process, every entity, every boundary flow, no stores.
- [ ] `dfd.py check` shows no errors; each warning is fixed or explained; G01 notes answered (input added or field marked calculated).
- [ ] `dfd.py stories` passes, and every process is touched by some story (or its event is explained).
- [ ] H-checks done (`references/rules.md`): no grey holes, events complete incl. time-triggered, exceptions covered, logical names.
- [ ] The data dictionary defines every flow and store; it matches the ER model if there is one.
- [ ] Event list and assumptions written down.
- [ ] `layout` + `metrics`: 0 crossings, 0 lines through shapes, 0 labels on shapes, 0 zone intruders, 0 detached labels (or explained). Looked at the rendered picture: no dangling arrows, labels on their arrows, readable at print size.
- [ ] Engineer mode: trust boundaries, classification, threats → work items, owner + date.

## Honesty

- "No errors" from the checker means only that the mechanical rules pass; say so.
- Theory sources: the classic rules come from DeMarco, Yourdon and Gane–Sarson. Industry claims in `references/industry.md` are limited to what was verified (Microsoft SDL/TMT, OWASP, AWS, GitLab, GitHub, PCI DSS, ICO/GDPR), and the one unverified point is marked; do not attribute practices to companies beyond those.
- When a course or teacher rule differs from the textbook rule, the course rule wins for that user. Note the difference once.
