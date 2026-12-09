# 04 - Elicitation for DFDs: methods and question bank

Status legend: [SRC] = supported by a fetched/searched source (URL given). [SYN] = my synthesis/practical advice, NOT a sourced claim.
Research date: 2026-12-09. Several sources are course notes or vendor pages; flagged where weak.

## 1. Methods and how answers map to DFD elements

### 1.1 Elicitation techniques (IIBA)
IIBA's beginner article names five basic techniques: document analysis, interviews, surveys, focus groups, workshops. Interviews give deep insight from one person; surveys give broader data that can be segmented and aggregated; workshops need planning, shared purpose, and sharing the artefacts afterwards. [SRC] https://www.iiba.org/business-analysis-blogs/the-five-techniques-you-should-know/
Document analysis can validate findings from interviews/observation; observation = viewing activities in context (BABOK v3 flashcard/study material, secondary). [SRC, weak] https://www.scribd.com/document/458746143/BA-Techniques-Flash-Cards
Caveat: secondary sources disagree on how BABOK groups techniques and chapter numbers; I did not read the BABOK itself. Do not cite chapter numbers.

| Technique | Best for finding | Becomes in DFD |
|---|---|---|
| Interview (one person) | Who they talk to, what they receive/send, what they keep, exceptions | External entities, flows, stores, exception processes |
| Document analysis (forms, reports, invoices, spreadsheets, emails) | Exact fields, stores that already exist as files/binders, outputs | Data-flow contents (data dictionary), stores, output flows |
| Observation (watch the work) | What people really do vs. what they say; workarounds | Missing processes, hidden stores (sticky notes, personal spreadsheets) |
| Workshop / JAD | Agreement across roles, conflicts on scope | Boundary, entity list, event list. JAD = structured meeting with a neutral facilitator (who does not contribute content) and a scribe; sponsor, users, managers, domain experts attend [SRC] https://en.wikipedia.org/wiki/Joint_application_design , https://argondigital.com/blog/product-management/jad-sessions-part-2-roles |
| Questionnaire/survey | Breadth, volumes, frequencies | Volumes, who uses which output |
| Event storming (Brandolini) | Whole flow of business events on a timeline; then commands, actors, external systems added [SRC] https://en.wikipedia.org/wiki/Event_storming | Event list -> processes; actors/external systems -> entities; aggregates/read models -> candidate stores. Mapping is [SYN]. |

Wikipedia's DFD article: "A DFD is a graphical modeling method created by analysts often based on interviews with system users." [SRC] https://en.wikipedia.org/wiki/Data-flow_diagram

### 1.2 Event partitioning (McMenamin & Palmer, Essential Systems Analysis, 1984)
Steps per Wikipedia: (1) identify actors (external systems/sources of events, a context diagram helps); (2) from each actor's viewpoint list external events/triggers the system must respond to ("the system cannot originate external events; only an actor can"); (3) identify how the system detects each event: data arriving, or a point in time arriving; (4) define the planned response, "modelled using DFD notation or as a single use case". Temporal events (deadlines, e.g. guest fails to check out by a set time) are a distinct category. Extension (Ward & Mellor): for each normal event ask "must the system respond if this event does NOT happen?". [SRC] https://en.wikipedia.org/wiki/Event_partitioning
Honest gap: the sources I reached say each response is modelled as a DFD process/use case; the literal slogan "one process per event" is the standard reading but I did not find it quoted verbatim. Check the book before quoting.
Practical rule [SYN]: event table columns = Event | Type (external/temporal/"non-event") | Trigger data/time | Response (process) | Outputs | Stores touched.

### 1.3 Follow the document / follow the data
I did NOT find these exact phrases as a named technique. What is sourced: analysts often build a document-flow diagram first to see how documents move and to set the system boundary [SRC] https://cmps-people.ok.ubc.ca/bowenhui/310/8-DFD.pdf ; analysts often model the current physical system (forms, paper, files; processes named by people/technology), then logical, before the new system [SRC] https://www.cs.uct.ac.za/mit_notes/software/htmls/ch06s15.html , https://lucid.co/diagram/dfd/logical-vs-physical-data-flow-diagram . I use "follow the document" as a label for this [SYN]: ask for a real example (one actual order/form), then ask "where did it go next? who touched it? where was a copy kept? what was written on it?" Each hop = flow; each place a copy rests = store; each person/system outside = entity.

