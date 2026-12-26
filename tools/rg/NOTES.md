# rg

Supports the options of ripgrep 15.2.0 except the ones listed at the top of `main.blood`, which are refused with an error.

## How it works

- `syntax.blood` reads the pattern, `automaton.blood` turns it into a state machine that is built while it runs. A second machine finds where a match ends, and a slower one with a list of threads takes over for looks around characters beyond ASCII, for groups, and when the state machine gets too large.
- A text that every match holds is looked for first (`kit.Needle`). Without one, a filter checks which bytes the first places of a match allow (`kit.Sieve`).
- A named file of 1.5 MB or more is searched by 4 threads in steps of 256 KB (`split.blood`). A step also reads the lines around it that context needs, and prints only its own lines. With `-U`, a step takes every match that starts in it, and the next step is searched again if one of them reached into it. This covers patterns that can match at most 100 line ends.
- Other files are read in blocks into one buffer. Only `-U`, and `--stats`, `--json` or `--stop-on-nonmatch` with some options, hold the whole file.
- Folders are walked by up to 12 threads. Each keeps the folders it finds and gives the oldest away when another thread has nothing to do.
- Ignore files make a chain of layers, one for each folder that has some. `glob.blood` matches the globs.

## What was tried

Rough timings on a busy machine: 64 MB of synthetic text, and 10,000 small files in 6,600 folders.

| Change | Effect |
|---|---|
| 4 threads for a large file, no copy of it in memory | `-c a`: 135 ms to 14 ms; memory 65 MB to under 14 MB |
| Context lines on threads | `-C1`: 62 ms to 6 ms |
| `-U` on threads, and only looking around needles | `-U -c 'xxmala [a-z]+\n'`: 58 ms to 6 ms |
| Threads keep their own folders instead of sharing one list | `--files`: 3,900 thread switches to 1,200, 18 ms to 14 ms |
| A table of open files for each thread | within the noise, left out |

Walking folders is nearly all time in the kernel: 10 ms of 58 ms on one thread are the tool's own. More threads add kernel time, because they wait for each other there.

## Behaviour worth knowing

- Patterns are wrapped in `(?:...)` and joined with `|`. One that was given before is dropped.
- After `-m N`, following lines that are due as context are still looked at, and those that match count and are printed as matches. Patterns with `\A` or `\z` and `--passthru` go line by line in the original and don't do this.
- When a file is read and not mapped, its first three bytes are read on their own to look for a byte order mark. If they hold a whole line, that line is searched by itself, which changes what `-v -m`, `\A` and NULs do.
- `-v -m N --stop-on-nonmatch` with context takes all lines after the limit if that was reached after the first group of lines.
- With `-U`, a pattern is run on the whole file only if it can match a line end or holds `^`, `$`, `\A` or `\z`. What is left after a match is then a text of its own, so `^` can match again.
- With `--crlf`, a line-by-line search leaves a plain `\n` on the line, so `^$` matches every line with `--passthru`.
- With several threads, files are kept apart by `\n` even with `--null-data` and `--crlf`, and what goes between them isn't counted in "bytes printed".
- A NUL standing alone in a pattern is an error, unless all branches are single characters that differ.
- Problems in the ignore files of one folder are one message. Problems in the ones above are told even with `--no-ignore-messages`.
- `--sort` with one thread forgets what it knew about folders above an operand when the next one is somewhere else, and tells their problems again.

## Different on purpose

The original contradicts itself or fails here. The checks leave these out.

- `-U -v -m N`, and `-U -m N` together with `-r`, `-o`, `-p`, `--json`, `--vimgrep` or `--color`: the original prints lines that don't belong there, or some twice, and can end with a panic.
- `-U` on UTF-16 text with one stray byte at the end: the original writes only a part of the replacement character if a buffer of 8, 128, 8192, 16384 or 32768 bytes happens to be full.
- In some patterns with several branches the original misses a match that starts late in a line. The checks add a second branch that never matches, which avoids it.

## Known differences

- `--stats` can count other bytes or lines for a named file with a NUL that is read and not mapped, with `-v` and a limit or context, if its first line has at most two characters.
- Which file comes first is chance with several threads, in both programs. The checks sort the lines.
