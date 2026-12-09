# DFD theory notes (for the dfd skill)

Source status: only Wikipedia pages (https://en.wikipedia.org/wiki/Data-flow_diagram , https://en.wikipedia.org/wiki/Structured_analysis) and a Portuguese Lucidchart/Miro search (https://lucid.co/pt/diagrama/fluxo-de-dados/tutorial , https://miro.com/pt/diagrama/o-que-e-diagrama-fluxo-dados/) were fetched this session. Everything marked **[W]** = confirmed by Wikipedia/Lucid; **[K]** = from established textbook knowledge (DeMarco 1978 *Structured Analysis and System Specification*; Gane & Sarson 1979 *Structured Systems Analysis*; McMenamin & Palmer 1984 *Essential Systems Analysis*; Yourdon 1989 *Modern Structured Analysis*; Kendall & Kendall; Hoffer/Valacich) and NOT re-verified online; **[?]** = uncertain. Yourdon's own wiki (yourdon.com) was not reachable/verified.

## 1. Levels

| Term | Meaning | Notes |
|---|---|---|
| Context diagram | ONE process = whole system, all external entities, all flows crossing the boundary. No data stores (stores are internal) | [W] "single process + all terminators"; the "no stores" point [K] |
| Level 0 / Figure 0 / DFD 0 | First decomposition of the context process into 3–9 major processes numbered 1,2,3… plus stores | [W] "DFD 0 = first decomposition" |
| Level 1 | Decomposition of one process of the level above (e.g. 2 -> 2.1, 2.2, 2.3) or, in the other convention, the first decomposition | see conflict |
| Level 2.. | Further decomposition (2.1 -> 2.1.1 ...) | |
| Functional primitive | Process not decomposed further; described by a minispec | [W] |

### Naming conflict (document both, ask/declare in every diagram)
- **Convention A (DeMarco / Yourdon / Wikipedia / most Anglo textbooks):** context diagram = "context diagram" (some call it "Level -1" informally [?]); first decomposition = **Diagram 0 / Level 0 / DFD 0**; its children = Level 1 (diagrams named after parent process number: Diagram 1, Diagram 2 ...). Parent process "0" is the whole system. [W][K]
- **Convention B (Lucidchart, Miro, Visual Paradigm, many Portuguese/Brazilian courses and web guides):** **Level 0 = context diagram** (single process); Level 1 = first decomposition; Level 2 = decomposition of a level-1 process. [W: lucid/miro PT result says "DFD de nível 0 é o diagrama de contexto"]
- Kendall & Kendall use "context diagram" + "Diagram 0" (convention A) [K]. Whether the user's PSI teacher uses A or B is UNKNOWN: **the skill must ask or label diagrams explicitly ("Diagrama de contexto", "DFD nível 1 – decomposição do sistema")** and avoid the bare word "level 0" without definition.
- Safe labeling: name by content: "Contexto", "Decomposição do processo 0 (primeiro nível)", "Decomposição do processo 2".

### When to stop decomposing
- 7±2 (Miller) processes per diagram; Wikipedia says 6–9, minimum 3 (context excepted) [W]. Many sources: 5–9 [K].
- Diagram fits one page, readable. [K]
- Primitive: the process's logic fits a minispec of about one page (Wikipedia: "one A4 page") [W]; a single verb, one input->output transformation, one person could explain it in a few sentences. [K]
- Many practitioners rarely go deeper than level 2/3 (Lucid PT: "muitos preferem não ir além do nível 2") [W]; the depth may be uneven: only complex processes get exploded. [K]
- Too few (1–2) processes in a decomposition = pointless; too many = missing an intermediate level (group them).

## 2. Notations

| Element | Yourdon–DeMarco | Gane–Sarson | SSADM |
|---|---|---|---|
| Process | Circle ("bubble") [W][K] | Rounded-corner rectangle, divided: top strip = process ID (1, 1.1), body = name; (some drawings add bottom strip with location) [K] | Rounded rectangle with 3 sections: top-left ID, top-right location/actor, large body = description (verb phrase) [K] |
| External entity (terminator) | Rectangle, name inside [W][K] | Square/rectangle (often with shadow or double line) [K] | Ellipse/oval for external entity ("external entity") [K] |
| Data store | Two parallel horizontal lines, name between, open at right [W][K] | Open-ended rectangle: left box = ID (D1), right = name [K] | Open-ended rectangle with ID box "D1/M1" (D = data store, M = manual) and name [K] |
| Data flow | Labeled arrow [W] | Labeled arrow | Labeled arrow |
| Numbering | Processes 1..n; children 1.1; stores often D1.. or none [K] | processes 1.0, 2.0 (decimal) ; children 1.1, 1.2; stores D1,D2 [K] | processes by number; stores D#/M# [K] |

- Duplicate entity on same diagram (to avoid crossing lines): mark with a diagonal line in the corner, or an asterisk/tilde. Duplicate store: a vertical bar / extra line on left edge. [K]
- Numbering: a child's number = parent number + ".k"; the child diagram is named after the parent process; the numbering shows the hierarchy ("Process 1.0" in Gane–Sarson; "1" in DeMarco). Keep stable across levels. [W: "process numbering must stay consistent across levels"]
- Stores shown at the highest level where they are shared between ≥2 processes and again at lower levels where relevant [W].
- Flow label = noun phrase naming the data (e.g. "Order details"); process label = verb + object ("Validate order"); store = plural noun or file name ("Orders", "Customers"); entity = noun, role not person (Customer, Bank, Supplier). [K]

## 3. Rules and their reasons

| Rule | Why | Wrong -> Fix |
|---|---|---|
| Every flow has at least one end at a process [W] | Data only moves/changes through processes; entity-entity, entity-store, store-store transfers happen outside/no processing in the system | Customer -> Orders store ⇒ Customer -> "Record order" -> Orders |
| No entity -> entity | Outside the boundary; not our system's concern (unless shown via the system) | Customer -> Bank ⇒ route via a process or delete |
| No store -> store | Stores are passive, cannot move data themselves | Orders -> Archive ⇒ add "Archive orders" |
| Black hole: process with inputs but no outputs | Process that consumes data and produces nothing is useless/missing output [K] | add output flow (report, update store) |
| Miracle / spontaneous generation: outputs but no inputs | Cannot create data from nothing [K] | add the inputs it truly needs |
| Grey hole: outputs cannot be derived from inputs (insufficient inputs) | Conservation of data [K] | add missing input (e.g. price list to compute total) |
| Conservation: output of a process only from its inputs + (data it reads from stores) | consistency check | name the data used |
| Balancing (parent/child): child diagram's net inputs/outputs = those of its parent process; same names, same entities/stores | traceability between levels. Sub-flows allowed if the data dictionary shows parent flow = sum of sub-flows [K] | |
| Flows labelled; every flow one kind of info (a bundle of related items may share a name, defined in the dictionary) [W] | Unlabelled arrows are unreadable; but Wikipedia notes "some exceptions" for naming (e.g. read/write flows to/from a store of whole records may be unnamed or named by the store) [W][K] | |
| Data stores need ≥1 in and ≥1 out across the whole DFD set (not necessarily same diagram) [W] | A store never written = empty/miracle; never read = write-only graveyard | |
| Flow to store = write (update); flow from store = read (retrieve); double-headed arrow = read+write on the same data (use sparingly; prefer two arrows to show what is read vs written) [K] | direction clarity | |
| Process names verb + object, store names plural nouns, flows nouns, entities nouns [K] | a process doing "Order" or "Manage everything" is vague; "and" in a name signals two processes | |
| No control flow/triggers/decisions/loops: DFD shows data, not sequence. Numbers do not imply order [K] | Don't draw flowchart logic ("if stock?"), no start/end, no diamonds. Triggers (e.g. "clock") appear only as data/temporal event flows when the event carries data | |
| Local stores: a store used only inside one parent process is not shown on higher level; it first appears in the child diagram [K] | information hiding | |
| Flow splitting/merging: a flow can divide into sub-flows going to different processes (labelled), or merge; use dictionary to show composition; avoid forking an unlabeled arrow [K] | | |
| Context diagram: one process, entities, no stores [K][W] | | |
| 3–9 processes per diagram, name entities understandably, consistent numbering [W] | | |
| Consistent with ERD, STD, data dictionary and minispecs [W] | | |
| Avoid crossing lines; use duplicate markers | readability | |

## 4. Logical vs physical; method

- **Logical DFD:** what the system does, independent of technology/people/location (e.g. "Validate order"). **Physical DFD:** how/who/where/what medium (e.g. "Clerk types order into Excel", "Fax", named programs/files). [K]
- Classic 4-step (DeMarco, Gane–Sarson, Yourdon): (1) current physical -> (2) current logical (strip implementation, merge duplicates) -> (3) new logical (add/change requirements) -> (4) new physical (choose technology, automation boundary). Modern/Essential approach (McMenamin & Palmer) skips the current physical and builds the **essential model** straight from events, assuming "perfect technology". [K]
- **Event partitioning / event list:** (1) interview and list external events the system must respond to (flow-triggered: "Customer places order"; temporal: "End of month", "Stock falls below reorder"); (2) per event, one process (the response) with its input data flows from the entity and the stores it reads/updates and outputs; (3) put all event-response processes on one diagram (level 1/diagram 0) -> if >9, group related ones into a parent; (4) add stores for data remembered between events; (5) check against the context diagram flows (every context flow should appear in some event response). Also **entity-life-histories/ events as basis for ERD** [K]. Event list columns: no., event name, type (external/temporal), trigger (data flow), source entity, response, output destination. [K]

## 5. Supporting artifacts

**Data dictionary (DeMarco notation)** [K]:

| Symbol | Meaning | Example |
|---|---|---|
| = | is composed of / defined as | Order = ... |
| + | and (sequence) | Customer_name + Address |
| { } | iteration (repetition), optionally n{ }m | Order = Order_header + {Order_line} |
| [ \| ] | selection (either/or) | Payment_method = [Card \| MB_Way \| Cash] |
| ( ) | optional | Address = Street + (Apartment) + City |
| * ... * | comment | *unique per customer* |
| @ | key field (some texts) [?] | |

Entries are for data flows, data stores, data elements; top-down, referenced by DFD names. [W]

**Process specification / minispec:** one per functional primitive; written as structured English (IF/ELSE, FOR EACH, no technical syntax), decision table/tree, pseudocode or pre/post conditions; states how outputs derive from inputs. [W][K]

**Related models:** 
- DFD ↔ **ERD**: data stores correspond to entities (or groups of entities) in the ERD, store content = attributes in the dictionary; ERD describes data structure statically, DFD movement/processing. [W: must be consistent with ERD]
- **Entity life history / state-transition diagram**: time/behaviour of entity/control, which DFD does not show. [W][K]
- **Use cases:** actors ≈ external entities; use case ≈ a top-level process / event response; use cases describe interactions/sequence, DFD data movement. [K]
- **Flowchart:** control flow/sequence/decisions of one algorithm; DFD has no control flow, no start/end. [K]
- **BPMN:** workflow with events/gateways/pools; sequence and responsibility; DFD only data. [K]
- **C4:** context diagram analogue (system context = DFD context but showing people/systems and relationships, not data flows by name), containers ≈ physical-level DFD of technology pieces. [K]

## 6. Common student mistakes (with fixes)

| # | Mistake | Example | Fix |
|---|---|---|---|
| 1 | Entity -> store directly | Customer -> Products | insert process |
| 2 | Entity -> entity | Supplier -> Customer | remove or via system |
| 3 | Store -> store | Orders -> Invoices | process between |
| 4 | Black hole / miracle / grey hole | "Calculate total" with no price data | add inputs/outputs |
| 5 | Unlabelled flows | arrows w/o names | name nouns |
| 6 | Process named as noun / vague | "Orders", "Management" | "Validate order" |
| 7 | Decisions/loops/flowchart style (diamonds, yes/no, start/stop) | "Is stock available?" | decisions go into minispec; show outcome flows ("Out-of-stock notice") |
| 8 | Not balanced (child adds/loses flows relative to parent) | child has an entity not in the parent | reconcile; use dictionary sub-flows |
| 9 | Context diagram with stores or several processes | | one process, no stores |
| 10 | Too many processes (15+) or too few (1–2) | | group / split |
| 11 | Physical details in logical DFD ("Excel", "send e-mail", "secretary") | | neutral: "Record order" |
| 12 | Store as an entity or entity as a store; internal department as external entity when it's inside the system | | |
| 13 | Double-headed arrows hiding read vs write | | two arrows |
| 14 | Numbering inconsistent; levels mislabelled (see naming conflict) | | |
| 15 | Data stores with only inputs (never read) / only outputs | | |
| 16 | Sequence implied by number/position | | numbers are IDs only |
| 17 | Flow names that are actions ("send invoice") instead of data ("Invoice") | | |
| 18 | Crossing lines, tiny unreadable text | | duplicate markers |

**School-level (PT secondary PSI) expectations:** NOT verified online; the PSI/M12 course is IS-design oriented (DFD often paired with ERD, data dictionary, use cases). Expect: diagrama de contexto + DFD nível 1 (maybe 2), consistent entities/stores with the ERD, names in Portuguese, and no control flow. **[?]** confirm with the teacher's materials (check vault notes Учёба/PSI/M12).

### Terminology

| EN | PT | RU |
|---|---|---|
| Data flow diagram | Diagrama de fluxo de dados (DFD) | Диаграмма потоков данных (DFD) |
| Context diagram | Diagrama de contexto | Контекстная диаграмма |
| External entity / terminator | Entidade externa | Внешняя сущность |
| Process | Processo | Процесс |
| Data store | Depósito / armazenamento de dados (ficheiro) | Хранилище данных |
| Data flow | Fluxo de dados | Поток данных |
| Balancing | Balanceamento / consistência entre níveis | Балансировка |
| Decomposition | Decomposição / explosão | Декомпозиция |
| Data dictionary | Dicionário de dados | Словарь данных |
| Process specification | Especificação do processo | Спецификация процесса (мини-спецификация) |
| Black hole / miracle | Buraco negro / milagre | Чёрная дыра / чудо |
| Event | Evento | Событие |

## 7. Worked example: online bakery orders

**Context diagram** (one process "0 Online bakery system"):
- Customer -> system: Order request, Payment details; system -> Customer: Order confirmation, Receipt
- Baker -> system: Production status; system -> Baker: Production list
- Payment provider -> system: Payment result; system -> Payment provider: Payment request
- Delivery courier... (omit for brevity)

**Level 1 (first decomposition, 5 processes; Convention A "Diagram 0"/B "Level 1")**

| Process | Inputs | Outputs | Stores |
|---|---|---|---|
| 1 Validate order | Order request (Customer); Product data (D1 Products) | Valid order -> 2; Order confirmation (Customer) | R: D1 Products |
| 2 Register order | Valid order | Order record -> D2 Orders; Order total -> 3 | W: D2 Orders |
| 3 Process payment | Order total; Payment details (Customer); Payment result (Provider) | Payment request (Provider); Payment record -> D3 Payments; Receipt (Customer) | W: D3 Payments |
| 4 Plan production | Order record (read D2) | Production list (Baker) | R: D2 |
| 5 Update stock | Production status (Baker) | Stock level -> D1 Products | W: D1 |

**Level 2: process 3 Process payment -> 3.1 Calculate amount due (reads Order total, reads D4 Price rules), 3.2 Send payment request (Payment request -> Provider), 3.3 Record payment (Payment result in, Payment record -> D3 Payments), 3.4 Issue receipt (Payment record, Receipt -> Customer).**
Balancing: parent inputs {Order total, Payment details, Payment result} and outputs {Payment request, Payment record, Receipt} equal the net external flows of 3.1–3.4; internal flows (Amount due, 3.1->3.2) are hidden at parent level. D4 Price rules is a local store first appearing here.

**Data dictionary**
```
Order_request  = Customer_id + {Product_id + Quantity} + Delivery_date + (Notes)
Valid_order    = Order_request + Order_total
Payment_details= [Card_number + Expiry | MB_Way_phone]
Order_record   = Order_id + Order_date + Customer_id + {Order_line} + Status
Order_line     = Product_id + Quantity + Unit_price
Receipt        = Order_id + Amount_paid + Payment_date
Orders (store) = {Order_record}
```
Minispec 3.1 (structured English): `FOR EACH order line: line_total = quantity * unit_price. amount_due = SUM(line_total). IF delivery_date < 2 days THEN add urgent_fee.`

## Open items
- Verify Yourdon wiki/DeMarco symbols against primary text; verify SSADM symbols; find Portuguese PSI course materials.
