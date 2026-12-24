# Roadmap

Order: `tools.csv`. Open tools get another turn after every tool has had one. Reasons and measurements are in each tool's `NOTES.md`.

| Tool | State | Goals reached | Next idea |
|---|---|---|---|
| `wc` | correct, open | startup, memory | `-L` on several threads |
| `head` | correct, open | memory | read and write on two threads |
| `tail` | correct, open | memory | count blocks on several threads for large `-n` |
| `cut` | correct, open | memory | let threads go on while their output waits its turn |
| `uniq` | correct, open | memory | `-D` on several threads |

## What every tool can reuse

- `kit` keeps arguments, output and file opening off the heap. The first heap allocation costs about 0.12 ms, as much as launching the program.
- `kit.lanes` runs line-by-line work on 4 threads and prints in order. A tool implements `kit.Work` for the struct that holds its options, and `join` carries what crosses pieces. More threads were no faster and used more memory.
- Large buffers cost page clearing. Read one page first, then switch to a big buffer.
- Writing 64 MB to a file in memory takes about 18 ms by itself, so tools that print most of their input can't reach 10x unless the original takes over 180 ms.
- Option values and operands are quoted with `kit.quote_value`, file names with `kit.quote`. The originals use different rules for the two.
