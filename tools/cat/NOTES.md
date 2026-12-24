# cat

Supports every option except `--help` and `--version`. Like the original, it works on bytes.

No timings are published yet: the machine was too busy to measure when this was written.

## How it works

- Without options that change the text, the first page is copied by hand and the kernel copies the rest of a regular file.
- With them, one formatter copies 32 bytes at a time up to the next byte that needs care. It can stop and go on anywhere, so it doesn't matter where a read ends.
- Regular files over 4 MB go through `kit.relay` on 4 threads. A piece sees the two bytes before it, which tell whether the line before it is blank.
- An open line at the end of one file, and an unfinished one at the end of the last, are handled on one thread.

## Behaviour worth knowing

- Line numbers, runs of blank lines and a carriage return at the very end of a file all carry over into the next file.
- A file that is also the output is refused if the output is appended to, or if reading is behind writing. With both at the same place, `cat file 1<> file` copies the file onto itself. With `-n`, the original never ends in that case.

## Next ideas

- Measure. Plain copying is the kernel's work in both programs, so it can hardly be 10 times as fast.
