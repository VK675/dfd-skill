# Model format (JSON) for scripts/dfd.py

One file describes every level. Write flows explicitly per diagram: the parent and child are separate drawings, which is what balancing compares.

```json
{
  "system": "Sistema de Gestão da Biblioteca Escolar",
  "lang": "pt",
  "levels": "context-is-0",
  "notation": "yourdon",
  "entities": { "LEI": "Leitor", "BIB": "Bibliotecário" },
  "stores":   { "D1": "Livros", "D2": "Leitores" },
  "dictionary": {
    "Pedido de empréstimo": "Cartão de leitor + Cota do livro",
    "Livros": "{Cota + Título + Autor + Estado do exemplar}",
    "Data limite": "* calculado: data de empréstimo + 15 dias *"
  },
  "diagrams": [
    { "expands": null,
      "processes": { "0": "Sistema de Gestão da Biblioteca Escolar" },
      "flows": [ ["LEI", "0", "Pedido de empréstimo"], ["0", "LEI", "Comprovativo de empréstimo"] ] },
    { "expands": "0",
      "processes": { "1": "Registar livro", "2": "Emprestar livro" },
      "flows": [ ["LEI", "2", "Pedido de empréstimo"], ["D1", "2", "Estado do exemplar"] ] },
    { "expands": "2",
      "processes": { "2.1": "Validar leitor", "2.2": "Verificar exemplar" },
      "flows": [ ["LEI", "2.1", "Cartão de leitor"] ] }
  ],
  "stories": [ { "name": "Empréstimo normal", "flows": ["Pedido de empréstimo", "Comprovativo de empréstimo"] } ]
}
```
This block is valid JSON: copy it as a start (it is deliberately incomplete, so `check` will report what is missing).
- `lang`: pt | en | ru | es | fr | de | it (page titles, legend, verb heuristic). Check messages: headline in pt/ru/en, details in English; for other languages translate the output yourself when reporting (keep the codes).
- `levels`: `context-is-0` (Nível 0 = contexto) | `context-then-0` (context, Level 0, Level 1) | `neutral` (default: "Context diagram", "Diagram 0 – first decomposition", "Decomposition of process 2.0"; use it when no convention is known).
- `lang` defaults to `en`. Unknown values of `lang`, `levels`, `notation` are refused with a message.
- `notation`: `yourdon` (circles) | `gane-sarson` (rounded boxes, `D1 | name` stores).
- `expands`: `null` = context diagram; `"0"` = first decomposition (processes 1, 2, 3 shown as 1.0, 2.0, 3.0); `"2"` = decomposition of process 2 (2.1, 2.2...).

