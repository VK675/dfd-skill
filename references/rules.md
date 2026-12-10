# Rule codes

`scripts/dfd.py check` prints `[CODE] diagram: message`. Severity: **error** = breaks a DFD rule; **warn** = probably wrong; **info** = look at it. Below: what each code means, why, and how to explain it to a beginner. Section H lists what only a human can check.

`check --strict` also exits 1 on warnings (default: errors only); notes never change the exit code.

## Structure (S)
| Code | Meaning |
|---|---|
| S01 | A flow uses an id that is not an entity, store or process. Typo in the model. |
| S02 | A flow joins two processes that are both off this diagram. |
| S03 | A diagram expands a process that no other diagram shows. |
| S09 | An element is listed in two trust zones. |
| S11 | A diagram's hand `"positions"` leave out an element it draws (the layout would stop). Add it, or delete `"positions"` for the automatic layout. |
| S10 | The context diagram's single process is not `"0"`: its decomposition cannot be balanced. Also S06 for two context diagrams; S01 for a boundary member or `"ai"` entry that names no element. |
| S12 | A flow's `"op"` is not C, R, U, D or W. `tables` leaves such a flow out of the CRUD matrix (it no longer crashes). |
| S05 | One id is used for two kinds of element (entity and store, store and process...). Every element needs its own id. |
| S06 | Two diagrams decompose the same process. One process has one child diagram. |
| (load) | Invalid JSON is reported with line and column (and "remove // comments"); a key repeated in one object (two entities with id `DRV`) is refused, because JSON would silently keep only the last. |

## Element rules (R)
| Code | Sev | Meaning | Say to a beginner |
|---|---|---|---|
| R01 | error | entity → entity | "This exchange happens outside your system; the system can't see it. Either the system carries it (then draw it through a process) or remove it." |
| R02 | error | entity ↔ store | "A client never opens the database himself. Which process receives his data and saves it?" |
| R03 | error | store → store | "Files don't move by themselves. Which process copies or archives the data?" |
| R04 | error / info | unnamed flow (info if a store is at one end) | "What data travels on this arrow? Name it with a noun." |
| R05 | error | process with no input (miracle) | "Where does this process get the data it sends out?" |
| R06 | error | process with no output (black hole) | "What does this process produce? A record in a store, a message to someone?" |
| R07 | warn | store never written (or never used) | "Who fills this store?" |
| R08 | warn | store never read | "Who uses this data later? Reports often read stores." |
| R09 | error | context diagram without exactly one process | "At this level the whole system is one bubble." |
| R10 | error | store on the context diagram | "Stores are inside the system; they appear from the next level down." |
| R11 | warn | >9 processes, or a decomposition into one | "Group related processes / this split adds nothing." |
| R12 | error | wrong numbering | "Children of 2.0 are 2.1, 2.2…; children of the system are 1.0, 2.0…" |
| R13 | error | flow from a process to itself | "A process doesn't mail itself. Is this really two steps (two processes), or does the data just stay inside?" |
| R14 | error | flow touching the process the diagram decomposes | "On the child of 3.0 you are *inside* 3.0: the arrows that touched 3.0 now touch 3.1, 3.2…" |
| R15 | error | flow to a sub-process of another process (level skip) | "On this page, refer to 3.0; what happens inside 3.0 belongs on 3.0's own diagram." |
| R16 | warn | entity declared but on no diagram | "Who is this? If they exchange no data with the system, they are not an entity." |