### 1.4 CRUD matrix (process x data store)
Matrix of processes against data/entities with C/R/U/D. Completeness heuristic: every entity should have at least one C, R, U and D; missing letters suggest a missing process; many C for one entity suggests duplicated data. [SRC, course page, heuristic not standard] https://condor.depaul.edu/jbernste/is315_CRUDmatrix.htm . CA Gen docs: matrix helps find gaps. A process must already be linked to data to appear, so a process touching nothing needs a separate check [SRC] https://ftpdocs.broadcom.com/cadocs/0/CA%20Gen%208%205-ENU/Bookshelf_Files/HTML/Tutorial/1460405.html  (snippet only), https://infocenter.sybase.com/help/topic/com.sybase.infocenter.dc38088.1610/doc/html/rad1232025833222.html
For DFD use [SYN]: write stores as columns, processes as rows. Empty "Create" column = who puts data in? Empty "Read" = who ever uses it? Empty "Delete" = retention question (how long do we keep it?). Student version: do not demand a D for every store; ask the retention question instead.

### 1.5 Data-store-first vs process-first [SYN, no source found for the contrast]
- Process-first (event list -> processes -> then ask what each remembers): good when interviewee is a worker describing duties; risk: stores forgotten.
- Store-first (ask "what do you keep records of?", list nouns/files/tables, then ask who writes/reads each): good for admin/record-heavy domains (school, clinic, shop); risk: invented stores nobody uses.
- Recommended order for the skill: boundary/entities -> events -> outputs ("what must come out?") -> stores -> fields -> exceptions -> engineering/security. Working backwards from outputs is a good cross-check on gray holes.

## 2. Ordered question bank
Rule for the skill: ask 1 group at a time, max 3-5 questions per message, always with an example answer offered as "e.g. ...", never as a leading choice (see section 3).
"Why" and "DFD element" columns are [SYN] unless a URL is attached.

### Block A - Scope and boundary (context diagram)
| # | Question | Why we ask | DFD element |
|---|---|---|---|
| A1 | In one sentence: what does this system do, and for whom? | Fixes purpose; every later process must serve it | Context-diagram single process name |
| A2 | What is part of the system you are building, and what is something that already exists or someone else's job? (e.g. do we build the payment processing, or call a bank?) | Inside/outside decides process vs. external entity | System boundary |
| A3 | What problem triggers building this / what goes wrong today? | Reveals the key flows and exceptions | Priority flows |
| A4 | Which 3-5 things must it do on day one? Which are explicitly out? | Keeps diagram at 6-9 processes (Wikipedia recommends 6-9, min 3) [SRC] https://en.wikipedia.org/wiki/Data-flow_diagram | Level-1 process list |
| A5 | Is this a new system, or replacing a manual/old one? | Decides current-physical-then-logical modelling (1.3) | Diagram type |

### Block B - External entities
| # | Question | Why | DFD element |
|---|---|---|---|
| B1 | Who or what gives the system information? (people, other systems, organisations) | Sources of data and of events | External entity -> inbound flow |
| B2 | Who or what receives information from it? | Every output needs a destination | External entity <- outbound flow |
| B3 | Are there other systems it talks to (bank, email, school portal, courier)? | Terminators can be systems, organisations, authorities [SRC] https://en.wikipedia.org/wiki/Data-flow_diagram | External entity (system) |
| B4 | Are there different kinds of user with different rights (customer, staff, admin)? | Different roles = different entities and flows | Separate entities |
| B5 | Is X a person who uses the system, or a thing the system stores records about? | Separates entity from store (common student error) | Entity vs. store |

