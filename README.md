# dfd - a Claude skill for Data Flow Diagrams

Teaches, interviews, builds, checks and reviews DFDs (context diagram, levels, balancing, data dictionary), for students and engineers (trust boundaries, STRIDE/LINDDUN, LLM/agent threats). Everything runs on Python 3.9+ standard library.

## Install
```bash
git clone https://github.com/VK675/dfd-skill.git ~/dfd-skill
ln -s ~/dfd-skill ~/.claude/skills/dfd                 # the skill
mkdir -p ~/.claude/agents
for a in ~/dfd-skill/agents/*.md; do ln -s "$a" ~/.claude/agents/; done   # optional helper agents
```
Then type `/dfd` in Claude Code. `SKILL.md` sets `disable-model-invocation: true` (the skill runs only when called); remove that line if Claude should pick it up on its own.

Rendering previews (`scripts/preview.py`) needs Chromium (or Chrome) and network for viewer.diagrams.net, or the draw.io desktop CLI (`--offline`).

## Try it
```bash
python3 scripts/dfd.py check examples/biblioteca.json
python3 scripts/dfd.py drawio examples/webshop.json -o webshop.drawio
python3 scripts/dfd.py stride examples/support_agent.json
python3 -m unittest discover -s tests
```
Commands: `python3 scripts/dfd.py -h`. Start reading at `SKILL.md`; rule codes are in `references/rules.md`; the skill's own methods in `references/approaches.md`.

## Tests
- `python3 -m unittest discover -s tests` checks the scripts (the checker, drawing, layout metrics, round trips, the preview's call to the draw.io CLI through a stand-in) and the layout of `evals/`.
- `evals/` holds behaviour test cases in skill-creator's layout (prompt, case, grader statements). The unit tests only check their files. Grading a case means running the model with the skill, which is billed and uses subagents or Claude Code; it is not part of the test suite.
