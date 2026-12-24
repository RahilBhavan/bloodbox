# sort

Supports every option except `--debug`, `--help` and `--version`, which are refused.

## How it works

- Every line becomes 16 bytes: a 64-bit code that sorts like its first key, and its place and length. Numbers, months, versions and hashes have codes of their own. A bit says whether equal codes mean equal keys.
- Lines sampled from all over the text cut the result into pieces of about 256 KB. Eight threads sort the lines into pieces, then each thread sorts, copies and writes whole pieces in order. There is no merge at the end.
- A piece is sorted by dealing its codes out by their highest bits. The library's quicksort took about 150 ns a line, mostly on guesses that went wrong.
- Lines whose codes are equal go on where their first difference is, eight bytes at a time, or with the next key.
- `-c` checks pieces of a large file on several threads and stops at the first line out of order.
- `-m` reads 64 KB of each file at a time. Large files are first checked like `-c`. If all are in order, threads find their slice of the result in every file by halving, and merge it from there. Eight threads took more memory than the original, so it uses six. With `-s` or `-u`, lines whose keys are equal stay in one slice, however many there are.
- Up to 256 lines in less than a page stay on the stack.

## Behaviour worth knowing

- Everything is held in memory. The original moves to temporary files when the input is larger than its buffer, so it can sort files that don't fit in memory and this can't. `-S`, `-T`, `--batch-size` and `--compress-program` are checked and change nothing.
- With a huge `--parallel` the original runs out of memory. This uses 8 threads at most.
- With `-o` and `-m`, the result is held in memory, because the output may be one of the inputs.
- `-R` hashes 16 random bytes and the key with MD5. That was found by trying it against `--random-source`.
- `-g` compares numbers with the 64-bit fraction of the x87 format, as the original does.

## Benchmark input

The 64 MB text repeats a block of 20,000 lines 53 times, so every line ties with others. Changes are also timed on lines that are all different and on lines that start with a time stamp, so that nothing is fitted to the repeats. The input isn't sorted, so the `-m` benchmark shows merging on one thread.
