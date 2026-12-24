# wc

Supports `-l`, `-w` or `-c` with one file.

- December 23, 2026: first version. It reads the whole file into memory and looks at one byte at a time, even for `-c`. The known costs are the full read (memory, and all of `-c`) and the byte loop (`-l`).
