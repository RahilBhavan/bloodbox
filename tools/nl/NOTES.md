# nl

Measured on 64 MB of synthetic text unless it says otherwise.

## How it works

- Up to 4 KB of input is numbered on the stack. A pattern's state machine fits on the stack too, unless it is long.
- The number is kept as text and counted up in place, so most lines change one digit.
- Regular files over 4 MB go through `kit.relay` on 4 threads. Each piece of 64 KB is surveyed (which lines get a number, where sections start), passes the next number on in order, is written out at the same time as others, and is printed in order.
- `-l` above 1, numbers near the ends of the range and fields over 32 columns use one thread.
- `kit/regex.blood` handles patterns: a state machine built while it runs. With back references it only rules lines out, and backtracking decides the rest.

## What was tried

| Change | Effect |
|---|---|
| Four threads instead of one | 24 ms (`-bt`, four threads) against 54 ms (`-ba -l2`, one thread) |
| Pieces of 128 or 256 KB, 3 or 6 threads | no faster, up to 3 times the memory |
| Table rows as direct offsets, one dependent load per byte | `-bpne*dle`: 63 ms to 36 ms |
| Lists of the regex engine in fixed arrays instead of the heap | startup with a pattern: 0.34 ms to 0.21 ms |
| Memory for patterns only when the arguments may hold one | startup without a pattern: 25 µs less |
| Backtracking without the heap | `-bp\([a-z]\)\1$`: 340 ms to 250 ms |
| Mapping the output file instead of writing it | 13 ms instead of 21 ms for 72 MB in a separate test, but a full disk would crash the program. Not used. |

## Floor

Writing the 72 MB of output to a file in memory takes 21 ms by itself, on one thread or four. The original takes 115 to 220 ms for the simple cases, so about 5 to 10 times is the most this way of writing allows. `-bn`, `-ba` and the default are within a few ms of the floor.

## Kept from the original

- `-d ''` makes empty lines act as header marks, although the help text says it turns marks off.
- A one-byte `-d` replaces only the first byte of an earlier `-d`. After `-d ''` it also takes in the next argument, because the original writes over the end of the empty one.

## Different on purpose

The C library's matcher contradicts itself in two shapes. Random checks leave these out.

- A group that holds an anchor and is repeated by count. The original finds `\(^a\)\{2\}` in `aa`, though the second `a` is not at the start of the line. It does not find `^\(^a\)*$` there. Here an anchor always means the same.
- A back reference to a group that is repeated by count and can match nothing. The original misses matches that exist: `^\(a*\)\+\1b$` in `aaab`. Also, `^\(\(a*\)b\)*\2$` matches an empty line in the original but not here.
