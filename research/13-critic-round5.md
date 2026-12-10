# 13 - Independent critic, round 5 (2026-12-10, repo HEAD c09b7ab), condensed

Verified fixes OK: encrypted must be bool; LINDDUN rows; stories write-then-reply; text ids and empty names refused; Spanish lexicon; S11; BOM; generic process names; no mutation fixture crashes; examples round trip without loss.

Fixed after the report (commit 43bce64): one-line "1 Receber pedido" boxes read as processes when `--notation gane-sarson`; rounded entities next to processes stay entities (only entities on both sides make a process); children of swimlanes use absolute coordinates (zone found).

Still open:
1. Language detection on small hand-drawn pages: Portuguese labels can be detected as English. Fix: vote over all labels; print "language guessed: X, set --lang".
2. Stories accept a story whose first flow starts at a process output (reply before request). Fix: first flow must start at an entity or a store read.
3. threat-model profile: process "0" on an expands:"0" page gives B02 "parent diagram does not show" without a context page. Fix: skip B-rules for that profile without context.
4. "Pedido si hay stock" (Spanish condition not at the start) not flagged as control.
5. Not tested by the critic: 4-level models, Gane-Sarson valid model, coach dialogue, preview.py, layout on dense pages.
