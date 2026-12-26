# echo

Supports every option of coreutils 9.12 except `--help` and `--version`, which are refused where the original knows them: as the only argument.

## How it works

Arguments are read from `/proc/self/cmdline` into a buffer on the stack, and the output goes through another one of 4 KB, so nothing uses the heap. There is one read and one write.

## Behaviour worth knowing

- With `POSIXLY_CORRECT` set, options count only if the first argument is `-n`. Then `-E` changes nothing, because escapes are always read.
- `\0` takes up to three more digits, other octal escapes up to three in all. Values over 255 lose their top bit.
- `\c` ends the output at once, without a line end.

## Floor

The run time is that of starting a process. There is no input to be faster on, so only startup says anything here.
