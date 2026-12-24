# sed

Supports every command, address and option except `--debug`, `--posix`, `--help` and `--version`, which are refused. Text is bytes, as in the C locale.

## How it works

- Regular expressions are those of `grep` (`kit/regex.blood`). What the groups matched is worked out by backtracking between the known ends of a match.
- Before a file with more than 1 MB left, the script is looked over (`spread.blood`). If no command carries anything from line to line, 4 threads take 32 KB each and print in order. The last lines are left to the ordinary loop, which knows about `$` and missing line ends.
- Each command outside a block has a cue: a regular expression, a line number or a range. Lines that no cue points at are copied or dropped in bulk, on one thread too. This stops for a while when most lines are pointed at.
- Scripts with `N`, `G`, `x`, `w`, `q` or a range that starts or ends with a regular expression use one thread.
- An empty regular expression is replaced by the last one used where the script leaves no doubt which that is.
- A group of short replacements for single bytes (`s/[aeiou]/<&>/g`) is written byte by byte without the matcher.
- Files written by `w` go out in pages of 4096 bytes when the script can read them back, because the original's buffer shows there.

## What was tried

Rough timings on a busy machine, 63 MB of synthetic text.

| Change | Effect |
|---|---|
| Threads and bulk copying | `s/[aeiou]/<&>/g`: 1306 ms to 165 ms; `s/ .*//`: 275 ms to 63 ms; `-n /xxmala/p`: 112 ms to 5 ms |
| Single bytes without the matcher | `s/[aeiou]/<&>/g`: 237 ms to 70 ms |
| Remember the states that a search can start in | `s/^[ \t]*//;s/[ \t]*$//`: 337 ms to 199 ms |
| Search for fixed text in single lines with overlapping blocks | `-n '/xx/,/ab/p'`: 141 ms to 85 ms |
| Collect what `w` writes | `s/a/b/w /dev/null`: 443 ms to 191 ms |
| Move short texts in blocks of 32 bytes | `$!N;P;D`: 149 ms to 105 ms |
| Make the large structures in place, take 32 KB instead of 64 KB | peak 1.9 MB to 1.3 MB |

Scripts that print most of the input are close to the cost of writing it: one thread takes 35 ms for `s/xxmala/found/`, two take 30 ms and four 37 ms. Next idea: a second thread that writes, for scripts that need one line after the other.

## Behaviour worth knowing

- `t` forgets a replacement when a new line is read, not when `D` starts again.
- With `-s` or `-i`, line numbers, ranges, the hold space and files read by `R` start over for each file.
- `R` never reads lines that were added after it saw the end of a file.
- `\u` and `\l` survive one empty part of a replacement, not two.
- Bytes above 127 become 255 when `\U`, `\L`, `\u` or `\l` changes them.
- `F` prints the next file's name once `$` was asked for on the last line of a file.
- In `(X){2,}` and `(X){2,3}`, rounds that match nothing don't count for the group. In `(X){2,4}` they do. `(|a)` works like `(a|)`.
