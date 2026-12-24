# tail

Supports every option except `--help` and `--version`. Seconds must be decimal; the original also takes hexadecimal.

Measured on December 23, 2026 on the machine named in the result file, with other work running on it.

## What was built in

| Choice | Effect |
|---|---|
| Read the last page first, then go back 64 KB at a time to find the line | Plain `tail` on 64 MB: 0.17 ms, original 0.36 ms |
| Hand the rest over inside the kernel once the place is known | `-n 1000000`: 33 ms, original 57 ms. `-c 50000000`: 21 ms, original 30 ms |
| Input from a pipe: drop what can't be in the end each time the held text doubles | Not benchmarked |
| Following: the kernel reports changes (inotify), and a look after each pause catches the rest | Not benchmarked. Same output as the original in every scripted scenario |

## Behaviour worth knowing

- After a read error on a folder, `-c` sometimes gives up on the remaining files. The original does so when the file system can find the end of a folder (btrfs can, tmpfs can't). This tool asks the same question.
- With a name to follow whose folder doesn't exist, both fall back to looking after each pause.

## Floor

- Speed: `-n +1000` prints the whole 64 MB. Writing that much to a file in memory takes about 18 ms by itself, against 37 ms for the original.
- Startup: 0.17 to 0.18 ms, about the launch cost that the result file records (0.19 ms). The original takes 0.34 to 0.37 ms, so the worst case swings around 2x. Reading the arguments from `/proc` is about 0.013 ms of it.

## Next ideas

- `-n 1000000` spends about 10 ms finding the place. Several threads could count blocks at once.
