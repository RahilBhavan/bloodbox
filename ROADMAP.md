# Roadmap

Order: `tools.csv`. Open tools get another turn after every tool has had one. Reasons and measurements are in each tool's `NOTES.md`.

| Tool | State | Goals reached | Next idea |
|---|---|---|---|
| `wc` | correct, open | startup, memory | `-L` on several threads |
| `head` | correct, open | memory | read and write on two threads |
| `tail` | correct, open | memory | count blocks on several threads for large `-n` |
| `cut` | correct, open | memory | let threads go on while their output waits its turn |
| `uniq` | correct, open | memory | `-D` on several threads |
| `nl` | correct, not measured yet | | output is near the write floor; see its notes |
| `tr` | correct, not measured yet | | one combined pass for `-cs` |
| `cat` | correct, not measured yet | | see whether plain copying can beat the kernel's one call |
| `sort` | correct except `--debug`, not measured yet | | `--debug`; measure `-m` on sorted files |
| `grep` | correct except `-P`, not measured yet | | context lines on several threads; `-o` with many matches |
| `sed` | correct except `--debug` and `--posix`, not measured yet | | a second thread that writes, for scripts that need one line after the other |
| `git` | correct for reading, except changed text in `diff`; not measured yet | | several threads for `log` and `cat-file`; read the commit-graph file |
| `rg` | correct for the options at the top of its source, not measured yet | | less waiting in the kernel between threads that walk folders |
| `ls` | correct, not measured yet | | read folders ahead on several threads for `-R` |
| `echo` | correct, not measured yet | | nothing left but process start |
| `mkdir` | correct, not measured yet | | nothing left but process start |
| `curl` | subset, correct for the options at the top of its source; not measured yet | | the progress meter; `bench.py` needs a server to measure against |
| `date` | correct, all options but `--debug`; not measured yet | | `--debug` |
| `cp` | correct, not measured yet | | copy several folders at once |
| `jq` | correct, not measured yet | | `NOTES.md` lists the few known differences; speed |
| `timeout` | checks pass, not measured yet | | check core dump races and measure signal setup |
| `printf` | C locale checks pass, not measured yet | | measure decimal conversion and small allocations |
| `rm` | sandbox checks pass, not measured yet | | measure per-file metadata cost and check deep trees |
| `test` | C locale checks pass, not measured yet | | separate expression parsing from file metadata costs |
| `find` | sandbox checks pass, coverage open, unmeasured | | check unusual regex dialects and measure metadata calls on name-only walks |
| `sha256sum` | checksum and verification checks pass, unmeasured | | measure digest and input time separately |
| `ps` | isolated checks pass, coverage open, unmeasured | | compare busy processes and defer account lookups |
| `sleep` | duration and elapsed-time checks pass, unmeasured | | measure zero waits against the launch floor |
| `awk` | interpreter checks pass, coverage open, unmeasured | | check separator edge cases and measure field splitting |

## What every tool can reuse

- `kit` keeps arguments, output and file opening off the heap. The first heap allocation costs about 0.12 ms, as much as launching the program.
- `kit.lanes` runs line-by-line work on 4 threads and prints in order. A tool implements `kit.Work` for the struct that holds its options, and `join` carries what crosses pieces. More threads were no faster and used more memory.
- Large buffers cost page clearing. Read one page first, then switch to a big buffer.
- Writing 64 MB to a file in memory takes about 18 ms by itself, so tools that print most of their input can't reach 10x unless the original takes over 180 ms.
- Option values and operands are quoted with `kit.quote_value`, file names with `kit.quote`. The originals use different rules for the two.
- `kit.relay` is `kit.lanes` for output that depends on how many lines came before, such as line numbers. `kit.flow` is for work on bytes that ignores lines and never makes the text longer.
- `kit/regex.blood` matches basic and extended regular expressions, for whole lines or places in them. `kit.Needle` finds a text, and `kit.Sieve` finds places by which bytes the first three may be. `kit.Inflater` undoes DEFLATE compression. `kit.Few` is a list that stays off the heap while it is short.
- `kit.Zone` reads time zones, `kit.Moment.put` writes dates in the formats of `date`, and `kit.compare_versions` orders names by the numbers in them.
- `kit.add_property`, `kit.has_property` and `kit.case_folds` know the Unicode 16 properties and which letters differ only in case.
- `kit.Mode` reads file modes as `chmod` does and says which bits they mention.
- Blood's own packages can be used: a tool names them in `package.blood`, `workspace.blood` grants what they need, `package.lock` pins them, and `./dev setup` fetches them.
- `cases/curl_server.py` is a web server for checks that need one.
- `READS_ONLY = True` in `cases/NAME.py` lets the harness run several cases at once, for tools that change nothing. `PREPARE` adds files to the folder that all cases share.
- A mapped output file would be faster than writing, but a full disk would crash the program.
- `bench.py` refuses to measure on a busy machine. A last argument `<{text}` in `BENCH` is standard input.
