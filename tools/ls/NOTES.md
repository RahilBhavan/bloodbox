# ls

Supports every option of coreutils 9.12 except `--help` and `--version`, which are refused.

## How it works

- `gather.blood` reads a folder and asks the kernel about each file only if an option needs more than its name and type. From 400 files on, 4 threads ask, each about its own part of the list.
- Plain lists of names go straight from the folder to the output, without a record for each file.
- Names are sorted by their first eight bytes as one number, and compared in full only when those are the same. Sizes, times, extensions and versions have such a number too.
- `kit/zone.blood` reads time zones, and `kit/time.blood` writes dates in the formats of `date`. The C library this is linked with reads some values of `TZ` in another way than the original's.
- Users and groups are looked up in `/etc/passwd` and `/etc/group`. Ones that only a directory service knows are shown as numbers.

## What was tried

Rough timings on a busy machine, 20,000 empty files in one folder, or 6,600 folders with 10,000 files.

| Change | Effect |
|---|---|
| Straight path for plain names | 10.7 ms to 6.5 ms |
| 4 threads ask about files | `-l`: 87 ms to 38 ms |
| Versions sorted by a number first | `-v`: 32 ms to 18 ms |
| One buffer for all folders, no loop check without `-L` | `-R`: 113 ms to 65 ms |

`-R` is mostly time in the kernel, a folder at a time.

## Behaviour worth knowing

- A line end in a name is shown as `?` even without `-q`, except with `--show-control-chars`, `--zero`, `--dired`, or `-w 0` in formats with several names on a line.
- Quotes get a column of their own in `-l`, `-C` and `-x` with the `shell`, `shell-escape` and `c-maybe` styles. Then a hyperlink begins inside the quotes. An operand that isn't there counts if its name needs quotes.
- With `-F` and `--file-type`, signs in names that could be taken for marks are quoted. With `-m`, commas are too.
- Columns: each takes at least 3, the last at least 1, and a line may be exactly as wide as asked.
- `\e[K` follows a coloured name if it goes over the end of a line. The original counts from after the last user or group there, and counts bytes.
- Colours need `LS_COLORS`, `COLORTERM`, or a `TERM` that `dircolors -p` lists. They turn tabs off.
- `-U` with one name on a line doesn't line up `-i`.
- `LS_BLOCK_SIZE` and `BLOCK_SIZE` set the unit for sizes even if their value is wrong.

## Different on purpose

- Security labels are always `?`. The machines that this was checked on have none.
