# grep

Supports every option except `-P`, `-V`, `--help` and `--version`, which are refused. Text is bytes, as in the C locale.

## How it works

- Input is read in blocks of 96 KB, like the original. This shows: lines before the first block with a NUL are printed, then the file counts as binary.
- Regular files with more than 1.5 MB left are searched on 4 threads, a block each, and printed in order. `-m` and context use one thread.
- A text that every match holds is looked for by its two rarest bytes, 64 places at a time (`kit/needle.blood`). Only the lines found go through the pattern.
- Without such a text, a filter checks which bytes the first three places of a match allow, 32 places at a time (`kit/sieve.blood`). It turns itself off if it stops too often for nothing.
- The pattern itself is a state machine built while it runs (`kit/regex.blood`). With back references it rules lines out, and backtracking decides the rest.
- Inputs under 32 KB stay on the stack.

## What was tried

Rough timings on a busy machine, 63 MB of synthetic text.

| Change | Effect |
|---|---|
| State machine knows what a back reference can match, instead of allowing anything | `\(e\)\1`: 179 ms to 15 ms |
| Backtracking writes down changed groups instead of copying all | `^(.)(.).*\2\1$`: 3968 ms to 304 ms, together with the two changes below |
| No check for empty rounds in loops that can't have any | part of the line above |
| A pattern that starts with `^` is only tried at the start of a line | part of the line above |
| Filter on the first three bytes | `needle\|thread\|haystack`: 27 ms to 7 ms; `[aeiou]{3}`: 23 ms to 7 ms |
| Filter also when the only fixed text is one byte | `(ab\|cd)x\1`: 25 ms to 6 ms; `[0-9]`: 45 ms to 5 ms |

## Behaviour worth knowing

- `-w` with `-x` takes the end of the line as part of the match, which shows with `-o` and `--color`. Several plain texts don't.
- Matches (`-o`, colours) follow the C library's reading of a pattern, chosen lines follow another. They differ for repeated anchors, braces after nothing, and ranges with `-i`.
- After a read error, `-c` still prints a count and `-L` still lists the file.
- `-l` with `-m` reads on and may still say that a file is binary.
- `-R` reads pipes and devices inside folders, `-r` doesn't.

## Different on purpose

The original contradicts itself here. The checks leave these out.

- Back references to a group that holds a repeat and is repeated itself, such as `(a+){2}\1`: the original misses matches that exist. Of 216 tries for each of 13 forms of repeat, none differed for `*`, `?`, `{0,1}` and `{1}`, 14 to 23 for the other counts, and 109 for `{0,2}`.
- `(^a|b)+` with `-o`: the original chooses the line `bab` and then prints no match.
- `(\<a)+` with `-o`: the same happens for the line `aa`. Random checks still try such patterns, so a run with many rounds can meet it: it was the 1 difference in 45,482 checks (seeds 91 and 92, 6,000 rounds each).
- `\B\<` can never match. Inside a repeated group it makes the original miss other matches with `-o`.
- An unmatched `)` in an extended pattern together with `-x` or `-w`.
- Some odd patterns with nested empty repeats end the original with `program error`.
