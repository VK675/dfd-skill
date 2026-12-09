# 11 - Independent skill critic, round 4 (control round, 2026-12-09)

Scorecard: checker 6 · theory 8 · coach 7 · elicitation 8 · readability 7 · robustness 6 · docs 7 · engineer 6 · generality 6 · competitiveness 7. Fresh JSON mutations 16 caught / 4 partly / 9 missed. Round-3 claims: 17 true, 6 partly (#6 #7 #10 #20 #21 #25).

## TODO (worst first) - not fixed yet (paused for the user's PSI work)
1. BLOCKER grade: Gane-Sarson drawn with plain boxes ("1<br>Оформить", "0<hr>АИС") → processes read as entities, 20 false errors; treat boxes labelled with a process number (0, 1, 1.1, P1) as processes; --notation for import/grade.
2. swimlane/container around the system read as a process → container holding shapes = boundary/zone.
3. unnumbered rounded box without a store read as entity → spread "process" label (rounded box linked to processes / between entities).
4. "encrypted": "no"/"false" strings silently = encrypted → parse or refuse non-booleans.
5. stride --privacy: LINDDUN rows empty → candidates (disclosure to processor, non-compliance DPA/transfer/retention, linkability, unawareness).
6. i18n: ru/es details English, "(the system)", "Code" header, tables for es/fr/de/it English.
7. lineage: approaches §2 says "marked uncertain" but code does not; tag unsure chains; no "calculated in" while uncertain feeders exist.
8. stories: "write record, then reply" order fails → after a store write keep the writing process in `at`.
9. import: start/end terminators (filled ellipse, Início/Fim/Начало) → note; no dangling notes for edges touching diamonds.
10. integer ids crash drawio/mermaid/metrics → coerce to str or refuse.
11. es lexicons: si/entonces (N10), hoja de cálculo/correo/archivo (N09), reloj/temporizador (T02).
12. N01/N06 vague: "Process", "Handle data", "Manage everything"; "Record reading" false positive.
13. N09 false positives "E-mail address", "API key rotation notice"; ru "Адрес электронной почты" missed.
14. ru plurals ("1 ошибок"); duplicate identical messages.
15. entities still mid-page on level 0 → stronger outer-ring penalty or docs fix.
16. context labels 26–28 px off their arrows; tall entity boxes → label-distance metric, cap entity height.
17. layout up to 150 s/page vs Bash 120 s default → docs: run in background / --budget 60 for drafts.
18. incomplete positions pass check → S-code.
19. empty entity name accepted → error.
20. event list replies (DGT, Комендант) → any entity flow answering a flow the process sent to it.
21. grade: internal ids E1, "2", "#2", "(the system)" leak.
22. Step 0 > 4 questions; Elicit "draft the context early" vs coach mode.
23. Threat Dragon offered as output, no exporter → add export or drop the option.
24. tables dictionary misses store flows.
25. UTF-8 BOM refused, Latin-1 traceback → utf-8-sig + friendly error.
Also: pt "data" = date in N07 (found on the user's PSI model: "Alteração de data").

## Questions to add
shapes used for processes/stores/boundary (teacher/student); dashed entity→entity flows allowed (SSADM)?; where approvals are enforced (gateway/policy vs prompt); existing controls (mTLS, WAF, DLP, rate limits); shared processes/stores between tenants; queues/caches/backups/replicas (hidden stores, PCI 1.2.4); controller/processor + DPA + location per third party; full-language reports (Claude translates details); points per code / rubric file; course table layout for dictionary/event list; quick draft vs minutes of layout.

## Ideas
1. Approval-dominance proof: every flow to a money/irreversible/external-write sink must be dominated by the human-approval node on all paths from untrusted sources.
2. Notation calibration for grading: learn style→kind from the teacher's template .drawio; per-shape confidence, uncertain shapes become notes.
3. Isomorphic error drills: each student's own error pattern as a 3-element exercise in a distant domain.
Competitors new: xDECAF (arXiv 2607.05913, constraint language over labelled DFDs); prompt-only Claude DFD skills (alunduil, jassics, randori).
