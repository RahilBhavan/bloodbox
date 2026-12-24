# bloodbox

Rebuild the tools in `tools.csv` in Blood, one at a time, and push each one towards the goals in `docs/GOALS.md`. Read that file and `CONTRIBUTING.md` before working.

- Correct first, fast second. Never publish a benchmark for a tool that fails its checks.
- Don't look at other people's Blood rebuilds, Blood's own `apps/`, or GNU source.
- Never lower a goal, weaken a check or tune to the benchmark input. Publish misses.
- Destructive tools run only inside the sandbox in `check.py`, never on real files or processes.
- Never put `bin/` on PATH or replace a system tool.
- This repository is public. Keep private paths, logs, names and credentials out of code, fixtures and results. Inputs are synthetic.
- One commit per finished step. Keep `main` green.
- `NOTES.md` in a tool's folder holds what was tried, the measured effect and the current floor.
