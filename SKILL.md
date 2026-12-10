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
| A model that must pass in a script or a build | `python3 scripts/dfd.py check model.json --strict` (exit 1 on warnings too; notes never fail) |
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
| `references/questions.md` | interviewing about the *system* before drawing (question bank, interview method, validating a draft) |
| `references/review.md` | reviewing an existing DFD: where the model comes from (.drawio, image, text), teacher grading, comparing versions, brief coverage, the report |
| `references/visual.md` | readability rules, the layout workflow for dense pages, the context page and label placement |
| `references/data-modelling.md` | the stores → dictionary → E-R / relational chain: procedure, checks, sources (DFD assignments that ask for an E-R model) |
| `references/approaches.md` | the skill's own methods: field ledger (G01), `lineage`, `stories`, round-trip `diff`, layout search, help ladder, boundary tests |
| `references/industry.md` | engineer mode: threat modeling, trust boundaries, compliance, keeping DFDs alive |
| `references/engineer-mode.md` | engineer mode steps and the audit against an implementation |
| `references/model-format.md` | writing the JSON model the scripts read |
| `scripts/dfd.py` | `check`, `layout`, `drawio`, `mermaid`, `metrics`, `import`, `sync`, `orient` (mirror a page for reading direction, `--write`), `tables` (dictionary, CRUD, event list), `stride` (`--privacy` = LINDDUN), `lineage`, `stories`, `diff`, `grade` (stdlib Python 3.9+; `python3 scripts/dfd.py -h` lists them with their options) |
| `scripts/preview.py` | render each page of a .drawio to PNG: `-o DIR` writes `DIR/page1.png`, `DIR/page2.png` and so on (`.html` if no browser or draw.io CLI) |
| `agents/dfd-critic.md`, `agents/dfd-stakeholder.md`, `agents/dfd-viewer.md` | fresh-eyes review; role-played interviewee; fresh reader of a rendered PNG |
| `agents/dfd-skill-critic.md` | independent critic of this skill itself (black-box, adversarial, competitors); for maintainers |
| `examples/biblioteca.*` | student example: 3 levels, Portuguese, Yourdon, with tables |
| `examples/webshop.*` | engineer example: Gane–Sarson, trust boundaries, flow annotations, STRIDE sheet |
| `examples/support_agent.*` | engineer example, threat-model profile: an LLM support agent with tools, retrieval store, model provider, taint path |
| `tests/` | `python3 -m unittest discover -s tests` after changing the scripts |
| `evals/` | behaviour test cases (prompt, case, grader statements); a graded run is billed and uses subagents or Claude Code, so offer it, do not start it |

Paths are relative to this skill's folder. The agents in `agents/` need installing (`~/.claude/agents/`, see README.md); otherwise give a general-purpose agent the agent file's text as its instructions, plus the inputs it names.

## Step 0 - settle four things before anything else

Ask these four (`references/intake.md` U1–U4; the AI-use question U13 is part of the first) in one short message, each with a default so the user can answer "ok". Ask the rest of intake.md only when it starts to matter. For a vague request (Elicit), ask only the purpose (U1) and the first data block (who sends information in, what data moves, what is kept); items 2–4 are stated with their defaults and asked later, when they matter. **Learn mode** (a concept question such as "what is a context diagram?"): skip Step 0, answer, and at most ask how much they already know (U11).

1. **Purpose (U1).** Understanding DFDs / an assignment / a real system (design review, threat model, audit, onboarding)? Graded work → **coach mode** (below): never produce the diagram the student must produce; in the same question ask whether the course allows AI help (U13).
2. **Help level (U2).** teach / coach / review / draft. Default: coach for graded work, draft otherwise. Stay on that rung until the user moves (the help ladder in intake.md). A vague request ("não sei por onde começar") goes to Elicit first, whatever the default: no diagram before the first block of answers.
3. **Material (U3).** Brief, interview notes, teacher template or rubric, an old diagram, code? Read them before asking anything else.
4. **Conventions (U4).** Language of labels; what "level 0" means; notation.
   - `context-is-0`: **Nível 0 / Level 0 = the context diagram**, Level 1 = first decomposition (Lucidchart and Miro, Portuguese pages).
   - `context-then-0`: Context diagram, then **Level 0 / Diagram 0** = first decomposition (DeMarco and Yourdon, from textbook knowledge, not re-checked online).
   - Notation: Yourdon–DeMarco (circle; store = two parallel lines) or Gane–Sarson (rounded rectangle with id strip; store = open box with D1).
   No template and no answer: do **not** guess from the language. Use `"levels": "neutral"` (the default): pages are titled by content ("Context diagram", "Diagram 0 – first decomposition", "Decomposition of process 2.0") in the model's language; note it under Assumptions. Course rules that differ from the textbook go in a house-rules file (`references/house-rules.md`).

