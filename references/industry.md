# DFDs in industry (engineer mode)

Raw research with source tags ([V] read, [S] summary only, [U] unverified): `research/03-industry.md`. Do not attribute DFD practices to companies not listed here (no public evidence was found for Netflix, Uber, Shopify, Stripe, Meta).

## Where DFDs live today

- **Threat modeling** is the main use. Shostack's four questions (the Shostack paper itself is not verified; the OWASP cheat sheet lists the same four): *What are we working on? What can go wrong? What are we going to do about it? Did we do a good enough job?* The DFD answers the first.
  - **Microsoft SDL:** a simplified DFD of major components; **label arrows with data types and protocols**; draw **trust boundaries** (dashed, often red); calls crossing a boundary need authentication/authorisation, data crossing it may need validation; STRIDE is a common method but "may miss design flaws only attacker thinking catches"; a session is not done until work items exist. Microsoft Threat Modeling Tool (free, Windows) is still supported (not verified: a search summary).
  - **Larry Osterman (Microsoft):** "a good diagram is key to a good threat model"; draw **data flow, not code flow** (most common beginner mistake); start on a whiteboard.
  - **OWASP Threat Modeling Cheat Sheet:** DFDs are the most common way to model; show trust boundaries, flows, stores, processes, entities; maintain the model alongside the system; overview + component diagrams for big systems.
  - **AWS** Well-Architected SEC01-BP07: a model "such as a data flow diagram" plus written scope and assumptions; workshops draw a DFD before "what can go wrong" (not verified: search summaries only).
  - **GitHub:** teams prepare models in Microsoft TMT or OWASP Threat Dragon (APIs, trust boundaries, dependencies, stores, auth); reviews before major changes; models are audit collateral; end with action items.
  - **GitLab:** heavy diagram tooling was rejected as too costly for developers (the 2021 GitLab blog, read). Not verified: the handbook's DFD wording (components, interactions and the trust boundaries untrusted data crosses) and its advice to start from an existing architecture diagram; only search summaries were seen, because the handbook redirected to a login. The LLM agent that drafts a Mermaid DFD for human confirmation is also not verified.
  - **Thoughtworks (Fowler site):** "technical diagram" per feature, 15–30 min whiteboard sessions; start where data enters your boundary (UI, API, queues); product owner explains functional flows, developers the components.
  - **Google** design docs (Ubl): a *system-context diagram* plus prose, not a formal DFD; separate privacy and security reviews.
  - **EMC (2011, the only quantitative data found):** developers drew DFDs of 10–90 elements; level 1 usually enough, sometimes level 2; on level 3 the article says "We haven't needed to decompose to level 3"; annotated privilege, authenticated/encrypted flows, sensitive stores; analysed interactions rather than every element.
- **Compliance:**
  - **PCI DSS 1.2.4** asks for an accurate data-flow diagram of all account-data flows across systems and networks, kept up to date when the environment changes. Its guidance adds every entry/exit point (web, card-present, backups, paper) and a diagram that matches the network diagram; assessors check it by reviewing it and interviewing staff. (Not verified against the official text: read via a mirror; check before quoting.)
  - **GDPR Art. 30** records of processing are tables (purposes, recipients, transfers, retention). The UK ICO says they should be informed by a data-flow mapping exercise (not verified: a search summary).
  - **HIPAA:** a risk analysis must cover all ePHI. No diagram is mandated, but a DFD is the practical way to show the scope (not verified: search summaries; "the practical way" is a vendor view).
  - SOC 2 / ISO 27001: not verified.

## What industry adds to the classic DFD

| Addition | How to draw it |
|---|---|
| Trust boundary | dashed line/box around a zone (internet / DMZ / internal / third party / user device / admin) |
| Flow annotations | `Order (JSON, HTTPS, OAuth token)`; mark unauthenticated or plaintext flows |
| Data classification | tag flows/stores: Public / Internal / Confidential / PII / Card data / Secret |
| Stores | encryption at rest, backups, retention; "who can read" (not verified) |
| Metadata | owner and version (not verified); add a date and an approver if your organisation's process asks for them |
| Assets | highlight what an attacker wants |

What it drops: strict numbering and deep levelling (EMC, OWASP). Data dictionaries and balancing formalities are not mentioned by any source read; that is absence only (not verified). Custom icons (cloud provider symbols) are fine if a legend maps them to DFD element types.

## STRIDE per element (prompt, not a guarantee)

| Element | S spoofing | T tampering | R repudiation | I info disclosure | D denial of service | E elevation of privilege |
|---|---|---|---|---|---|---|
| External entity | ✓ | | ✓ | | | |
| Process | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Data store | | ✓ | ✓ (logs) | ✓ | ✓ | |
| Data flow | | ✓ | | ✓ | ✓ | |

The table is the commonly taught mapping, from the author's knowledge and not checked against a source (not verified). Whether Microsoft TMT applies it exactly was not verified either. Focus on **flows that cross a trust boundary** first. For each threat, record: element, threat, impact, mitigation, owner and a work item. EMC found STRIDE-per-element redundant at scale, and a short threat library worked better for developers.

## Process that works (a synthesis of the sources above, not one of them)

1. Scope one feature or service. Write the assumptions down.
2. Start from what exists: the architecture diagram, repo, API spec, IaC (Terraform or Kubernetes). Tools like threatcl, threatmap and OWASP SecOpsTM are said to draft a DFD from IaC (not verified: search summaries; not tested here). IaC shows topology, not business meaning (inference, not verified).
3. Trace from each entry point, interview the owners and confirm.
4. Draw the boundaries, annotate the flows, classify the data.
5. Ask what can go wrong (STRIDE or a threat library), then turn each answer into a work item.
6. Keep it alive:
   - store the model in the repo (Mermaid, or this skill's JSON model, or pytm/Threagile);
   - name an owner and a date;
   - refresh it on triggers: a new service, data path, trust boundary or third party.
   - Staleness is the main failure (vendor sources, not verified). A partial but current diagram beats a complete but stale one.

## Sizing guide

| Situation | Depth |
|---|---|
| Feature threat model | one diagram, 10–40 elements |
| Service / product security review | context + one level, sometimes a second level for the risky part |
| PCI scope | all account-data paths, entry to disposal, matching the network diagram |
| School / textbook | context + level 1 (+ level 2 for a complex process), full rules and dictionary |

The depths above are the skill's judgement, not from a source (not verified). The only number a source gave is EMC's 10–90 elements.
