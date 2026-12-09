# 09 - Independent skill critic, round 2 (2026-12-09)

Scorecard: checker 7 · theory 7 · coach 7 · elicitation 7 · readability 7 · robustness 5 · docs 6 · engineer 5 · generality 6 · competitiveness 6 (final version: lowered after checking STRIDE-GPT and Threagile READMEs). Mutations: 31 of 44 caught cleanly.

## TODO (worst first) - none fixed yet
1. blocker: `grade` crashes on one bad .drawio (ET.ParseError not caught) → catch ParseError/OSError per file, "unreadable" row.
2. threat-model .drawio round trip loses free ids (`?1`), names get id prefix, stores keep "ts | name" → read dfdId for processes, strip prefix/`|` header when dfdId present (flow_recall was 0.0).
3. preview offline gives an all-white PNG and says OK → detect blank/uniform PNG, treat as failure, fall back to CLI.
4. import: two processes both numbered 1 silently merged; duplicate mxCell ids drop shapes silently → notes.
5. stories: allow store reads into the current process, entity→entity hand-offs marked outside, replay at any level (now context-level stories fail once decomposed).
6. stride: no LLM/agent threats; internal flows absent → element `"kind": "llm"|"agent"` with OWASP LLM Top 10 candidates, `--all-flows`, untrusted-input → write-tool path threats.
7. grade top-3 in check order (S03/R12 before R01/R06) → pedagogical weights; S03 false error on single-page submissions (no context page).
8. messages and grade headings English only → localise pt/ru.
9. defaults: no lang → Portuguese titles; no levels → context-is-0; bad values accepted → default en + neutral titles ("Context diagram", "Diagram 0 – first decomposition"), reject unknown values.
10. ids written "1.0" or expands "2.0" → normalise N.0 → N or clear message.
11. layout 5 min on 36 flows, still 3 crossings, entities mid-page → time box + progress, periphery penalty for entities; fix docs time claim.
12. N09 also on store and entity names ("Folha Excel de moradas", "Portal das Finanças (API)").
13. Mermaid reserved ids (end, style, class, graph, subgraph) → prefix every node id.
14. loader: list-valued entities / top-level array tracebacks; `{}` passes → schema-validate, empty model = error.
15. `import --check` exit code 0 with errors → same as check.
16. E01: inbound crossing without auth should warn even with a protocol.
17. process names with "e/and/и" (several jobs) → note; "data/dados/данные" inside flow names → note.
18. tables event list counts replies as events → only entity inputs that start a chain.
19. diff text: accept "->", resolve "3.0", near-match hints.
20. theory: "no control flow" and "1.0 numbering" stated as universal (Dennis/Wixom/Roth draw dashed control flows; Kozar numbers as convenient) → soften + house rule `control_flows_allowed`.
21. 2-process decomposition: info note (theory.md says <3 adds little).
22. Step 0 asks 5 incl. U13 even in Learn mode → exempt Learn, fold U13 into U1.
23. cosmetics: footer repeats system name when title = system; label on zone border; G-S store id drawn with "|" not a divider.
24. R13 message says "process" for an entity self-loop.
25. research/02 lines 24, 26 still stale (no DFD MCP / nobody combines); research/01:3 vs theory.md source attribution (books cited, only web + memory used) → say so.

## New questions to add to intake.md
Agent tool permissions / write actions without human approval; LLM provider retention (zero-retention, DPA, region); untrusted content reaching the model (indirect injection); student scope (all levels or one page); control flows allowed?; teacher report language; submission formats (.drawio, PNG/PDF, Lucid/Visio); name matching exact or synonyms; external steps outside the system; engineer scope (internal flows?) + risk scale (likelihood×impact, CVSS, DREAD); stores owned by another system.

## Ideas
1. Taint lineage for AI systems: trust/classification labels per field through lineage (untrusted text → prompt → tool call → store write), report "untrusted data reaches a write with no validator or human".
2. Executable stories: replay with store state and field tokens; export stories as acceptance tests / Gherkin.
3. Personalised drills after grade: each student's top mistake transplanted into a neutral domain, localised.

Competitors: OWASP pytm (LLM/Agent elements, LLM01–10, 115 threats), Threat Dragon 2.6 (PLOT4ai), Threagile, STRIDE-GPT (OWASP LLM Top 10 + agentic top risks, draw.io editor parsed for components/boundaries, DFD from text or image, attack trees, DREAD, repo analysis), Threat Thinker (DFD from image), VP/Miro AI, jgraph drawio-mcp, flow skill. Academic: arXiv 2511.17515 (104 student corrections of AI DFDs: structural 30 %, completeness 27 %, semantic 26 %, notation 15 %).
Confirmed fixed from round 1: #2 #3 #4 #5 #6 #8 #10 #12 #13 #16 #19 #21 (#23 docs). Partly: #1 #7 #9 #11 #17 #18 #20 #22 #25.

## Status after fixing (2026-12-09, later)
Fixed: 1 grade survives bad files · 2 threat-model round trip (recall 1.0) · 3 blank PNG = failure, CLI fallback, exit 2 · 4 duplicate numbers / cell ids noted · 5 stories: side reads, outside steps, any level · 6 "ai" kinds, OWASP LLM candidates, E04 taint path, --all-flows, support_agent example · 7 teaching-weight ranking, S03 info without context · 8 pt/ru headlines + localized check/grade headings (details still English) · 9 neutral titles default, lang en, validation on load · 10 "1.0" ids normalised · 11 layout time box (150 s) + progress + entities outside · 12 N09 on stores/entities · 13 Mermaid id prefix · 14 schema validation, empty model error · 15 import --check exit 1 · 16 E01 inbound without auth · 17 N11 several jobs, N07 "data" inside names · 18 event list replies (request-like flow) · 19 diff arrow lines, number aliases, near matches · 20 control_flows_allowed + softened theory · 21 info for 2-process split · 22 Learn mode skips Step 0, U13 folded into U1 · 23 G-S divider line, footer repeat (label on zone border: open) · 24 R13 by element kind · 25 research dated/corrected, theory sources honest.
Extra: N12, N13 (pt/ru), S08, D04. Intake: E13–E16, U19–U21, T2–T4.
Open: labels on zone borders; full message translation (only headlines); W default in CRUD when no hint; dense layout 1 crossing within budget.
