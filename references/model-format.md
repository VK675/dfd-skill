# Model format (JSON) for scripts/dfd.py

One file describes every level. Write flows explicitly per diagram: the parent and child are separate drawings, which is what balancing compares.

```json
{
  "system": "Sistema de Gestão da Biblioteca Escolar",
  "lang": "pt",                      // pt | en | ru  - page titles and legend
  "levels": "context-is-0",          // context-is-0 (Nível 0 = contexto) | context-then-0 (context, Level 0, Level 1)
  "notation": "yourdon",             // yourdon (circles) | gane-sarson (rounded boxes, D1 | name stores)
  "entities": { "LEI": "Leitor", "BIB": "Bibliotecário" },
  "stores":   { "D1": "Livros", "D2": "Leitores" },
  "dictionary": {
    "Pedido de empréstimo": "Cartão de leitor + Cota do livro",
    "Livros": "{Cota + Título + Autor + Estado do exemplar}"
  },
  "diagrams": [
    { "expands": null,               // context diagram
      "processes": { "0": "Sistema de Gestão da Biblioteca Escolar" },
      "flows": [ ["LEI", "0", "Pedido de empréstimo"], ["0", "LEI", "Comprovativo de empréstimo"] ] },
    { "expands": "0",                // first decomposition: processes 1, 2, 3 (drawn as 1.0, 2.0, 3.0)
      "processes": { "1": "Registar livro", "2": "Emprestar livro" },
      "flows": [ ["LEI", "2", "Pedido de empréstimo"], ["D1", "2", "Estado do exemplar"] ] },
    { "expands": "2",                // decomposition of process 2: 2.1, 2.2 ...
      "processes": { "2.1": "Validar leitor", "2.2": "Verificar exemplar" },
      "flows": [ ["LEI", "2.1", "Cartão de leitor"] ] }
  ]
}
```
(Comments above are for reading only; JSON files cannot contain them.)

Rules of the format:
- Ids: entities any short code; stores `D1, D2…`; processes `0` (whole system), then `1, 2, 3`, then `2.1, 2.2`, then `2.1.1`. Output shows `1.0, 2.0` for first-level ids.
- A flow is `[from, to, name]` or `{"from": .., "to": .., "name": ..}`; the object form also takes `"label_at"` (-1 at the source … 0 middle … 1 at the target) to move a label off a crossing. Ends may be entities, stores, processes on this diagram, or a process from another diagram (drawn as a dashed off-page reference).
- Entity and store names are shared by all levels; process names live in their diagram.
- `dictionary` keys are flow or store names; values use DeMarco notation (`+`, `{}`, `[|]`, `()`, `* comment *`). The checker expands it recursively to accept a parent flow that is split into parts on the child diagram.
- Fields the system computes (totals, due dates, counts) get an entry that is only a comment starting with a keyword: `"Data limite": "* calculado: data de empréstimo + 15 dias *"` (`calculated`, `computed`, `derived`, `calculado`, `вычисляется`...). The field-ledger check (G01) then knows they are made inside the process, not lost inputs.
- Labels that list items with commas ("Pedido, pagamento") are treated as a bundle for balancing; the checker suggests a dictionary entry instead.
- Optional per diagram: `"title"` overrides the generated page title (use the course's exact wording).
- Optional per diagram: `"positions": {"1": [330, 100], "CLI": [40, 120], "CLI#1": [1230, 130], "D2": [580, 300]}` (top-left corners, px). Use it when the automatic layout tangles a dense diagram: lay processes in columns, stores between the processes that share them, entities on the outside. Every element on that page needs a position. Extra keys `ID#k` draw copies of an entity/store (marked `*`); each flow attaches to the copy nearest its other end. Sizes: process 130×130 (Gane–Sarson 150×100), entity 140×70, store 200×44.
- Optional, top level: `"stories": [{"name": "Devolução com reserva", "flows": ["Devolução", "Exemplar disponível", "Aviso de disponibilidade"]}]`. Each story lists, in order, the flow names one real case travels through; consecutive flows must meet at a process (or the first writes a store the second reads). `dfd.py stories` replays them; see `references/approaches.md` §3.
- Optional, engineer mode:
  - `"boundaries": [{"name": "Internet (untrusted)", "members": ["CUS"]}, {"name": "Backend", "members": ["0", "D1"]}]`. Members are entity, store or process ids. A process inherits the zone of its nearest listed ancestor, so `"0"` puts every process inside. Zones are drawn as dashed boxes, and flows that cross them turn red.
  - Per flow: `"data"` (classification: PII, secret, card data…), `"protocol"`, `"auth"`, `"encrypted": false` (shown as *plaintext*). They appear under the flow name as `[PII · HTTPS · session]`.
  - `examples/webshop.json` uses all of these.
- `dfd.py import` writes this same format from a .drawio file (adds a `page` key that the checker ignores); it cannot know the dictionary, so add one before trusting balancing results.
