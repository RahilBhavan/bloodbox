# Goals and benchmark rules

## The goals

| Goal | Target | Measured on |
|---|---|---|
| Correct | Same output and exit code in every check | `check.py` |
| Speed | 10x faster (wall time) | 64 MB input, median of 15 runs |
| Startup | 2x faster | One-line input, median of 200 runs |
| Memory | Half the peak | 64 MB input, highest of 15 runs |

These are chosen to be out of reach for many tools. Some may be impossible: a tool that already does almost nothing can't do it ten times faster. A goal is never lowered because it is hard. It stays open.

## When a tool is finished

A tool is finished only when it is correct and reaches all three goals in its worst case.

Work on an open tool goes in rounds. One round is: profile, name the biggest cost, change one thing, check, benchmark, then keep or revert. After three rounds in a row with less than a 5% gain, write down the measured floor in the tool's `NOTES.md` (what the remaining time is spent on and how that was measured), then move to the next tool. The tool stays open, and work returns to it once every other tool has had a turn or a new idea appears.

## What counts as cheating

- Spotting the benchmark's input, size, seed or path
- Saving results between runs, or leaving a process running in the background
- Skipping work that the original's output requires
- Changing inputs, options, rounds or goals to improve a figure
- Calling the original tool, or a C library that does the job
- Quoting wall time without CPU time when using more than one thread

## Reading a result

Gains under 5% are treated as noise. Run benchmarks with the machine otherwise quiet: `bench.py` refuses to measure when the load is above an eighth of the processors, and saves the load at the start in each result. Change the harness only to fix it, in its own commit, then rerun every published result.

Starting any process costs time and memory that no tool can avoid. Each result records it as `launch_only`: a static C program that does nothing, run the same way. Peak memory is read from `/proc` as the process exits, in runs of its own that aren't timed. Where the original takes less than ten times `launch_only`, as `wc -c` does, no program can reach the speed goal. The goal stays, and the result shows how close the tool came.

Output has a cost of its own too. Writing 64 MB to the benchmark's file in memory took 18 ms on the first machine (measured December 23, 2026 with a C program that only writes). A tool that prints most of its input can't reach the speed goal if the original takes less than ten times that.
