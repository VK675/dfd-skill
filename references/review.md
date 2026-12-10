# Reviewing an existing DFD

Used from SKILL.md, Review mode. The first step depends on what the user brings; the checks and the report are the same for all of it.

## Where the model comes from

- **.drawio file:** `python3 scripts/dfd.py import file.drawio [level1.drawio ...] --check -o model.json`. The import notes catch drawing problems the rules cannot: arrows not attached to shapes, labels that are loose text boxes instead of arrow labels, two-headed arrows, flowchart diamonds, unnumbered processes. A page with only text is skipped and named in a note; a swimlane is read as a trust boundary, with a note to remove it if it only groups; a drawing that is not UTF-8 is not read, and the message advises saving it as UTF-8. Shapes are classified by style (ellipse/rounded = process, partialRectangle/cylinder = store, other boxes = entity): confirm the classification with the user if the notation is unusual. Threat Dragon and TMT files are not imported; the diagram has to be exported by hand (`references/intake.md`, E5).
- **Image or PDF:** read it, transcribe into the model JSON yourself (say what you read), then run `check`.
- **Text/table description:** same, transcribe then check.
- A .drawio written by `dfd.py` itself has no drawing notes by construction: judge only content.

## Checks once the model exists

- `dfd.py check model.json`, then the human pass (`references/rules.md` H-checks) and the walkthrough questions (`references/questions.md` §Validation).
- If the brief or the interviews give cases, write them as `"stories"` and run `dfd.py stories`. For an output whose content looks wrong, `dfd.py lineage` shows where each field would have to come from.
- **Brief coverage:** list the events, outputs and nouns the brief or the interviews mention and tick each one against the diagram; then the reverse: every flow and process should trace back to a source line. Missing items are gaps; untraceable ones are scope creep (ask, do not delete).
- **Comparing versions**, or a student's model with a reference answer: `dfd.py diff old.json new.json` (matches by names, so ids may differ).

## Many files (teacher)

`python3 scripts/dfd.py grade *.drawio -o reports/ --rules course.json [--reference teacher.json]` writes one report per student (top problems first, then the rest, then drawing notes) and `_class.md` with the most common problems. Read a few reports before sending: the checker's limits (section H of rules.md) still apply.

## The report

- Most serious first. The three main problems say *where*, *why it is wrong* (the reason, not just the rule) and a *hint*: a question, or the fix when it is a one-line fact. Other checklist items get a hint in the same form when their fix is not a one-line fact.
- Point to the user's own sources (interview answers, brief) when a flow or entity contradicts them; quote them in their original language.
- In coach mode use the coach reply format in SKILL.md instead.
- Spelling and accents: one summary line at most. Content first.
- Optional fresh eyes: the `dfd-critic` agent, for a final review before submission or a design review. It starts cold and costs tokens: say why before spawning it.
