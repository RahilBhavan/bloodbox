# tr

Supports every option except `--help` and `--version`. Like the original, it works on bytes.

No timings are published yet: the machine was too busy to measure when this was written.

## How it works

- Every job is up to three steps in place: drop bytes, replace bytes, squeeze runs. Each step handles 32 bytes at a time.
- A step looks bytes up in a table of 16 rows, one for each upper half of a byte. Rows that change nothing are left out, so `a-z` to `A-Z` needs two lookups.
- Regular files over 4 MB go through `kit.flow` on 4 threads. Pieces are cut anywhere. If a piece starts with the byte that the one before ended with, and that byte is squeezed, its first byte is dropped when its turn to print comes.
- Up to 8 KB of input is handled on the stack.

## Behaviour worth knowing

- Options end at the first string.
- `-A` is accepted, though the manual doesn't mention it.
- A class in the second string must stand opposite `[:upper:]` or `[:lower:]` in the first. The original checks this up to one byte past the end of the first string, and no further.
- `[x*\063]` is not a repeat, because its digits are escaped.

## Next ideas

- Measure, then compare one combined pass with separate steps for `-cs`.
