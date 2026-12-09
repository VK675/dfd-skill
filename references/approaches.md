# Own approaches

Methods this skill adds on top of the textbook rules (DeMarco, Yourdon, Gane–Sarson) and the industry practice in `industry.md`. Each one exists because a known DFD failure slips past the classic checks. Tags: [RUN] a `dfd.py` command does it; [ASK] a way of questioning; [SYN] our own synthesis, not from a source.

## 1. Field ledger: grey holes by bookkeeping [RUN `check` → G01] [SYN]
**Problem.** The classic rules catch black holes (no output) and miracles (no input) mechanically, but the most common real error, the *grey hole* (an output that cannot be built from the inputs), is left to the reader's eye.
**Method.** Treat the data dictionary as a ledger. Every elementary field that leaves a process must arrive through an input (a flow or a store it reads) or be *made* there (`"* calculated ... *"`). A field with neither is a grey hole.
**Why it is safe.** It only runs where the dictionary defines all inputs and the output, so an incomplete dictionary never produces false alarms; it is an info note phrased as a question. The price is false negatives: with no dictionary, or with parts of it missing, a grey hole goes unreported, so the human pass (H-checks) stays necessary.
**Use.** After the dictionary is drafted. In coach mode, translate G01 into a question: "where does the *Título* on the receipt come from?"

## 2. Field lineage: follow one field to where it enters [RUN `lineage model.json "Flow" [--field F]`] [SYN]
**Problem.** Readers (and auditors: GDPR art. 30, PCI DSS 1.2.4 ask "where does this data come from and go to?") trace paths by eye; on a multi-level model that means flipping pages.
**Method.** Flatten all levels into one graph of leaf processes, then walk backwards from an output, field by field, through processes and stores (store → whoever writes it), until each field *enters from* an external entity, is *calculated in* a process, or hits a *GREY HOLE*. Paths through flows the dictionary does not define are followed but marked uncertain, and dropped if a certain path exists.
**Use.** Review ("is the price on the invoice really from the product catalogue?"), engineer mode (where does PII enter, which stores does it rest in), and teaching: show the lineage of one field of the *library example*, never of the student's own case.

## 3. Story replay: real cases must walk through the diagram [RUN `stories`] [ASK]
**Problem.** A diagram can pass every rule and still fail to support a real case end to end (the classic walkthrough, done by hand rarely).
**Method.** During elicitation collect 3–6 **stories** in the user's words: one per main event, at least one exception and one time-triggered case ("the reader returns a book someone reserved"). Write each as the list of flow names the case travels through (`"stories"` in the model). `stories` checks that each step leaves where the story is (the process it reached, a store it wrote, or the same process on another level), accepts a store read into the current process as a side input, and treats a step starting at another external entity as an outside step (a note, not a failure). It lists the processes no story passes through. Stories may use flow names of any level.
**Why.** Stories are how users remember their work (interview research in `research/04-elicitation.md`); events are how analysts structure it. Replaying one through the other catches both missing flows and processes nobody needs.
**Use.** Ask for the stories in the elicitation (`questions.md` C, H); replay after each draft. A FAIL names the exact break.

## 4. Round-trip readability test [RUN `diff`] [SYN]
**Problem.** "Is it readable?" is usually judged by the author, who already knows the answer.
**Method.** Give only the PNG to a fresh reader (`dfd-viewer`, or a classmate) and ask them to transcribe every element and flow. Write the transcription as a model and `diff` it against the source: `flow_recall` is the share of flows a stranger could read; each missing or wrong flow points to the spot on the picture that failed (a label attached to the wrong arrow, an arrow hidden behind a shape).
**Use.** Before handing in or publishing a dense page. Target: recall 1.0 **and** no flows the reader marked uncertain: in the first trial (dense clinic page, 36 flows) a fresh reader got 36/36 right but hesitated on 3, all of them long parallel diagonal pairs, which is why `arrange` now weights parallel pairs by their count. `diff` also compares two versions of a model (what changed since the last review) and a student's model against a teacher's reference (by names, ids may differ).

