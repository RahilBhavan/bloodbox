# printf

The reference is the external coreutils command in the C locale. The rebuild handles all conversion letters listed by its help, plus F. It refuses help and version when either is the only argument.

## Implementation

Each pass through the format keeps two positions. Unnumbered fields consume arguments in order. A numbered field leaves that position alone but can increase the number of arguments skipped before the next pass. Width and precision can take numbered arguments too.

The integer reader recognizes decimal, octal, binary and hexadecimal input. It reports incomplete conversion while still printing the value it read. An explicit `\c` ends output with success even after a numeric diagnostic.

The floating reader keeps decimal digits and scales by exact powers of two before rounding to a 64-bit significand. A second rounding step produces the requested precision. Using an ordinary double here would lose the low bits printed by `%a`. The synthetic cases include hexadecimal halfway values, subnormals, decimal ties, and a seeded set of 1,800 decimal conversions. Extra zeroes beyond the terminating digits are written in blocks.

## Open

No measured floor yet. Benchmarking was refused on a busy host. Measure how much time a short floating conversion spends allocating and shifting digits. Very long decimal operands can still take many passes. Other locales are untested.
