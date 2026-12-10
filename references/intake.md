# Questions to ask the user (about the job, not the system)

`questions.md` interviews the *organisation* (what data flows where). This file is about the *person in front of you*: what they need, what they already have, which conventions they will be judged by, and how much help they want. Wrong answers here waste the whole session: a perfect DFD in the wrong notation, a drawn diagram a student had to draw alone, a threat model nobody can update.

## How to ask
- One message, 3 to 5 questions (as in `questions.md`), each with a default in brackets so "ok" is a valid answer.
- Read before asking: the brief, the course template, an existing diagram, the repo. Never ask what those answer.
- Ask the rest **when it becomes relevant** (marked *later*), not up front.
- Headless / cannot ask: choose the default, write it under **Assumptions**, continue.

## Tier 1: always settle (Step 0 of SKILL.md)

| # | Question (plain words) | Default | Changes |
|---|---|---|---|
| U1 | What is this for: understanding DFDs, an assignment, or a real system (design review, threat model, audit, onboarding)? | assignment if a course is mentioned, else real system | coach vs build vs engineer mode |
| U2 | How much should I do? **teach** (explain + quiz) / **coach** (you draw, I give hints) / **review** (you draw, I mark it) / **draft** (I draw, you correct) | coach for graded work, draft otherwise | the help ladder below |
| U3 | What do you already have: a brief, interview notes, a teacher's template or rubric, an old diagram, code? Send them. | nothing | document analysis first; fewer questions later |
| U4 | Which conventions does your course/team use: what is "level 0" (the context diagram or the first decomposition), circles or rounded boxes, which language for labels? | follow the template; with none, title pages by content ("Context diagram", "Diagram 0 – first decomposition") and record it; never infer the convention from the language: Lucidchart and Visual Paradigm call the context diagram Level 0 in English too | titles, shapes, language |

## Tier 2: ask when unknown and it matters