Rules of the format:
- Ids: entities any short code; stores `D1, D2…`; processes `0` (whole system), then `1, 2, 3`, then `2.1, 2.2`, then `2.1.1`. Output shows `1.0, 2.0` for first-level ids.
- A flow is `[from, to, name]` or `{"from": .., "to": .., "name": ..}`; the object form also takes `"label_at"` (-1 at the source … 0 middle … 1 at the target) to move a label off a crossing. Ends may be entities, stores, processes on this diagram, or a process from another diagram (drawn as a dashed off-page reference).
- Entity and store names are shared by all levels; process names live in their diagram.
- `dictionary` keys are flow or store names; values use DeMarco notation (`+`, `{}`, `[|]`, `()`, `* comment *`). The checker expands it recursively to accept a parent flow that is split into parts on the child diagram.
- Fields the system computes (totals, due dates, counts) get an entry that is only a comment starting with a keyword: `"Data limite": "* calculado: data de empréstimo + 15 dias *"` (`calculated`, `computed`, `derived`, `calculado`, `вычисляется`...). The field-ledger check (G01) then knows they are made inside the process, not lost inputs.
- Labels that list items with commas ("Pedido, pagamento") are treated as a bundle for balancing; the checker suggests a dictionary entry instead.
- Optional per diagram: `"title"` overrides the generated page title (use the course's exact wording).
- Optional per diagram: `"positions": {"1": [330, 100], "CLI": [40, 120], "CLI#1": [1230, 130], "D2": [580, 300]}` (top-left corners, px). Use it when the automatic layout tangles a dense diagram: lay processes in columns, stores between the processes that share them, entities on the outside. Every element on that page needs a position. Extra keys `ID#k` draw copies of an entity/store (marked `*`); each flow attaches to the copy nearest its other end. Sizes: process 130×130 (Gane–Sarson 150×100), entity 140×70, store 200×44.
- Optional, top level: `"stories": [{"name": "Devolução com reserva", "flows": ["Devolução", "Exemplar disponível", "Aviso de disponibilidade"]}]`. Each story lists, in order, the flow names one real case travels through; each step must leave where the story is (or be a store read into the current process, or start at an external entity = an outside step); names from any level. `dfd.py stories` replays them; see `references/approaches.md` §3.
- Optional, top level: `"rules"` (house rules of a course/team, `house-rules.md`), `"physical": true` (a physical DFD: tool and medium names allowed, N09 off), `"profile": "threat-model"` (component DFD: free process ids such as `api`, one or more pages with `"expands": "0"` and no context page, no numbering/verb/context rules), `"version"` (printed in each page footer).
- Optional per flow: `"op"`: `"C"`, `"U"` or `"D"` for a write to a store (CRUD matrix; otherwise guessed from the name: new/novo → C, cancel/apagar → D, status/atualiza → U, else W).
- Optional, AI systems: `"ai": {"agent": "agent", "LLMP": "llm", "KB": "retrieval"}` marks elements (process, entity or store ids) as an LLM call / model provider (`llm`), an agent that acts with tools (`agent`) or a retrieval store (`retrieval`). `"append_only": ["LOG"]` marks audit/log stores (stores named log/audit/журнал are recognised anyway): an agent appending there is a control, not excessive agency. Per flow, `"validated": true` (content checked before it goes on) or `"human_approval": true` (a person confirms). `stride` then adds OWASP Top 10 for LLM Applications candidates, and `check` E04 follows untrusted content to agents that change data. `examples/support_agent.json` uses all of these.
- Optional, engineer mode:
  - `"boundaries": [{"name": "Internet (untrusted)", "members": ["CUS"]}, {"name": "Backend", "members": ["0", "D1"]}]`. Members are entity, store or process ids. A process inherits the zone of its nearest listed ancestor, so `"0"` puts every process inside. Zones are drawn as dashed boxes, and flows that cross them turn red.
  - Per flow: `"data"` (classification: PII, secret, card data…), `"protocol"`, `"auth"`, `"encrypted": false` (shown as *plaintext*), `"accepted_risk"` (who accepted a known weakness and until when; turns E02 into a note). They appear under the flow name as `[PII · HTTPS · session]`.
  - Inheritance: a child flow on a decomposition page takes `protocol`, `auth`, `encrypted`, `data` and `accepted_risk` from the parent-page flow it belongs to (same external end and direction, the decomposed process at its other end), unless it sets its own value. If two parent-page flows fit, the name decides; a single one also covers a child flow that was renamed (B03). `check`, `stride` and the stores' classes use the inherited values; the .drawio draws them too, marked `dfdInh`, and `import` reads them back as inherited, not as the flow's own. E02 is reported once, where the owner sets the plaintext or the risk: a child flow that inherits them does not repeat it, while a child that sets its own `encrypted`, `data` or `accepted_risk` gets its own E02. The recorded risk is inherited with the rest: the owner decided about the flow, not about the child page.
  - `examples/webshop.json` uses all of these.
- `dfd.py drawio` embeds ids, zones, annotations, the dictionary, stories and rules in the file (hidden cell `dfdMeta`, style keys `dfdId`, `dfdData`...), so `dfd.py import` of a file it wrote gives the model back. `dfd.py sync model.json edited.drawio` copies shapes the user moved into `positions`.
- `dfd.py import` writes this same format from a .drawio file (adds a `page` key that the checker ignores). For a hand-drawn file it cannot know the dictionary, so add one before trusting balancing results; it detects the label language, level naming (from page titles) and notation, overridable with `--lang` / `--levels` / `--notation` (also on `grade`; hand-drawn Gane-Sarson with plain boxes is read as processes when the number starts the label).