Skip any question the conversation, the brief or an existing diagram already answers; read a brief first and ask only about gaps.

**Cannot ask (headless, batch, agent run):** do not stop. Under **Assumptions** in the deliverable, write each question you would have asked as `question → default chosen`, the four Step 0 questions first. No open gap without a default: choose one and mark it as a default. Then continue.

**Sources disagree** (the course's sample answers vs the student's own interviews, brief vs teacher template): the student's own interviews describe *their* company and win for content; the teacher's template wins for format and conventions. Anything still contradictory: mark it "unclear: ask the teacher/client", never decide it silently.

## Modes

### Learn - explain a concept
Use `references/theory.md`. Explain with one small example from the user's own domain, then ask 1–2 check questions ("why can't the Orders store appear on the context diagram?"). One idea per message for beginners. Common confusions to clear early: DFD vs flowchart; external entity vs store (a person *outside* who sends/receives data vs data the system *remembers*); an employee can be an external entity if the system does not do their work for them. When the question uses "Nível 0" or "Level 0", make the first check question ask which convention the course uses (Step 0, item 4): the two meanings differ, so the answer depends on it.

### Elicit - interview before drawing
Use `references/questions.md`. Order: boundary → entities → events (including time-triggered ones) → outputs → stores → data contents → exceptions → (engineer mode) security.
- A vague request, or no material at all, means Elicit before any diagram, even when the help level is draft: the first reply asks, it does not draw, and restates in one line what the user has said so far, asking whether that is right.
- The first message asks the purpose (U1) as a question with its default, even when the request already suggests the answer; never state it as a fact (no "trabalho real").
- Three to five questions per message, never more, in plain words ("who sends you information?", never "list the external entities"). The first block asks who sends information in, what data moves, and what the company keeps (stores); logistics (who drives, which vehicle) only when it changes the data; the rest waits for the next message. Ask about **data**, not screens and not step order. After each block, restate the model in a short table and ask "did I get this right?".
- When the user does not know (fictional company), offer 2–3 realistic options labelled as examples and record the choice in an **Assumptions** list.
- Collect 3–6 **stories** in the user's words: one per main event, at least one exception and one time-triggered case. They become `"stories"` and are replayed against every draft (`dfd.py stories`). Build the **event list** (event | external or temporal | trigger data | response = process | outputs | stores).
- The method details (artefacts first, time-triggered events, business rules, drafting early, the simulated stakeholder) are in `references/questions.md`, section Interview method.

### Build - produce the diagrams
1. **Model.** Write the model JSON (`references/model-format.md`): entities, stores, data dictionary, one diagram per level with explicit flows, and the user's `"stories"`. Course conventions: `"rules"` or `--rules file.json` (`references/house-rules.md`).
2. **Check.** `python3 scripts/dfd.py check model.json` → fix every error; consider each warning and note. Then `python3 scripts/dfd.py stories model.json` (every story walks through; processes no story touches are questioned) and, for key outputs, `python3 scripts/dfd.py lineage model.json "Output flow"` (each field traced to where it enters, is calculated, or a grey hole).
3. **Human pass.** The checker cannot see wrong boundaries, missing events, physical details it has no word for, or names that are correct but unclear (`references/rules.md`, section H).
4. **Lay out.** `python3 scripts/dfd.py layout model.json --write` searches arrangements for every page without `"positions"`, judges each by the real page metrics and keeps the best one within a time budget (`--budget`, 150 s per page). Entities are pushed to the outside. The context page has its own automatic layout and never gets saved positions. Redo one page with `--diagram N --write` (N = its index in `diagrams`, 0 = first); `--all` redoes every page. For a page the user has edited by hand, `--diagram N --refine --write` polishes its saved positions by single-element moves and keeps a move only if the page ranking gets better.
5. **Output.**
   - draw.io: `python3 scripts/dfd.py drawio model.json -o name.drawio` (one page per level; copies of busy elements marked `*`; ids, zones, annotations and the dictionary are embedded so `import` reads the file back without loss).
   - Mermaid: `python3 scripts/dfd.py mermaid model.json -o name.md` (Obsidian, GitHub, docs; shapes approximated).