### Block C - Events and triggers (event partitioning)
| # | Question | Why | DFD element |
|---|---|---|---|
| C1 | For each entity from block B: what does it do that the system must react to? (places an order, cancels, pays, asks for status) | External events come only from actors [SRC] event_partitioning | One process per event [SYN reading] |
| C2 | What happens automatically because time passes? (daily report, reminder 24 h before, monthly invoice, end-of-term archive) | Temporal events [SRC] | Process triggered by timer; the "clock" is not an entity in most notations [SYN] |
| C3 | What deadlines exist, and what must the system do if one is missed? | "Non-event" events [SRC] | Exception process |
| C4 | For each event: what arrives with it (data) so the system knows it happened? | Detection = data or time [SRC] | Inbound flow with name |
| C5 | What does the system do in response, in one sentence? | Defines the process | Process name (verb + noun) |
| C6 | Does anything change inside without a person asking, e.g. stock falls below minimum? | Internal-threshold triggers; usually become temporal/condition events [SYN] | Process reading a store |

### Block D - Data in flows (fields)
| # | Question | Why | DFD element |
|---|---|---|---|
| D1 | Can you show me a real form/receipt/screenshot/spreadsheet for this? | Document analysis gives true fields | Data-dictionary entry |
| D2 | What information is on it/in the message? List fields. | Each flow should carry one type of information [SRC] Wikipedia DFD | Flow label + dictionary |
| D3 | Which fields are required vs optional? Where does each come from? | Finds hidden inputs (gray hole check) | Flow contents |
| D4 | Which fields are calculated (total, due date, status)? From what? | Calculated field = transformation | Process inputs |
| D5 | Does the same data go to more than one place? | Splits into separate flows | Flow branching |

### Block E - Stores (what is remembered)
| # | Question | Why | DFD element |
|---|---|---|---|
| E1 | What records must the system remember after the event is over? | Persistence = store | Data store (plural noun) [SRC] |
| E2 | Who writes each, and who reads each later? | Each store needs in and out flows; avoid read-only/write-only stores [SRC] https://allannait.github.io/anap1525/dfd/rules.html | Flows to/from store |
| E3 | How long must it be kept? When may it be deleted? | Retention, legal reasons; completes the "D" in CRUD | Archive/purge process |
| E4 | Who may change a record after it is created, and is history kept? | Update vs. new version | Update flows |
| E5 | Where is this data kept today (paper, Excel, head of one employee)? | Finds hidden stores in current system | Store (physical) |
| E6 | What do you search by? | Lookup keys; reveals read flows | Read flows |

### Block F - Processes (transformations)
| # | Question | Why | DFD element |
|---|---|---|---|
| F1 | When X arrives, what do you check, calculate or decide before anything is saved or sent? | Finds real transformations vs. mere copying | Process |
| F2 | What rules decide the outcome (discounts, approvals, limits)? | Business rules go to process spec | Process description |
| F3 | Which of these needs a person's decision, which is automatic? | Boundary between system and actor | Process vs. entity |
| F4 | What do you need to have in hand to do that step? | Required inputs; catches gray holes | Process inputs |

### Block G - Exceptions
| # | Question | Why | DFD element |
|---|---|---|---|
| G1 | What if the payment fails/is refused? | Failure branches are often entire missing flows | Reject/notice flows |
| G2 | What if the customer cancels or changes the order, and when is it too late? | Reversal processes | Cancel process; updates/deletes to stores |
| G3 | What if an item is out of stock / data is missing or wrong? | Validation and back-order | Validation process; error flows |
| G4 | What if the same request comes twice? | Duplicates | Check against store |
| G5 | Who is told when something fails, and how? | Exceptions must reach an entity | Outbound notification |

### Block H - Outputs
| # | Question | Why | DFD element |
|---|---|---|---|
| H1 | What does each person/system need to receive from this system? (receipt, report, confirmation, export) | Work backwards: outputs define required inputs | Outbound flows |
| H2 | How often, and what is in each report? | Reports are temporal events + read of stores | Report process reading stores |
| H3 | Which notifications go out (email, SMS), triggered by what? | Notification = output to entity | Flow to entity |

