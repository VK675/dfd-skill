# House rules: make the checker follow your course or team

Textbooks disagree on details and every course picks its own. SKILL.md says the course rule wins; this file makes the tools obey it. Put the rules in the model (`"rules": {...}`) or in a separate file that a whole class shares, and pass it with `--rules file.json` to `check`, `drawio`, `mermaid`, `tables`, `stride`, `metrics`, `lineage` and `import`. A file's `lang`, `levels` and `notation` fill in the model's when the model has none.

| Key | Default | Meaning |
|---|---|---|
| `stores_on_context` | false | Some courses allow stores on the context diagram. true turns R10 off. |
| `name_store_flows` | false | Kozar and some teachers name *every* flow. true makes an unnamed flow to/from a store an error (R04). |
| `numbering` | "1.0" | How first-level processes are shown: "1.0" (DeMarco/Yourdon style), "1" (Gane–Sarson, many tools), "P1". Ids in the model stay 1, 2, 2.1. |
| `max_processes` | 9 | R11 limit per diagram (7±2; some teachers say 7). |
| `verbs_required` | true | false turns the verb heuristic N01 off (component names in engineer diagrams). |
| `severity` | {} | Per code: "error", "warn", "info" or "off". Example: `{"N01": "warn", "G01": "off"}`. Codes: `rules.md`. |
| `control_flows_allowed` | false | Dennis/Wixom/Roth-style dashed control flows. true: flows marked `"control": true` are drawn dashed and N08/N10 are not raised for them. |
| `report_lang` | the model's `lang` | Language of `check` and `grade` output: a short headline per problem in pt/ru/en; the detail after it names the elements and is still English. |
| `lang`, `levels`, `notation` | — | Same meaning as in the model (`model-format.md`). |

Ready-made files in `rules/`:
- `textbook.json`: the defaults written out, to copy and edit.
- `strict-course-example.json`: a stricter class (every flow named, max 7 processes, N01/D01/N09 as warnings).
- `threat-model.json`: for engineer diagrams together with `"profile": "threat-model"` in the model.

## Conventions the tools cannot switch yet
- **Entities on child diagrams.** Kendall & Kendall often leave entities off lower levels and draw the parent's flows as arrows from the page edge. The model needs a real end for every flow; draw the entity (marked `*` if repeated) and tell the user the course may omit it.
- **One flow per message vs grouped flows.** The checker accepts both; a group needs a dictionary entry (N05).

## How to get the rules from a teacher
Ask for (or read from the brief/template): the name of level 0, the shapes, whether stores may be on the context diagram, whether every flow must be named, the numbering format, the process limit, and the list of mandatory deliverables (`intake.md` U4, U9, U10). Write them once into a rules file; keep it next to the model.
