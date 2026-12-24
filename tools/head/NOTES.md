# head

Supports every option except `--help` and `--version`.

Measured on December 23, 2026 on the machine named in the result file, with other work running on it.

## What was tried

| Change | Effect |
|---|---|
| Find line ends 64 bytes at a time, write whole 128 KB blocks | `-n 1000000`: 26 ms, original 52 ms |
| `-c`: hand the bytes over inside the kernel (`copy_file_range`, else `sendfile`) | 20 ms for 50 MB, original 29 ms |
| `-n -1000`: read back from the end of the file to find the cut, then hand over | 26 ms, original 38 ms |
| Small input held in one page on the stack instead of the heap | `-n -1000` on one line: from 0.32 ms to 0.19 ms |
| Leave through `_exit`, 1 KB for arguments and 256 bytes for a path instead of 4 KB each | about 8% off startup |
| `--opt s`, `--opt z`, full link-time optimisation | 3% or less. Not kept |

## Floor

- Writing 64 MB to a file in memory takes about 18 ms with nothing else going on, so no program can print this input ten times faster than the original does.
- Startup: an empty Blood program takes about 0.15 ms and this tool 0.19 ms. The original takes 0.33 ms, so the goal needs 0.16 ms. What is left is reading the arguments, opening, reading and writing.
- Plain `head` on a big file takes 0.2 ms, about what an empty program takes. The original takes 0.4 ms.

## Next ideas

- One thread reads and finds lines while another writes: could approach the 18 ms.