### Block I - Current vs proposed; volumes
| # | Question | Why | DFD element |
|---|---|---|---|
| I1 | Walk me through the last real case from start to finish (who touched it, where it was written down). | "Follow the document" [SYN] | Current physical DFD |
| I2 | What is slow, error-prone, duplicated today? | Improvement target | Merged/removed processes |
| I3 | Which current steps will disappear, and which new things appear? | Current -> proposed | Logical DFD of new system |
| I4 | How many per day/month, peak times? | Sizing; separates batch vs real time | Annotations; batch processes |

### Block J - Security / engineering (threat-model style)
Context: Shostack's four questions: What are we working on? What can go wrong? What are we going to do about it? Did we do a good enough job? DFDs usually answer the first. [SRC] https://github.com/adamshostack/4QuestionFrame/blob/main/README.md , https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html . Model should show trust boundaries, flows, stores, processes, external entities [SRC OWASP]. Calls crossing a trust boundary usually need authn/authz; data crossing may need validation; Microsoft advises labeling DFD arrows with data types and transfer protocols; PII/PHI/PFI need closer scrutiny and regulation may restrict boundary crossing [SRC] https://www.microsoft.com/en-us/securityengineering/sdl/practices/secure-by-design , https://learn.microsoft.com/en-us/training/modules/design-solutions-secure-applications/4-evaluate-application-threats-threat-modeling . I did not find a published official "interview question list"; the questions below are my derivation [SYN].
| # | Question | Why | DFD element |
|---|---|---|---|
| J1 | Who is trusted, who is not? Where does control change (browser vs server, our network vs partner)? | Trust boundary | Dashed boundary line |
| J2 | How does each actor prove who they are? What may each role do? | Authentication/authorisation | Login process/auth store; role-labelled flows |
| J3 | Which data is personal or sensitive (names, address, ID, health, payment)? | Classification | Tag on flows/stores |
| J4 | Does any data leave the company/country or reach a third party (analytics, payment, email provider, cloud)? | Data egress | Flows to external entities; boundary crossings |
| J5 | What data comes in from outside and is untrusted? Is it validated where it enters? | Input validation | Validation process on boundary |
| J6 | Is sensitive data stored encrypted, who can read stores, how are backups/logs handled? | Store exposure | Store annotations |
| J7 | What would be the worst thing if this store/flow were stolen, changed or unavailable? | Prioritisation | Highlights on diagram |
| J8 | Who audits access/changes? | Accountability | Audit-log store |

## 3. Anti-patterns and adaptations

Sourced: leading questions bias answers (people agree with the question) and NN/g advises avoiding "because"; too many closed questions early hamper rapport, but closed questions are fine to confirm a single fact; a BA source suggests 7-10 high-level questions with follow-ups. A UTS study found 34 interviewer mistakes in 7 themes (question formulation, omission, order, communication skills, behaviour, customer interaction, teamwork/planning), e.g. no end-of-interview summary, no coherent order. [SRC] https://www.nngroup.com/articles/interview-questions-mistakes/ , https://par.nsf.gov/servlets/purl/10105610 (snippet-level reading), https://www.batimes.com/?p=3739 . The "too many at once" point has thin sources; the rest below is [SYN].

| Anti-pattern | Example (bad) | Fix |
|---|---|---|
| Leading | "You'll want email receipts, right?" | "What does the customer get after paying?" |
| Solution/UI first | "What should the order screen look like?" | "What information do you need to take an order?" (data, not screens) |
| Asking for step order | "What is step 1, 2, 3?" -> that gives a flowchart, not a DFD (a DFD shows data movement, not sequence/decisions) | "What comes in, what goes out, what is remembered?"; ask order only to find events |
| Question wall | 12 questions in one message | 1 block, 3-5 questions, then summarise what was heard |
| Double-barrelled | "Who orders and how do they pay?" | Split |
| Closed-only | "Do you have customers?" | Open then confirm with closed |
| Jargon | "What are the external entities?" | "Who sends you information or receives it?" |
| Premature decomposition | Asking field-level detail before boundary is agreed | Follow block order A -> J |
| No summary | Move on silently | Restate model-so-far after each block and ask "did I get this right?" |