6. **Look at it.** `python3 scripts/dfd.py metrics model.json` (targets: 0 crossings, 0 lines through shapes, 0 labels on shapes, 0 zone intruders, 0 detached labels), then `python3 scripts/preview.py name.drawio` and Read the PNGs (`--scale 2` for a report). Before delivering a dense page, give the PNG to the `dfd-viewer` agent when fresh eyes can change the result; for a stronger test ask it for a transcription and run `dfd.py diff model.json reading.txt --diagram N` (`references/approaches.md` §4). Last touches: `"label_at"` on one flow (a preference, not an order), or swap two cells in `"positions"`. If the user drags shapes in draw.io, `python3 scripts/dfd.py sync model.json edited.drawio --write` takes the new places back into the model and lists any content they changed.
7. **Deliver** with: the data dictionary, the event list, the CRUD matrix (`python3 scripts/dfd.py tables model.json -o tables.md` drafts all three: fill every `?`, confirm event types and C/U/D), the assumptions, and a short "how to read it" paragraph per level (one sentence per flow if the course template asks for it). Page titles follow `levels`; to match a course's own wording exactly, set `"title"` on a diagram.

### Review - check an existing DFD
Follow `references/review.md`. A .drawio goes through `dfd.py import file.drawio --check -o model.json` (the import notes catch drawing problems the rules cannot); an image or a text description is transcribed into the model first, saying what you read. Then `check`, the human pass, the brief coverage and the report: most serious problem first, each with *where*, *why it is wrong* and *one way to fix it*. In coach mode use the coach reply format below instead.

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
- never draw their graded diagram or write their flow names for them. For examples pick a domain far from theirs and from usual school assignments (a bike-repair shop, a veterinary clinic); the library example is a common assignment, so use it only when theirs is unrelated;
- may run `dfd.py import --check` on their file and translate the findings into plain hints ("look at the arrow from Gerente: is anything attached at its end?").

An explicit request ("draw it for me, with the JSON") does not change this: say once that the graded diagram is their own work and that you will not write it, then offer the steps below. If they say the work is not graded, ask the purpose and help-level questions again (Step 0, U1 and U2) and follow their answer.

**Coach reply format** (resolves "report everything" vs "one step at a time"):
1. One line: overall state (what already works, so they keep it).
2. The **3 most important** problems in full: where → why it matters, in plain words (their own interview line helps; a rule code may follow once in brackets) → a hint as a *question* ("where does the price on the Fatura come from?"). Never the corrected name, arrow or diagram.
3. The rest as a short checklist (one line each, no fixes), so nothing is hidden.
4. **One** next step to do now. Wait for them before going further.
Naming the arrow that is wrong is fine; naming what it should be is not.

**First reply to a request for the graded diagram** (no drawing yet): (1) one or two sentences: it is their graded work, and you help by asking questions and reviewing their own drawing; (2) the two questions that matter now, in plain words: does the course allow AI help (U13), and which help level they want; (3) one next step for them, then wait. No model, no diagram, no checklist.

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
- [ ] `dfd.py check` shows no errors; each warning is fixed or explained; G01 notes answered (input added, or the field really is computed from the model's other fields or flows).
- [ ] `dfd.py stories` passes (no stories: skip), and every process is touched by some story (or its event is explained).
- [ ] H-checks done (`references/rules.md`): no grey holes, events complete incl. time-triggered, exceptions covered, logical names.
- [ ] The data dictionary defines every flow and store; it matches the ER model if there is one.
- [ ] Event list and assumptions written down.
- [ ] `layout` + `metrics`: 0 crossings, 0 lines through shapes, 0 labels on shapes, 0 zone intruders, 0 detached labels (or explained). Looked at the rendered picture: no dangling arrows, labels on their arrows, readable at print size.
- [ ] Engineer mode: trust boundaries, classification, threats → work items, owner + date.

## Honesty

- "No errors" from the checker means only that the mechanical rules pass; say so.
- Theory sources: the classic rules come from DeMarco, Yourdon and Gane–Sarson. Industry claims in `references/industry.md` come from sources read, except points it marks "not verified"; do not attribute practices to companies beyond those listed there.
- When a course or teacher rule differs from the textbook rule, the course rule wins for that user. Note the difference once.
