# uniq

Supports every option except `--help` and `--version`, in the C locale only: a character is a byte.

Measured on December 23, 2026 on the machine named in the result file, with other work running on it. Times are for 64 MB in which no two neighbouring lines are equal, so plain `uniq` prints all of it.

## What was tried

| Change | Effect |
|---|---|
| Find line ends 64 bytes at a time, compare lengths before text | Built in from the start |
| 4 threads. Each reads the line before its piece, so it knows whether its first line starts a group. Counts of groups that cross pieces are joined in order | Plain: 21 ms, original 89 ms. `-c`: 23 ms, original 105 ms |
| `--group` on threads too, since a gap depends only on the line before | 42 ms to about 21 ms |
| Buffers sized once instead of growing a little for each piece | `-c` peak memory 1.3 MB to 0.8 MB, the same in every run |

## Behaviour worth knowing

- `-D -u` prints all but the last line of each group, as the original does. Its manual doesn't say so.
- With `-z`, a newline inside a line separates fields like a blank.

## Floor

- Speed: writing 64 MB to a file in memory takes about 18 ms by itself, and plain `uniq` takes 21 ms.
- `-d -w 1` prints very little and takes 7 ms, against 61 ms for the original. Reading 64 MB on 4 threads is most of that.
- Startup: 0.17 to 0.18 ms, about the launch cost that the result file records.

## Next ideas

- `-D` still runs on one thread, because the first line of a piece can depend on more than one line before it.
- Read the UTF-8 locale.