### Adapting for a student project with a fictional company [SYN]
- The user (or the teacher) is the role-played interviewee. Ask the same questions, but when the user says "I don't know", offer 2-3 realistic example answers labelled as examples and ask them to pick or correct; record the choice as an assumption in an "Assumptions" list on the diagram page.
- If the brief (assignment text) exists, do document analysis first: extract nouns (store candidates), verbs (process candidates), people/systems (entities), then ask only about gaps.
- Keep to blocks A-H; add block J only if the assignment mentions security/GDPR or the user asks.
- Limit the first round to 5 questions; propose the context diagram early, then refine (draft-then-correct works better for beginners than a long interrogation).
- Teacher-grading hint: stay within notation required by the course (Yourdon/DeMarco vs Gane-Sarson) and level count; ask this explicitly at the start.

## 4. Validation after drafting

Rules from sources: black hole = process with input but no output; miracle (white hole) = output but no input; gray hole = inputs insufficient for the outputs (least standardised name); label all flows/processes; parent/child levels must balance (flows entering and leaving a level match the lower level); avoid read-only or write-only stores. [SRC] https://allannait.github.io/anap1525/dfd/rules.html (course page, not textbook). Balancing = flows match in meaning between parent and child [SRC, vendor page] https://skills.visual-paradigm.com/?p=635 . Wikipedia: each store needs at least one in and one out flow except external storage; each flow has at least one end at a process; store names plural nouns. [SRC] https://en.wikipedia.org/wiki/Data-flow_diagram . Entity-to-entity and entity-to-store flows directly are commonly disallowed in teaching material [SYN: not verified in the sources above; check course notation].

### Walkthrough questions to ask the user (or role-played client)
| Question | What it catches |
|---|---|
| "Take flow F. Where does this data come from, field by field? Is each field present at the process?" | Gray holes/miracles; conservation of data |
| "Process P: what is the output built from? Does anything come out that did not go in?" | Miracle/gray hole |
| "Who ever reads store D3?" / "Who fills it?" | Write-only/read-only stores; missing process |
| "What happens if [payment fails / item missing / user cancels / timer fires and nothing is due]?" | Missing exception flows |
| "Walk one real case (the one from I1) through the diagram with your finger. Does it get stuck?" | Dead ends, missing flows |
| "Is there something the system must send out that has no arrow?" | Outputs without source (compare to block H) |
| "Is there data entering that nothing uses?" | Pointless input, or missing process |
| "Does every event from the event list have a process? Every process an event?" | Event-process traceability [SRC event_partitioning: event table gives traceability] |
| "Fill the CRUD matrix: any empty C, R, U or D?" | Missing processes, retention |
| "Does each lower-level diagram have the same inputs/outputs as its parent process?" | Balancing |
| "Do two stores hold the same data?" | Redundancy |
| "Where does data cross a trust boundary? Is each crossing authenticated/validated?" | Security gaps (block J) |
| "Is this still a DFD? Do I see decisions/loops/order?" | Flowchart creep |

### Data-conservation check procedure [SYN]
For each process: list outputs' fields -> mark each as (a) copied from an input, (b) computed from inputs, (c) read from a store; any field with no origin = gray hole/miracle -> ask the user where it comes from. For each store: every field has an input flow that writes it, and at least one consumer reads it, otherwise ask why it is kept.

## 5. Source quality notes
- Strong-ish: IIBA blog, Wikipedia (Event partitioning, DFD, JAD, Event storming), OWASP cheat sheet, Microsoft SDL pages, NN/g.
- Weak (course notes/vendor): DePaul CRUD page, allannait.github.io rules, Visual Paradigm, Scribd/slideshare items. Used only for conventions, flagged.
- Not found: verbatim "one process per event"; "follow the data/document" as named technique; a published threat-model interview question list; any source on data-store-first vs process-first; double-barrelled-question evidence.
- Direct fetch of the IIBA page returned 403; its content here comes from search-result snippets. Broadcom (CA Gen), Sybase, NN/g, NSF, BA Times, UBC, UCT, Visual Paradigm and Microsoft pages were read only as search snippets, not fetched in full. Fetched in full: Wikipedia (Event partitioning, DFD), OWASP, DePaul, allannait.github.io.