## Names (N), info level
| Code | Meaning |
|---|---|
| N01 | Process name does not start with a verb (pt: -ar/-er/-ir; en: common verbs; ru: infinitive). Heuristic: confirm by reading. |
| N02 | Flow named after an action ("Enviar…", "Send…"); name the data. |
| N03 | Two processes share a name. |
| N04 | Same flow drawn twice. |
| N05 | Label lists several data items ("Pedido, pagamento"): separate flows, or one name + a dictionary entry. |
| N06 | Process name too vague or an abbreviation ("SI", "Sistema"). |
| N07 | Flow name is one generic word, or contains "data"/"dados"/"данные" ("Bookings data") ("Dados", "Informação", "Relatórios", "Estado"): which data exactly? |
| N08 | Flow looks like a control signal ("OK", "Sim/Não", "Leitor válido"): pass the data, put the decision in the minispec. |
| N09 | Name mentions a medium or tool (Excel, e-mail, WhatsApp, PDF, SQL, Google Sheets, file, paper, API...). In a logical DFD name the data; tools belong in a physical DFD. Also checked on store names ("Folha Excel de moradas") and entity names ("Portal das Finanças (API)"). Silence it with `"physical": true` in the model. |
| N11 | Process name joins several jobs ("Receber e validar pedido e emitir guia"): split it, or name the one result. |
| N12 | Entity named like stored data ("Base de dados da AT"): your own data → a store; another organisation's system → name the organisation. |
| N13 | Store named like an action ("Registar moradas"): name what it holds. pt/ru only (infinitives are recognisable; English "Audit log" is not an action). |
| D04 | A dictionary entry defined through itself (circular). |
| S08 | **warn**: two entity ids with the same name: one element drawn under two ids? |
| N10 | **warn**: flow label looks like control flow (retry, if, else, loop, next step, se, si, entonces, repetir, если, повторить). A DFD has no order or decisions. |

N01 uses a verb lexicon (en, ~250 business verbs), the infinitive endings (pt -ar/-er/-ir/-por, but agent nouns -dor/-tor/-sor are nouns; ru -ть/-ти/-ться) and noun-phrase patterns ("Order management", "Route planner", "Route planning", "Fee calculation" when the first word is not a clear imperative, "Gestão de…", "Обработка…"). It is a heuristic: phrase it as a question. Empty process names are an **error** (N06).

## Time (T), info level
| Code | Meaning |
|---|---|
| T02 | **warn**: an entity called Clock / Timer / Time / Calendar / Relógio / Таймер... Time is not an external entity in Yourdon or Gane–Sarson: drop it and record the temporal event in the event list. |
| T01 | A process gets input only from stores. Usually a time-triggered event (end of day, monthly report, reminder): write it in the event list. No "Clock" entity is needed. If it is not time-triggered, something must start it: find the missing input. |

## Data dictionary (D), info level, only when the model has a dictionary
| Code | Meaning |
|---|---|
| D00 | (warn) The model has decompositions but no dictionary at all. |
| D01 | A flow (not to/from a store) has no dictionary entry and is not part of one. |
| D02 | A dictionary entry is used by no flow or store: typo or renamed flow. |
| D03 | A store has no entry (`Store = {record fields}`): its fields are what the ER model will need. |

## Engineer annotations (E), only when the model has boundaries or flow annotations

| Code | Sev | Meaning |
|---|---|---|
| E01 | warn | A flow crosses a trust boundary with neither `protocol` nor `auth`; or it enters from an external entity with a protocol but no `auth` (webhooks, public forms). Write the decision even when it is "none": `"auth": "none (public sign-up, rate-limited)"`. |
| E02 | error (info with `accepted_risk`; a flow with only a recorded risk gets an info note) | A flow with a data class (`data`) crosses a boundary with `"encrypted": false`, on any page, the context page too. Encrypt in transit or record the accepted risk, owner and review date. A child flow that only inherits its parent's plaintext or risk does not repeat the parent's E02; a child that sets its own `encrypted`, `data` or `accepted_risk` gets its own. |
| E04 | warn | Taint path (own check): content from an external entity, a model provider or a retrieval store reaches an `agent` that sends data to a store or to a tool process that changes data, with no flow on the way marked `validated` or `human_approval`. Prompt injection (LLM01) turning into excessive agency (LLM06). |
| S07 | error | An `"ai"` entry uses a kind other than `llm`, `agent`, `retrieval`. |
| E05 | error with data / warn | A flow crosses a boundary over a protocol without TLS (HTTP, MQTT, FTP, telnet, SMTP, WS, LDAP, Modbus...) and `encrypted` is not set: use the TLS variant or record `accepted_risk`. `"auth": "none"` (or nenhum, anonymous, public, нет) is read as no authentication: E01 becomes an info note (a recorded decision) and the worksheet lists spoofing/tampering. |
| E03 | warn | A child flow refines a classified parent flow but sets a different class of its own (E03), or has no class and no single parent flow to inherit one from (E03.none: add `data` to the flow, or remove the class from the parent if it should carry none). A child flow with no class of its own inherits its parent's (`model-format.md`, Inheritance), so classification survives decomposition. |

