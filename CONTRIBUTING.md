# Contributing

1. Pick a tool from `tools.csv`. Run `./dev new NAME`.
2. Add `cases/NAME.py` before tuning: `CHECKS`, a seeded `random_case`, and `BENCH`. `check.py` explains the notation. Checks compare exit code, output and error text. For a tool that keeps running, add `SCENARIOS` that change its files while it runs (see `cases/tail.py`).
3. Run `./dev build NAME`, `./dev check NAME`, `./dev test NAME` and `./dev lint NAME`.
4. Run `./dev bench NAME`, then `./dev table`.
5. Open a pull request with the results before and after. Include results that got worse.

**Work from documentation, not source code.** Use manual pages, POSIX and observed behaviour. Don't read or copy the source of GNU tools, which are GPL-licensed, or of other Blood rebuilds. This keeps the MIT license sound.

You may use Blood's standard library. A tool that relies on one of Blood's packages for its main job must say so in its `NOTES.md`.

Contributions are licensed under MIT. Read [the benchmark rules](docs/GOALS.md) first.
