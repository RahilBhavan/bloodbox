# git

Reads repositories: `rev-parse`, `log`, `rev-list`, `status`, `diff` (which files, not the changed text), `merge-base`, `cat-file`, `ls-tree`, `ls-files`, `show-ref`, `symbolic-ref`, `hash-object`, and listing with `branch`, `tag` and `config`. The top of `main.blood` says what each supports. Everything that writes or needs a network is refused.

## How it works

- `kit/inflate.blood` undoes the compression. Objects are small, so its tables are small too and shrink further when a stream has only short codes. Meant for `gzip`, `gunzip` and `unzip` as well.
- Packs and their lists of names are mapped. A name is found by guessing its place, because names are spread evenly.
- Objects that others are made from are kept, up to 32 MB. The table for them starts small, because most commands need only a few.
- The kind of a changed object is that of the object it is made from. Each pack remembers it, so `cat-file --batch-check` walks every chain once.
- `log` keeps a small record of each commit and reads a commit's text again only when it is printed.
- `status` compares the times and sizes in the index with those on disk on up to 8 threads. Files are read only if these don't settle it.
- A folder that has the same object in both trees is never opened.

## What was tried

Rough timings on a busy machine, synthetic history of 10,000 commits and 10,000 files. They are not published results.

| Command | Speed compared with the original |
|---|---|
| `show-ref` | about 1.9x |
| `merge-base`, `rev-parse` | about 1.8x |
| `log`, `rev-list --count` | about 1.3x |
| `ls-files`, `status`, `ls-tree` | about 1.0x to 1.1x |
| `log -- path` | about 0.94x |
| `diff --name-only` | about 0.8x |
| `cat-file --batch-all-objects --batch-check` | about 0.75x |

Next ideas: undo the compression of commits ahead of time on several threads; `cat-file --batch-all-objects` on several threads; fewer system calls in `status` and `diff`.

The synthetic history has no commit-graph file. Real repositories often do after `gc`, and the original is then much faster at walking. Reading that file comes next, and the benchmark needs a history with one.

## What the checks missed

Reading real repositories, with only the number of differences written down, found what synthetic ones had not:

- A pack may hold bytes that aren't compressed. Reading only the start of such an object failed. Packs in the checks now mix all levels of compression.
- `--all` starts from the commits of other working trees too, and `refs/bisect` and `refs/worktree` belong to one working tree.
- `refs/stash` is always shown with its full name.

## Behaviour worth knowing

- `--all` takes references by name, then `HEAD`, then the other working trees in the order of the folder. This shows when commits have the same date.
- A submodule named in `cat-file --batch-check` prints `submodule` instead of `missing`.
- Renames in `status` can be between a deleted file and one that was only edited on disk.
- `config` and `hash-object` work outside a repository.
- If a pack's list of names is damaged, or is of the first version, `cat-file --batch-all-objects` stops with an error. The original prints a message, leaves the pack out and exits with 0.