## Field ledger (G), info level, own method

| Code | Meaning |
|---|---|
| G01 | A process sends a flow whose dictionary entry contains an elementary field that none of its inputs carries (input flows, stores it reads, expanded through the dictionary). A possible **grey hole**: the field comes from nowhere. Fix: add the input or store read that brings it, or, if the model's other fields or flows compute it (total, due date, count), define the field as `"* calculated: ... *"` (also `* computed *`, `* calculado *`, `* вычисляется *`). A price table or recipe kept outside the diagram is a store or entity to add, or an assumption to list, never a calculated field. Runs only for processes whose inputs **and** the output are all defined in the dictionary, so a missing dictionary never causes it. Skipped on the context diagram when a decomposition exists (the context hides the stores). Only record keys (marked `@` in a store's dictionary entry), bare ids (`... id`) and status/timestamp fields are assumed made by the system; phone numbers, birth dates, card numbers and the like must come from an input. `lineage` uses the same rule. |

## Balancing (B)
| Code | Sev | Meaning | Fix |
|---|---|---|---|
| B01 | error | A flow of the parent process is missing in the child (or split into parts the dictionary does not define) | add it to the child, or define `Parent flow = part + part` in the dictionary |
| B02 | error | The child has an external flow the parent does not show | add it to the parent (and to the context if it crosses the boundary), or remove it |
| B03 | error | A child flow with an entity matches none of the parent's flows with that entity (same direction). A renamed flow (one parent flow missing, one child flow matching none) is this one error with the rename hint (B03.rename), not B01 plus B03. | add it to the parent, or define it as part of a parent flow in the dictionary; for a rename, use the parent's name for the child flow, or rename the parent flow |
| B04 | warn | Parent shows the process using a store; the child does not | connect a child process to the store |
| B06 | error | A parent flow is split on the child into dictionary parts, but some required part travels on no child flow (partial split). Optional parts `( )` are not required. | "Where does the item list of the pickup request go on this page?" |
| B05 | error / info | A store first appears in the child: **info** if only this process uses it (local store, correct); **error** if other processes use it too (then the parent must show it) | |

## Import notes (from `dfd.py import`)
The import first prints what it read per page (processes, entities, stores, flows, which diagram it thinks the page is): check that before trusting the rules. Then drawing problems found in the .drawio: arrow not connected at one end; label is a loose text box next to the arrow; two-headed arrow; line without arrowhead; flowchart symbol (diamond/hexagon); process without number; empty box; orphan free text. Shape classification: ellipse / `shape=process` = process; a numbered label with a name is a process in any shape (circle, rounded box, diamond, hexagon), and the note advises a circle or a rounded box; partialRectangle / datastore / cylinder = store; text = label; everything else = entity. If the user's notation differs, fix the model JSON by hand before checking.

## H - checks only a human can do (always do them)
| Code | Check | Question to ask |
|---|---|---|
| H01 | Grey holes: can each output be built from the inputs + stores read? | "The Fatura has prices: which input or store gives them?" |
| H02 | Boundary: is every entity really outside? is any outsider's work drawn as a process? | "Does the system do this, or does it receive the result?" |
| H03 | Every event has a response process; every process answers an event (incl. time-triggered ones) | "What happens every morning / end of month / 2 days before delivery?" |
| H04 | Exceptions: failed payment, cancellation, out of stock, failed delivery | "What if the client isn't home?" |
| H05 | Physical details in a logical DFD (WhatsApp, Excel, names of people) | "Would this name change if we switched technology?" |
| H06 | Vague names: "Gerir", "Tratar dados", "Sistema", "Informação" | "Manage how? what exactly comes out?" |
| H07 | "and" in a process name → probably two processes | |
| H08 | Same data named differently across levels or in the dictionary | |
| H09 | Consistency with the other deliverables: interviews, requirements, ER model (stores ↔ entities), data dictionary | "Your interview says members pay at the desk; the DFD says they pay online." |
| H10 | Control flow disguised as data ("OK", "Sim/Não", "Iniciar") | "Is this data or a signal to start?" |
| H11 | Readability: crossing lines, tiny text, labels far from arrows, everything on one page | |
| H12 | Course conventions: level names, notation, numbering style the teacher's template uses | |
