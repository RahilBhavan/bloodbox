# cut

Supports every option except `--help` and `--version`, in the C locale only: a character is a byte.

Measured on December 23, 2026 on the machine named in the result file, with other work running on it. Times are for 64 MB.

## What was tried

| Change | Effect |
|---|---|
| Find delimiters and line ends 64 bytes at a time, jump over the ones that don't matter | Built in from the start |
| Share large files between threads, 64 KB at a time, and print in order | `-d ' ' -f2`: about 9 ms, original 46 to 64 ms |
| Pieces of 64 KB instead of 32 KB | 15 to 25% faster |
| 4 threads instead of 8 | Same time within noise, half the CPU time, peak memory 0.8 MB instead of 0.9 to 1.6 MB |
| Buffers sized once instead of growing a little for each piece, and no larger than the output can be | Peak memory of the worst case from 1.5 MB to under 1.1 MB |
| `-w`: mark the first blank of each run in the same 64-byte masks instead of byte by byte | 34 ms to 9 ms |

## Where the original can't be matched

With every field deselected (`--complement -f1-`) and no delimiter in the text, coreutils 9.12 loses text at every 64 KB of input. A single line of 262,143 bytes comes out as 8,192 bytes. Here the text is printed whole. The checks for this case use inputs under 60 KB, where the original is consistent; its other oddities there are matched.

## Floor

- Speed: `-c 5-` prints most of its input. Writing that much to a file in memory takes most of the 19 to 24 ms by itself.
- `-b 1-10` takes 7 to 15 ms depending on load, against 27 to 67 ms for the original. Reading 64 MB on 4 threads is most of that.
- Startup: 0.17 to 0.18 ms, about the launch cost that the result file records.

## Next ideas

- Threads wait for their turn to print. Letting them start the next piece meanwhile needs a second buffer each, and memory has room for that.
- `-w` with `trimmed` still goes byte by byte.
- Read the UTF-8 locale.
