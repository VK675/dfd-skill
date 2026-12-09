# 10 - Independent skill critic, round 3 (2026-12-09)

Scorecard: checker 6 · theory 7 · coach 7 · elicitation 7 · readability 8 · robustness 6 · docs 6 · engineer 5 · generality 6 · competitiveness 6.
Standard mutations 14/15, .drawio 4/5, fresh 15 caught / 1 partly / 10 missed / 1 false positive. Verification of research/09: #2 false (Gane-Sarson free ids not touching a store: support_agent recall 0.53), #3 partly (--offline without CLI exits 0 with "no Chrome"), #5 "any level" false, #18 partly.

## TODO (worst first)
1. import kind of dfdId shapes (rounded G-S process without store read as entity) → dfdKind style key; round-trip test over all examples.
2. partial dictionary split passes balancing → require every part ("partial split").
3. G01 GENERATED too broad (phone number, birth date, card number, postal code, pt "data") and check disagrees with lineage → one shared rule, only id/status-like fields.
4. E-rules ignore protocol/auth strings: HTTP/telnet/MQTT plaintext, auth "none" → plaintext protocol list, auth none = S/T candidate, T for flows into entities (actuators).
5. grade drops info notes (N01, N07, N09) → Names section + counts in class summary.
6. grade reference %: context process renamed → all flows miss → map process 0 regardless of name, match processes by number.
7. hand-drawn G-S store (rectangle "D1 | Pedidos") read as entity → label ^(D|DS|M|F)\d+ → store + note.
8. N01 misses "Route planning", "Fee calculation", "Invoice generation", "Pickup scheduling", "Record keeping"; flags "Customer registration"? (should flag) → final -ing/-tion/-ment noun when first word is not clearly imperative.
9. N10 false positive on pt "se" ("Pedido para se inscrever").
10. i18n: details English; "es" refused → translate templates or let Claude localise; accept es/fr/de with en rules.
11. taint: one path per source (setdefault); gateway hides direct injection → carry untrusted through processes, list every path.
12. E04/LLM06 noise on audit-log appends → append_only/audit store marker or log-named stores skipped.
13. orient crashes, writes without --write, undocumented.
14. preview --offline without CLI: false "no Chrome", exit 0.
15. layout/arrange/stories lack --rules (notation from rules file ignored).
16. context process id ≠ 0, two context diagrams: silent.
17. boundary member typo, element in two zones, ai unknown id: silent.
18. agents not installed for other users → README/install steps or "use the agent file as a general agent's prompt".
19. N09 misses parenthesised words "(PDF por email)".
20. grade: duplicate lines, '?1' ids leak, class examples cut mid-word.
21. event list: reply detection by name only → any entity flow answering a flow the process sent to it.
22. re-import of own files: page titles reported as free text.
23. G-S store name overflows into id strip.
24. stories still not "any level" (context story fails).
25. coach example domain = library (common assignment) → gym; Step 0 count; "an store".
Overclaims: approaches §5d (arXiv 2408.07537 is a 41-student pilot in a registered report), §1 G01 "safe" hides false negatives.

## Questions to add
Student: system = software only or whole organisation?; fixed list/sample answer from teacher?; which errors lost marks last time?. Teacher: do naming notes count, points per code?; anonymise names?. Engineer: irreversible/physical/financial agent actions?; where is model output rendered?; retrieval store shared between tenants, who uploads?; are prompts/completions/tool calls logged, how long?; what does auth mean per hop, any plain HTTP/MQTT inside?

## Ideas
1. Read agent tool manifests (MCP tool schemas with readOnlyHint/destructiveHint/openWorldHint) into agent→tool flows; CI diff fails on an unmodelled write tool.
2. Consequence classes on flows (money, hardware, broadcast) scaling E04 severity and human_approval needs.
3. Source-traced elements (brief line per element) → untraceable scope + brief coverage % in grade instead of name equality.

## Status after fixing (2026-12-09, night)
Fixed: 1 dfdKind + round-trip test for all examples · 2 B06 partial split · 3 one shared rule (record keys @, bare ids, status) for G01 and lineage · 4 E05 plaintext protocols, auth "none" understood, T/S candidates into entities · 5 grade Names section · 6 reference match keeps process 0 whatever its name, also by number · 7 hand-drawn "D1 | name" box = store + note · 8 English nominalisations (Route planning...) · 9 pt "se" · 10 labels/titles/legend/verbs for es fr de it; messages still English details · 11 every taint path, injection through gateways · 12 append-only/audit stores · 13 orient checks, --write · 14 preview --offline message + exit 2 · 15 --rules on layout/arrange/stories/orient · 16 S10 context id, S06 two contexts · 17 S01 zone/ai typos, S09 two zones · 18 README + agent fallback · 19 N09 brackets · 20 grade dedupe, hidden ?ids, word cut · 21 provider-like entities answer · 22 titles skipped on re-import · 23 G-S store width · 24 stories on every decomposition page · 25 coach domain, Step 0 wording, grammar. Overclaims fixed (approaches §1, §5d).
Open: full translation of message details; labels on zone borders; manifest import / consequence classes / source tracing (ideas).
Intake: U22–U24, T5–T6, E17–E21.