| # | Question | Default | Ask when |
|---|---|---|---|
| U5 | Who reads it: a teacher, your team, an auditor, a client? | teacher/team | before choosing detail and wording |
| U6 | How many levels are required, and which processes must be decomposed? | context + level 1 + one level 2 for the busiest process | before Build |
| U7 | Which tool will you open it in, or hand it in as: draw.io, Lucidchart, Visio, Miro, paper, a PDF/Word report, Markdown/GitHub? | draw.io + PNG | before output |
| U8 | Logical (what the system must do) or physical (who/what does it: apps, e-mail, Excel)? Current system or the proposed one? | logical, proposed | before naming flows |
| U9 | Is there a rubric or a list of mandatory items (data dictionary, process descriptions, minispecs, event list, one sentence per flow)? | dictionary + event list | before delivering |
| U10 | Does your course have house rules that differ from the textbook (stores on the context diagram, repeated entities allowed, store ids D1/F1/M1, numbering 1 vs 1.0, unnamed store flows)? | textbook rules | first review; ask instead of marking it wrong |
| U11 | How well do you know DFDs already: first time / did one before / use them at work? | first time if a student | explanation depth, examples |
| U12 | Deadline or time you have? | — | when the job is big; scope the help |
| U13 | Does your course allow AI help, and must you declare it? | assume limited: coach, and remind them to declare | graded work, before choosing the help level |
| U14 | Individual or group work? Which part is yours? | individual | group work: coach only their part |
| U15 | Does your teacher draw external entities on lower-level diagrams? One arrow per message, or grouped flows? Are dashed control flows (or a "Time" source) allowed? | entities drawn (marked * if repeated); one flow per message; no control flows | before level 1 (house rules, `control_flows_allowed`) |
| U16 | Must the names match another deliverable (ER model, use cases, class diagram, report text)? | yes if one exists | before naming stores and flows |
| U17 | Feedback form: all findings at once, the 3 most important first, or one at a time? | 3 first (coach reply format) | before the first review |
| U18 | Where will it be seen: A4 print, slide, screen? Black and white? | A4, must survive grayscale | before layout, not only at delivery |
| U19 | Will you hand in all levels, or only one page (e.g. level 1)? | all levels the brief asks for | scope of checks: a single page gets no context balancing (S03 is then only a note) |
| U20 | Does any step happen outside the system (payment at the bank, approval by another department, a phone call)? | ask per story | boundary; such steps are outside steps in `stories` |
| U21 | Is any store owned and filled by another system (a ministry database, the school portal)? | no | another system's data is an external entity you query, not your store (avoids a read-only store, R07) |
| U22 | Is "the system" only the software, or the whole organisation with its staff? | the software plus the work it automates; staff who only use it are entities | the most frequent boundary error: employees as entities vs processes |
| U23 | Did the teacher give a fixed list of processes or entities, or a sample answer? | no | what may be suggested; how to read `grade --reference` |
| U24 | What did you lose marks for last time? | — | which problems go first in the coach reply |
| U25 | Which shape do stores and the system boundary use: open bar, labelled box, or dashed container? Are external entities plain rectangles? | open bar for stores, dashed or solid box for the boundary, entities as rectangles | before drawing level 1; grayscale check (U18) |
| T1 | (teacher) Per-student reports, a class summary of common errors, or both? Rubric with weights? Your own reference model? | both; no weights | before `grade` |
| T2 | (teacher) In which language should the reports be, and will students read them directly? | the class language; written to be read by students | `grade --lang`, tone of the messages |
| T3 | (teacher) How do submissions arrive: .drawio, PNG/PDF, Lucidchart/Visio exports? | .drawio | `grade` reads .drawio/.json; images must be transcribed first (one by one, with the student's file name) |
| T4 | (teacher) Must names match the brief exactly, or are synonyms fine? | synonyms fine | how to read the reference comparison: exact names count; the near-match list shows synonyms and typos |
| T5 | (teacher) Should naming notes (noun process names, "dados", Excel) count, and how many points per code? | they count as notes, no points | how to read the Names section of `grade`; weights for a rubric |
| T6 | (teacher) May student names appear in the reports and class table, or anonymise? | anonymise before sharing | file names used as row names |

## Tier 3: engineer mode

| # | Question | Default |
|---|---|---|
| E1 | Scope: whole product, one service, or one feature/change? | one feature |
| E2 | Why now: new design, security review, compliance (PCI DSS, GDPR art. 30, ISO 27001, SOC 2), incident, onboarding? | design review |
| E3 | Which threat framework, if any: STRIDE, LINDDUN (privacy), PASTA, the team's own checklist? | STRIDE per element |
| E4 | What is the source of truth I may read: repo, OpenAPI, IaC (Terraform, k8s), architecture diagram? | the repo |
| E5 | Where will the diagram live and who owns it (repo path, wiki, threat-model tool)? Format: Mermaid in git, JSON model, draw.io? (Threat Dragon or TMT: export by hand; the skill does not import them) | Mermaid + JSON in the repo |
| E6 | Which data classes exist in your company (public / internal / confidential / PII / card data / secrets)? | PII, secret, card data, internal |
| E7 | What is out of scope (shared platform, identity provider, cloud provider internals)? | shared platforms as external entities |
| E8 | What are the crown jewels (the data or function whose loss hurts most), and who is the attacker: outsider, malicious tenant/customer, insider, compromised dependency? | customer PII and payments; outsider + compromised dependency | prioritises STRIDE rows |
| E9 | Does an LLM, agent or ML model sit in a data path? Where do prompts, retrieved documents, tool outputs and training data come from, and what can its output trigger? | ask whenever "AI", "model" or "agent" appears | new trust boundaries: prompt injection, poisoning, excessive agency (OWASP LLM Top 10) |
| E10 | Is there an existing threat model or DFD to update? What changed since: new service, third party, data class, boundary? | start fresh | delta modelling; `dfd.py diff old.json new.json` |
| E11 | Where do findings go (Jira, GitHub issues) and who owns each? | GitHub issues, owner = service owner | a session is done only when work items exist (Microsoft SDL) |
| E12 | Which jurisdictions and regulations apply (GDPR, HIPAA, PCI DSS, data residency)? | GDPR if EU users | classification tags, which crossings matter, art. 30 / PCI 1.2.4 views |
| E13 | (if E9) Which tools can the agent call, under which identity, and which of them change data or send messages? Does any write run without a person approving it? | read-only tools; writes need approval | LLM06 excessive agency; `human_approval` flags |
| E14 | (if E9) Who provides the model? Does the provider keep prompts (zero-retention, DPA, region)? | assume it keeps them 30 days | LLM02, LLM03, GDPR transfers |
| E15 | (if E9) Which content reaches the model's context: user text, retrieved documents (who can write them?), tool output, e-mails? | everything listed is untrusted | indirect-injection boundaries, `retrieval` stores |
| E16 | Should internal flows be covered too, or only boundary crossings? Which risk scale: likelihood × impact, CVSS, DREAD, the team's own? | crossings first, likelihood × impact (high/medium/low) | `stride --all-flows`; add a column for the rating |
| E17 | (if E9) Which agent actions are irreversible or move money, hardware or many messages (refunds, valves, bulk e-mail)? | treat every write as reversible only if it is logged and undoable | which `human_approval` flags are needed; severity of E04 |
| E18 | (if E9) Where is model output rendered or executed: HTML, markdown, SQL, shell, another user's screen? | shown to the same user as text | LLM05 improper output handling becomes concrete |
| E19 | (if E9) Is the retrieval store shared between customers/tenants? Who can upload into it? | shared, staff upload | LLM08 access control per document, LLM04 poisoning |
| E20 | (if E9) Are prompts, completions and tool calls logged, where, and for how long? | logged 30 days | PII at rest in logs, GDPR retention, a log store in the model |
| E21 | What does "auth" mean on each hop (user-delegated or service identity)? Is any hop plain HTTP/MQTT inside the network? | service identity inside, user session at the edge | `auth` and `protocol` values; E05 for plaintext hops |
| E22 | Do several customers or tenants share one process or store (one database, one service)? Who can read another tenant's rows? | shared, isolated by tenant id | cross-tenant disclosure; one store per tenant or a tenant column |
| E23 | Are there queues, caches, backups or replicas with copies of the same data? Where do they run and how long is data kept? | yes if the system has them; each copy is its own store | hidden stores (PCI DSS 1.2.4, GDPR art. 30 retention) |
| E24 | Besides the model provider (E14), which third parties process personal data for you? For each: is a DPA signed (controller/processor) and where is the data stored? | ask per processor; no DPA = a finding | GDPR art. 28 processors, transfers; `classification` and crossings |

## Checkpoint questions (during the work)

| When | Ask |
|---|---|
| After the context draft | "Is everything outside the circle really outside your system? Is anyone missing who sends or gets information?" |
| Before level 1 | "These are the events I found (list). Any that happen because time passes, or when something goes wrong?" |
| Before decomposing further | "Which process is the hardest to explain in one paragraph? That one gets a level 2." |
| Before delivery | "Paper size / slide / screen? Need a legend, page numbers, your names on it? Any data on it that must not be shared?" |
| After review findings | "Do you want all findings now, or the three most important first?" |

## The help ladder (answer to U2)

| Level | You do | You never do |
|---|---|---|
| teach | explain one idea, example from a *different* domain, 1–2 check questions | solve their case |
| coach | ask the next question, point at a rule, hint as a question | write their flow names or draw their diagram |
| review | run the checks, report where/why/how-to-fix | redraw it |
| draft | build the model and diagrams, list assumptions, ask them to correct | hide assumptions |

Move down the ladder only when the user asks. If a graded-work user asks for a draft, say once that it is their graded work and that you will not write the graded diagram; help at coach level instead (SKILL.md, Coach mode). If they say the work is not graded, ask U1 and U2 again and follow their answer.

## Why these questions (evidence)
- Level naming and notation differ between textbooks (DeMarco/Yourdon vs many Portuguese/Brazilian courses, Lucidchart) and are a common source of lost marks: `theory.md`.
- Requirements practice starts with stakeholders, purpose and existing documents before content (IIBA BABOK elicitation: prepare → conduct → confirm; document analysis first): `questions.md`.
- Engineer DFDs exist to be kept alive and to feed threat work items (Microsoft SDL, OWASP Threat Modeling Cheat Sheet): `industry.md`. Ownership and location (E5) decide whether that happens.
