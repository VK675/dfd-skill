# 08 - Independent skill critic, round 1 (2026-12-09)

Agent: `agents/dfd-skill-critic.md`, black-box + 40 planted mutations + competitor scan. Work files were in /tmp/dfd-skill-critic (temporary). Condensed report; status column filled in by the maintainer after fixing.

## Scorecard
checker 6 · theory 7 · coach 8 · elicitation 7 · readability 6 · robustness 5 · docs 6 · engineer 4 · generality 6 · competitiveness 7.
Verdict: best for levelled Yourdon/Gane–Sarson student DFDs with JSON as source of truth; weak for flat engineer threat models, draw.io round-trip, teachers marking many files, and several cheap rule misses.

## Problems (worst first)
1. blocker: `import` of its own engineer .drawio loses boundaries (zones read as entities) and flow annotations (labels with `[...]` → false B01/B03, N05).
2. flat engineer models (component ids, one level) → false S03/R12; need a threat-model profile.
3. import hardcodes lang pt + context-is-0 → N01 on every correct en/ru name.
4. unnumbered Gane–Sarson rounded process read as entity → wrong R01/R02.
5. check misses: noun process names, physical names (Excel, WhatsApp, Google Sheets), Clock entity, self-loop, flow touching the expanded parent, two diagrams expanding the same process, unused entity, loop/if labels.
6. duplicate JSON keys silently dropped; same id as entity and store → misleading B02.
7. context page not laid out/measured; overlapping labels on parallel context flows.
8. `stride` uses zone() not zone_of(); parent+child crossing flows duplicated.
9. N01 verb heuristic: wrong both ways (Monitor, Assess flagged; Inventory, Payroll accepted).
10. engineer annotations unchecked: plaintext PII across a boundary, crossing flow without protocol/auth, annotation balancing.
11. CRUD matrix has only R/W.
12. SKILL.md Step 0 ≠ intake U1–U4; layout step nested in step 4; dfd-viewer missing from file table.
13. intake U4 default "context-then-0 in en" contradicts Lucidchart / Visual Paradigm (they call the context diagram Level 0).
14. course conventions hard-coded (R10 always error, entities on child diagrams, unnamed store flows, numbering 1.0).
15. G01 noise on system-generated ids/status and on the context level.
16. misleading messages: flow 3 → 3.1, level skip 1 → 3.1, N06 text in Portuguese for en models, empty process name only info.
17. raw tracebacks on bad JSON / missing file; model-format example has // comments.
18. layout slow (≈1 min); metrics miss flows through foreign zones and labels on zone borders.
19. Mermaid: Gane–Sarson processes still circles.
20. `tables` event list per process, not per event; no ru locale.
21. legend lists stores on the context page; Gane–Sarson store id drawn with "|".
22. import: draw.io group containers → false "empty box" note.
23. `--diagram N` is a list index, undocumented.
24. `disable-model-invocation: true` blocks auto-trigger for public users.
25. preview.py needs network; no draw.io CLI fallback.

## Questions the skill should ask (added to intake.md)
AI-use rules of the course; individual vs group (which part is yours); entities on child diagrams / one flow per message; names must match ER/use cases; crown jewels + attacker; LLM/agent/ML in a data path; existing threat model to update (delta); where findings go + owners; jurisdictions/regulations; feedback form (all / top 3 / one at a time); teacher: per-student vs class summary + rubric weights; print/B&W/accessibility.

## Competitors (short)
OWASP pytm (+ izar/tm_skills: threat rules on attributes, LLM elements, staleness), Threat Dragon 2.x (rule engine STRIDE/LINDDUN/PLOT4ai), Threagile (YAML, risk rules), MS TMT / IriusRisk-ThreatModeler (templates), Visual Paradigm / Miro AI (generation), jgraph drawio-mcp (ELK + libavoid layout, offline export), iamcaominhtien/flow (balancing L2/L1), Code2DFD (DFD from Java microservice code, 93 % P / 85 % R), PILLAR (LLM + LINDDUN). Research: no published automated DFD balancing or grading; arXiv 2511.17515 (students reviewing AI output miss boundary errors 55 %, exceptions 55 %); arXiv 2408.07537 (a DFD alone did not improve threat validation → make the DFD produce threats).

## Ideas nobody offers
1. Rule profiles as data (course house rules, threat-model profile) obeyed by check/drawio/import.
2. Lossless model ⇄ draw.io round-trip (ids/attributes embedded) + drift diff.
3. Field tags in the dictionary (PII, card, secret) propagated through lineage → GDPR art. 30 table, PCI 1.2.4 list, classification balancing, concrete threats. Teacher `grade` over many files + class error histogram; "spot the error" drills by mutation.

## Author-research overclaims found
research/02 "every existing skill is build-only / nobody machine-checks" (flow does balancing); "no DFD MCP" (two exist now); "most Portuguese/Brazilian courses" rests on one source; industry.md states GitLab's LLM-drafted Mermaid DFD as fact although research/03 marked it [S] (not read).