## 5. Search, don't hand-place: layout judged by real metrics [RUN `layout`] [SYN]
**Problem.** Auto-layout tools optimise their own internal score; hand layouts depend on the author's patience. Both drift from what readers need (crossings first, `visual.md`).
**Method.** Run many grid layouts in parallel (seeds × copies of the busiest entities/stores), draw each exactly as the final file will be drawn, measure it with the same metrics the reader study ranks, and keep the best. Copies are only kept if they buy fewer crossings; trust zones must stay free of foreign elements.
**Result so far.** Three domains, three languages: library 4 → 0 crossings, web shop 2 lines through shapes → 0 with clean zones, dense clinic 16 crossings / 6 lines through shapes → 0 / 0. The context page uses its own method: one angular slot on the system's outline per flow, ordered by entity, bundle ends spread on the entity's face in the same order, so bundles never cross.

## 5b. Lossless draw.io round trip [RUN `drawio` / `import` / `sync`] [SYN]
**Problem.** Generators write draw.io files that cannot be read back; reviewers read drawings that lost the model. Once the user drags a shape, the two drift apart.
**Method.** Every shape carries its model id (`dfdId`), zones are marked, flow annotations live in style keys, and a hidden cell holds the dictionary, stories and rules. `import` of such a file rebuilds the model exactly; `sync` copies moved shapes back into `positions` and lists content the user changed by hand.

## 5c. House rules as data [RUN `--rules`] [SYN]
"The course rule wins" is only true if the tools obey it. A small JSON file (stores on the context diagram, named store flows, numbering style, process limit, per-code severity) is shared by a class or team and read by `check`, `drawio`, `import` and `grade` (`house-rules.md`).

## 5d. Annotations that produce threats [RUN `check` E01–E03, `stride`] [SYN]
In the pilot of a 2024 registered report (41 MSc students, arXiv 2408.07537; the authors say it still needs validation), having a DFD did not improve threat validation. So the worksheet does not stop at STRIDE letters: from each crossing flow's annotations it proposes concrete candidates (plaintext → disclosure, no auth from an entity → spoofing, untrusted input → tampering at the entry process, classified data leaving → minimisation), and stores inherit the data classes written into them. The analyst confirms or drops each one.

## 5e. Teacher mode [RUN `grade`]
30 submissions, one command: per-student report in the coach order (most important first, then the rest, then drawing notes), a class histogram of the most common problems, and optional comparison with the teacher's own model by names. The mutation set in `tests/fixtures/mutations` doubles as a source of "spot the error" drills in a domain no student uses.

## 6. The help ladder [ASK] (`intake.md`)
**Problem.** "Help me with my DFD" means anything from "explain" to "draw it", and the wrong level either does a student's graded work or leaves an engineer without a deliverable.
**Method.** Ask once: teach / coach / review / draft. Stay on that rung until the user moves; say so when a request would skip rungs on graded work.

## 7. Two-way traceability: brief ⇄ diagram [ASK] (SKILL.md Review)
Every noun/event in the brief must land on the diagram (or be declared out of scope), and every flow on the diagram must trace back to a line of the brief or an interview. The first catches gaps, the second catches invented scope. Quote the source line in the user's language.

## 8. "Who would notice?" boundary test [ASK] [SYN]
For a candidate external entity: *if the system stopped tomorrow, would this person or system notice missing information from it?* Yes → it exchanges data with the system: an entity with flows. Only through a colleague → it is not directly connected (drop it, or the colleague is the entity). For a candidate process run by a person: *does the system do this work, or only receive its result?* Only the result → the person is an entity sending that result.

## 9. Ask for the paper, not the process [ASK]
Before any "how does it work?", ask for real artefacts: the receipt, the order form, the WhatsApp message, the spreadsheet, the monthly report. Each artefact is an output or a store with its fields already written down: the dictionary drafts itself, and grey holes show up as fields nobody can source (method 1). Engineers: the OpenAPI spec, the database schema, the IaC.

## 10. Mutation-tested checker [RUN `tests/`]
Every rule the checker claims has a test that breaks a valid model in exactly that way and expects the code, plus clean models (four domains, Portuguese, English, Russian, a flat threat model) that must stay silent. The 40 mutations in `tests/fixtures/mutations` were written by the independent critic (`agents/dfd-skill-critic.md`), not by the rule author, so the tests do not only check what the author thought of.

## What these do not do
- They do not decide the boundary, the events or the names for the user: those come from people (`questions.md`).
- G01 and `lineage` are only as good as the dictionary; with no dictionary they stay silent rather than guess.
- `layout` optimises a grid drawing; a human may still prefer another arrangement for meaning (e.g. the customer on the left). Dragging shapes in draw.io is fine.
