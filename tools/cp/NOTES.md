# cp

Supports every option of coreutils 9.12 except `--help` and `--version`, which are refused. Security labels are left to the system: `-Z` changes nothing, and `--context=X` warns as the original does on a system without them.

## How it works

- `main.blood` reads the options, `copy.blood` decides what may be replaced and walks folders, and `data.blood` moves contents.
- Contents are shared if the file system can do that. Otherwise the kernel copies them, or two calls do if the file has at most 16 KB.
- Files in a new folder aren't looked for first. Where sharing failed once, it isn't tried again for that folder.
- Names in a folder are taken by inode number, as in the original.
- Copying one small file doesn't touch the heap.

## Behaviour worth knowing

- Whether two names are one file depends on `-b -f -l -s -P -L` and `--remove-destination` together. The rules came from a table of all combinations for 19 pairs of names, which matches.
- A folder that meets its own copy stops everything that belongs to that operand.
- Two names count as the same place only if their folders are the same without following links, but the target folder itself is followed.
- Of `-n` and `-i`, the last one counts, and so does the last `--update`. If either says to skip a file, it is skipped.
- `cp -r DIR/.. TARGET` copies into `TARGET/.`, not beside it.
- With `-L`, `-H` or `-l`, the original can copy a folder into itself without end. This one says so and stops. The checks leave those commands out.
- Making fifos and copying links works without rights. Devices, and giving files to other users, weren't checked: that needs root.

## Tried

- Four threads that read and write parts of one large file: about 1.2x faster in memory for twice the processor time, because writes to one file wait for each other. Not kept.

## Floor

Rough timings on a busy machine, not published results: startup about 1.9x, 64 MB level, 8,000 small files level. Nearly all the time goes to the kernel making files and copying pages. Several folders at once is the next idea.
