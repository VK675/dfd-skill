# Asking before drawing

How analysts and engineers get the facts a DFD needs, and why each question exists. Raw research with sources: `research/04-elicitation.md` ([SRC] sourced / [SYN] synthesis).

## Methods and what they yield

| Method | Finds | Becomes |
|---|---|---|
| Document analysis (brief, forms, receipts, spreadsheets, reports) — do this first | real fields, existing files, outputs | dictionary entries, stores, output flows |
| Interview, one role at a time | who they exchange data with, what they keep, exceptions | entities, flows, stores, exception processes |
| "Walk me through the last real case" (follow the document) | each hop, each place a copy rests | flows, stores, entities |
| Observation | what people really do, workarounds, sticky notes | hidden stores and processes |
| Workshop / JAD (facilitator + scribe + roles) | agreement on scope, conflicts between roles | boundary, entity list, event list |
| Event list (McMenamin & Palmer) | everything the system must respond to, incl. time | level-1 processes |
| CRUD matrix | missing create/read/update/delete | missing processes, retention |
| Engineers: existing architecture diagram, API specs, IaC | components, entry points, third parties | physical DFD draft, trust boundaries |

Wikipedia: a DFD is "a graphical modeling method created by analysts often based on interviews with system users".

## How to ask

- 3–5 questions per message, one block at a time; summarise what you heard after each block and ask "did I get this right?".
- Ask about **data**: what comes in, what goes out, what is remembered. Not screens ("what should the form look like?" → "what information do you need to take an order?"). Not step order (that produces a flowchart); ask order only to discover events.
- Open first, then confirm with a closed question. No leading questions ("you'll want e-mail receipts, right?" → "what does the client get after paying?"). No double questions ("who orders and how do they pay?" → split). No jargon ("external entities" → "who sends you information?").
- Students / fictional companies: the user role-plays the client. When they say "I don't know", offer 2–3 realistic options labelled as examples; record the choice under **Assumptions**. Propose the context diagram early and refine it.
- Engineers: start from what exists (architecture diagram, repo, API spec, IaC) and ask only to confirm and to fill business meaning (classification, trust).

## Interview method (details behind SKILL.md, Elicit)

- **Artefacts first.** Ask for the real thing (receipt, form, message, spreadsheet, report). Each one is an output or a store with its fields (`approaches.md` §9).
- **Event list.** One row per event: event | external or temporal | trigger data | response (= a level-1 process) | outputs | stores. Each response becomes a level-1 process; group them if there are more than about 9.
- **Time-triggered events** (daily list, reminder 2 days before, monthly report): no "Clock" entity in Yourdon or Gane–Sarson. The process reads the stores it needs; the trigger is written in the event list (`dfd.py check` notes such processes as T01 so you remember to).
- **Business rules** (max 20 per class, cancel up to 2 h before, 3 no-shows → block) are not flows. They go into the minispec of the process that applies them; the DFD only shows the data the rule needs (bookings, class capacity) and the outcome (refusal notice).
- **Draft early**, unless the job is coach mode (graded work): then the student drafts and you ask. Beginners correct a draft faster than they answer a long questionnaire.
- **Practice:** the user can interview a simulated employee. Spawn the `dfd-stakeholder` agent with the case brief, only if the user wants that.

## Question bank (ordered)

### A. Scope → context diagram
| Question | Why | Becomes |
|---|---|---|
| In one sentence, what does the system do and for whom? | every later process must serve it | name of process 0 |
| What is part of the system, and what is someone else's job or an existing system (payments, bank, courier)? | inside = process, outside = entity | boundary |
| What goes wrong today / why build it? | shows the key flows and exceptions | priority flows |
| Which 3–5 things must it do on day one? What is explicitly out? | keeps level 1 at 3–9 processes | process list |
| New system, or replacing a manual/old one? | current-physical → logical path or essential model | diagram type |

### B. External entities
| Question | Why | Becomes |
|---|---|---|
| Who or what gives the system information? | sources of data and events | entity + inbound flows |
| Who or what receives information from it? | every output needs a destination | entity + outbound flows |
| Does it talk to other systems or organisations (bank, SMS gateway, school portal, tax authority)? | systems can be entities | entity (system) |
| Are there user types with different rights? | different roles → different entities and flows | separate entities |
| Is X someone who uses the system, or something the system keeps records about? | entity vs store (classic confusion) | entity or store |

