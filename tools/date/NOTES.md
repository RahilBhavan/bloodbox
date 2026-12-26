# date

Supports every option of coreutils 9.12 except `--debug`, `--help` and `--version`, which are refused. Names of days and months are those of the C locale.

No check sets the clock. `-s` and the operand `MMDDhhmm` are written from the manual page and were never run against the original.

## How it works

- `kit/when.blood` splits a date text into tokens and reads them by hand, one item at a time: dates, times, zones, days of the week and shifts such as `3 days ago`.
- `kit/zone.blood` reads the zone files and rules such as `CET-1CEST,M3.5.0,M10.5.0/3`. The C library this is built with reads `TZ` in its own way, so it isn't used.
- `kit/time.blood` writes the formats. `ls` uses it as well.

## Behaviour worth knowing

- The day of the week is applied first, then years, months and days, and hours, minutes and seconds last.
- A signed shift right after a number can't be followed by `ago`: `Feb 2 1999 - 1 week ago` is invalid.
- After `T`, an hour alone needs an offset: `2026-12-25T01+02` is valid, `2026-12-25T01` isn't.
- Summer time rules don't apply before 1970.
- A conversion that makes no sense is shown as it was written, padded to its width.
- `%-N` alone shows nine digits, but `%-3N` drops zeros at the end. `ls` drops them in both.
- `%Y` has at least four digits, but the year in `%c` has no zeros in front.

## Floor

The run time is that of starting a process and reading one zone file, so only startup says anything here.
