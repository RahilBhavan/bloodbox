# Roadmap

Order: `tools.csv`. Open tools get another turn after every tool has had one. Reasons and measurements are in each tool's `NOTES.md`.

| Tool | State | Goals reached | Next idea |
|---|---|---|---|
| `wc` | correct, open | startup, memory | `-L` on several threads |

## What every tool can reuse

- `kit` keeps arguments, output and file opening off the heap. The first heap allocation costs about 0.12 ms, as much as launching the program.
- Large buffers cost page clearing. Read one page first, then switch to a big buffer.