### C. Events and triggers → level-1 processes
| Question | Why | Becomes |
|---|---|---|
| For each entity: what does it do that the system must react to (order, cancel, pay, ask for status)? | external events come only from actors | one process per response |
| What happens because time passes (daily list, reminder 2 days before, monthly report, yearly archive)? | temporal events are the most forgotten | timer-triggered process (no "clock" entity) |
| What deadlines exist, and what if one is missed? | non-events | exception process |
| What data arrives with each event so the system knows it happened? | detection = data or time | named inbound flow |
| What does the system do in response, in one sentence? | defines the process | verb + object name |
| Does anything change without a person asking (stock below minimum)? | condition triggers | process reading a store |

### D. Outputs (work backwards)
| Question | Why | Becomes |
|---|---|---|
| What must each person or system receive (receipt, report, confirmation, label, export)? | outputs define needed inputs; catches grey holes | outbound flows |
| How often, and what is in each report? | reports = temporal event + store reads | report process |
| Which notifications go out, triggered by what? | | flow to entity |

### E. Stores
| Question | Why | Becomes |
|---|---|---|
| What must the system remember after the event is over? | persistence = store | store |
| Who writes each one, who reads it later? | no write-only/read-only stores | store flows |
| How long is it kept; when may it be deleted? | retention; the D in CRUD | archive/purge process |
| Who may change a record, and is history kept? | update vs new version | update flows |
| Where is this kept today (paper, Excel, someone's head)? | hidden stores | store |
| What do you search by? | keys; reveals reads | read flows, dictionary keys |

### F. Data contents → dictionary
| Question | Why | Becomes |
|---|---|---|
| Can you show a real example (form, receipt, message)? | true fields | dictionary entry |
| What is on it? Which fields are required/optional? Where does each come from? | grey holes; hidden inputs | flow composition |
| Which fields are calculated (total, due date, status)? From what? | calculation = transformation | process inputs |
| Does the same data go to more than one place? | branching flows | separate flows |

### G. Processes and rules
| Question | Why | Becomes |
|---|---|---|
| When X arrives, what is checked, calculated or decided before saving/sending? | real transformations vs copying | process |
| What rules decide the outcome (limits, discounts, approvals)? | | minispec |
| Which steps need a person's decision, which are automatic? | system vs actor boundary | process vs entity |
| What do you need in hand to do this step? | required inputs | process inputs |

### H. Exceptions
| Question | Becomes |
|---|---|
| What if payment fails / is refused? | reject or notice flows |
| What if the client cancels or changes, and when is it too late? | cancel process, store updates |
| What if an item is missing or data is wrong? | validation, error flows |
| What if the same request comes twice? | check against store |
| Who is told when something fails, and how? | outbound notification |

### I. Current vs proposed, volumes
| Question | Becomes |
|---|---|
| Walk me through the last real case, start to finish: who touched it, where was it written? | current physical DFD |
| What is slow, error-prone, duplicated today? | merged/removed processes |
| Which steps disappear, which are new? | new logical DFD |
| How many per day/month, peaks? | annotations, batch vs real time |

### J. Security and engineering (engineer mode, or if the brief mentions security/GDPR)
| Question | Becomes |
|---|---|
| Who is trusted, who is not? Where does control change (browser/server, our network/partner)? | trust boundary (dashed line) |
| How does each actor prove who they are; what may each role do? | auth process/store, role-labelled flows |
| Which data is personal or sensitive (name, address, ID, health, card)? | classification tags on flows/stores |
| Does any data leave the company or country, or reach a third party (payments, analytics, e-mail, cloud)? | flows crossing boundaries, external entities |
| What comes in untrusted? Is it validated where it enters? | validation process on the boundary |
| Is sensitive data encrypted at rest and in transit; who can read each store; backups, logs? | store/flow annotations |
| What is the worst case if this store/flow were stolen, changed or unavailable? | priorities |
| Who audits access and changes? | audit-log store |

## Validation (after a draft)

| Ask | Catches |
|---|---|
| Take flow F: where does each of its fields come from? | grey holes, miracles |
| Process P: what is its output built from? | miracles, grey holes |
| Who ever reads store D3? Who fills it? | write-only / read-only stores |
| What happens if [payment fails / client absent / timer fires and nothing is due]? | missing exception flows |
| Walk the last real case through the diagram with your finger. Does it get stuck? | dead ends, missing flows |
| Is there an output with no arrow? An input nothing uses? | missing flows, useless inputs |
| Does every event have a process, every process an event? | traceability |
| Does each child diagram have its parent's inputs and outputs? | balancing |
| Do two stores hold the same data? | redundancy |
| Do you see decisions, loops or order anywhere? | flowchart creep |
| (engineer) Where does data cross a trust boundary; is each crossing authenticated and validated? | security gaps |

**Conservation check (field by field):** for each process, mark every output field as copied from an input, computed from inputs, or read from a store. A field with no origin is a grey hole: ask where it comes from. For each store, every field is written by some flow and read by someone, or ask why it is kept.
