# wc

Supports every option except `--debug`, `--help` and `--version`, in the C locale only.

All figures below were measured on December 23, 2026 on the machine named in the result file, with other work running on it.

## What was tried

| Change | Effect |
|---|---|
| Static program (musl) instead of dynamic | an empty Blood program starts in 0.16 ms instead of 0.32 ms |
| Ask for the size instead of reading, for `-c` and `-m` | from 36 ms to 0.2 ms |
| Arguments from `/proc/self/cmdline` into a stack buffer, no heap | saves about 0.12 ms per start. Blood's allocator reads the whole environment (10 KB here) on first use, about 0.08 ms of that |
| First read into one 4 KB page, the 128 KB buffer only for files that fill it | avoids clearing 32 pages for small files |
| 64 bytes at a time with AVX2 masks for lines, words and width | `-w` from 77 ms to 10 ms, `-L` 16 ms |
| Buffer of 16, 32, 64, 128 or 256 KB, one thread, `-l` | 9.4, 8.2, 8.2, 7.6 and 7.9 ms. Kept 128 KB |
| 4, 8 or 16 threads for files of 8 MB or more, `-l` | 3.5, 2.8 and 3.0 ms, against 8.0 ms with one. Uses about 1.6 times the CPU time. Kept 8 |
| Read buffer per thread of 64, 32 or 16 KB | peak of 1.3, 1.1 and 1.0 MB, no change in time. Kept 16 KB |
| `--opt 3`, full LTO, leaving through `_exit` | within noise. Not kept |

## Floor

- `-c`: the original needs about 0.5 ms and launching an empty static program takes about 0.17 ms, so 10x can't be reached by any program. This tool takes about 0.2 ms.
- `-l`: almost all the time is the kernel copying 64 MB out of the page cache. The original already counts with AVX-512, and one thread only ties it.
- Mapping the file instead of reading it would avoid the copy. Not used: a file cut short while it is being counted would crash the program, where the original still answers.

## Next ideas

- `-L` on several threads: each share needs its width up to its first line end.
- Read the UTF-8 locale.
