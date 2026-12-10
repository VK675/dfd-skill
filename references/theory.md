# DFD theory

Sources (as a reading list: this file was written from secondary web sources, see research/01, plus the author's knowledge of these books; the books themselves were not re-read for it): DeMarco 1978 *Structured Analysis and System Specification*; Gane & Sarson 1979 *Structured Systems Analysis*; Yourdon 1989 *Modern Structured Analysis*; McMenamin & Palmer 1984 *Essential Systems Analysis*; Wikipedia "Data-flow diagram", "Structured analysis", "Event partitioning". Raw research with tags: `research/01-theory.md`.

## 1. The four elements

| Element | EN | PT | RU | Yourdon–DeMarco | Gane–Sarson | Name it |
|---|---|---|---|---|---|---|
| External entity | external entity / terminator | entidade externa | внешняя сущность | rectangle | square, often shadowed | noun, role not person (Cliente, Banco) |
| Process | process / bubble | processo | процесс | circle | rounded rectangle, top strip = id | verb + object (Registar encomenda) |
| Data store | data store / file | depósito / armazenamento de dados | хранилище данных | two parallel lines | open-ended box, left cell = D1 | plural noun (Encomendas, Orders) |
| Data flow | data flow | fluxo de dados | поток данных | named arrow | named arrow | noun for the data (Pedido, Fatura) |

SSADM: processes are boxes with id + location strip, stores D# (computer) / M# (manual).

**Duplicates:** the same entity or store may be drawn twice on one page to avoid crossing lines; mark the copies (diagonal line in the corner, or `*`) and say so in a legend.

## 2. Levels

| Content | `context-is-0` name (PT/BR courses, Lucid, Miro) | `context-then-0` name (DeMarco, Yourdon, Kendall) |
|---|---|---|
| Whole system as ONE process + all external entities + every flow crossing the boundary. No stores. | **Nível 0 = Diagrama de Contexto** | Context diagram |
| The system split into its main processes 1.0, 2.0 … + stores | Nível 1 | Level 0 / Diagram 0 |
| One process split: 2.1, 2.2 … | Nível 2 (do processo 2) | Level 1 / Diagram 2 |
| … down to functional primitives | Nível n | Level n-1 |

- Number = parent number + `.k`. Numbers identify; they do **not** mean order.
- **Stop decomposing** when a process is a functional primitive: one clear transformation describable in about one page of structured English (a minispec). Practical depth: school work 2–3 levels. One 2011 EMC article (via InfoQ) says level 1 is usually enough; on level 3 it says: "We haven't needed to decompose to level 3".
- **3–9 processes** per diagram (the working range). Fewer than 3: the split adds nothing. More than 9: an intermediate level is missing; group related processes.
- Depth can be uneven: only complex processes get their own child diagram.

## 3. Rules, with the reason

| Rule | Reason |
|---|---|
| At least one end of every flow is a process | Data only moves or changes because the system does something. |
| No entity → entity | That exchange happens outside the system; the system cannot see it. Drop it, or route it through a process if the system really carries it. |
| No entity → store / store → entity | Outsiders never touch the files directly; some process validates and writes / retrieves and formats. |
| No store → store | Stores are passive; something must move the data (Arquivar encomendas). |
| No black hole (inputs, no output) | A process that produces nothing is useless or its output was forgotten. |
| No miracle (outputs, no input) | Data cannot appear from nothing. |
| No grey hole (inputs insufficient for outputs) | Conservation of data: a Fatura needs prices; where do they come from? |
| Every flow named after its data | Unnamed arrows cannot be checked; names link to the dictionary. Exception: a flow to/from a store that moves the whole record may be unnamed. |
| A flow carries one kind of data | A bundle ("Pedido, pagamento, morada") hides structure; give the group one name and define it in the dictionary. |
| Store written somewhere and read somewhere (across all levels) | Write-only = data nobody uses; read-only = who fills it? |
| Arrow into a store = write/update; out of a store = read | Direction is meaning. Prefer two arrows to one two-headed arrow. |
| Context: one process, no stores | Stores are internal; the context shows only the boundary. |
| **Balancing**: a child has exactly its parent process's inputs and outputs | Levels must tell the same story. Sub-flows are allowed when the dictionary defines the parent flow as their sum. |
| Local stores appear first in the child | A store used only inside process 3 is hidden at the level above (information hiding). A store shared by two processes must appear at the level where both are visible. |
| No control flow | No decisions, diamonds, loops, start/end, "if". Outcomes become data flows ("Aviso de falta de stock"); the logic goes to the minispec. This is the DeMarco/Yourdon/Gane–Sarson position; some textbooks (Dennis, Wixom & Roth) and real-time extensions (Ward–Mellor) draw dashed *control* flows such as "time to run the weekly payroll". If a course allows them, set `control_flows_allowed` in the house rules and mark those flows `"control": true`. |
| Logical DFD has no physical details | "Validar pagamento", not "Rececionista verifica no Excel". Physical details belong in a physical DFD. |

## 4. Logical vs physical; how to find the processes

- **Physical DFD:** who, where, with what (WhatsApp, Excel, Secretary). **Logical:** what, independent of technology.
- Classic path: current physical → current logical → new logical → new physical. Essential systems analysis skips the current physical and models the **essential** system from events, assuming perfect technology.
- **Event partitioning** (McMenamin & Palmer), the most reliable way to get level 1:
  1. List the actors (= external entities).
  2. For each, list the events the system must respond to. External events carry data ("Cliente faz encomenda"). **Temporal** events are triggered by the clock ("fim do mês → relatório", "2 dias antes → SMS"). Non-events: "what if the client never picks up?".
  3. For each event: the data that signals it, the response (= a process), outputs, stores read/written.
  4. Put all responses on one diagram; group if more than ~9.
  5. Check that every context flow appears in some response.
  Event table: `# | event | type | trigger data | response (process) | outputs | stores`.
- **CRUD matrix** (processes × stores, cells C/R/U/D): an empty C column = who creates this data?; empty R = who uses it?; empty D = how long is it kept? It finds missing processes.

## 5. Supporting artifacts

**Data dictionary (DeMarco notation)**

| Symbol | Meaning | Example |
|---|---|---|
| `=` | is composed of | `Pedido = Cliente + Produto + Data de entrega` |
| `+` | and | `Nome + Morada` |
| `{ }` | repetition (optionally `1{ }10`) | `Encomenda = Cabeçalho + {Linha}` |
| `[ \| ]` | one of | `Pagamento = [Dinheiro \| MB WAY]` |
| `( )` | optional | `Morada = Rua + (Andar) + Localidade` |
| `* *` | comment | `*único por cliente*` |
| `@` | key (some texts) | `@Número de encomenda` |

Define every flow and store; stores are `{record}`. The checker uses the dictionary for balancing: a parent flow may split into its parts in the child.

**Minispec / process specification:** one per primitive process; structured English (IF/ELSE, FOR EACH), decision table or pre/post conditions; says how outputs are made from inputs. This is where decisions live.

**Relation to other models**

| Model | Shows | Link to the DFD |
|---|---|---|
| ER diagram | data structure | each store ≈ one or more ER entities; store contents = attributes in the dictionary |
| Flowchart | order, decisions, loops of one procedure | a primitive process's logic; never mix into the DFD |
| Use cases | actor–system interactions | actors ≈ external entities; a use case ≈ an event response process |
| BPMN | workflow, responsibility, sequence | who does what when; DFD only shows data |
| C4 / architecture | structure (containers, components) | containers ≈ a physical DFD; system-context ≈ context diagram without named data flows |
| Sequence diagram | messages over time | order; DFD has none |
| State / entity life history | how one entity changes over time | complements DFD's lack of time |

## 6. Common mistakes (student and junior)

| # | Mistake | Fix |
|---|---|---|
| 1 | Entity writes into a store (Cliente → BD_Clientes) | process between |
| 2 | Entity → entity (Professor → Aluno "Notas" handed over in class) | if the system publishes the grades: Professor → Lançar notas → Aluno; otherwise it is outside the system |
| 3 | Store → store | a process that moves the data |
| 4 | Black hole / miracle / grey hole | add the missing input or output |
| 5 | Unnamed arrows, or labels that are loose text boxes in the drawing tool | name the arrow itself |
| 6 | Process named as a noun or vague ("Encomendas", "Gestão") | verb + object |
| 7 | Flowchart symbols (diamonds, yes/no, start/end) | outcomes as data flows, logic in the minispec |
| 8 | Unbalanced levels (child adds an entity or flow) | add it to the parent, or remove it from the child |
| 9 | Stores or several processes on the context diagram | one process, no stores |
| 10 | 15 processes on one page / 1–2 processes | group / do not split |
| 11 | Physical details (Excel, e-mail, WhatsApp) in a logical DFD | neutral verbs and nouns |
| 12 | A part of the system drawn as an external entity, or an outsider drawn as a process | decide the boundary: does the system do this work, or receive its result? |
| 13 | Two-headed arrows | two named flows |
| 14 | Levels named inconsistently with the course | use the course convention, label by content |
| 15 | Write-only / read-only stores | add the reading / writing process |
| 16 | Numbers read as order | numbers are ids |
| 17 | Flow named as an action ("Enviar fatura") | name the data ("Fatura") |
| 18 | Crossing spaghetti | duplicate entities/stores with a marker |
| 19 | Arrow not attached to a shape (dangles) | attach both ends |
| 20 | Same thing named differently on two levels ("Pedido" vs "Encomenda") | one name, or define one in terms of the other |

## 7. Worked example

Complete, checked 3-level example (school library): `examples/biblioteca.json` (model + dictionary), `examples/biblioteca.drawio` (3 pages), `examples/biblioteca.md` (Mermaid). It shows: a context diagram with 9 flows; 7 processes from 7 events (two temporal: 5.0 Controlar atrasos daily, 6.0 Gerar relatório mensal monthly); 4 stores, each written and read; level 2 of process 2.0 where `Pedido de empréstimo` splits into `Cartão de leitor` + `Cota do livro`, balanced through the dictionary.
