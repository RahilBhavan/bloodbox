# bloodbox: everyday command line tools, rebuilt in Blood

[![CI](https://github.com/RahilBhavan/bloodbox/actions/workflows/ci.yml/badge.svg)](https://github.com/RahilBhavan/bloodbox/actions/workflows/ci.yml) [![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

bloodbox rebuilds the command line tools its author uses most, one at a time, in [Blood](https://github.com/anomalyco/blood). Each tool must first give the same output as the original. Then it chases goals chosen to be unreasonable: ten times the speed, half the startup time and half the memory. Most goals are still open, and the table shows the misses.

## Results

Each figure is how many times better bloodbox is than the original. **Below 1x means bloodbox is worse.** The figure is always the tool's worst benchmark, so one easy option can't hide a slow one.

<!-- results -->
| Tool | Speed (goal 10x) | Startup (goal 2x) | Memory (goal 2x) | CPU time | Goals reached |
|---|---|---|---|---|---|
| [`cut`](bench/results/cut.json) | 2.56x | 1.82x | 2.14x | 0.68x | 1 of 3 |
| [`head`](bench/results/head.json) | 1.42x | 1.73x | 4.53x | 1.42x | 1 of 3 |
| [`tail`](bench/results/tail.json) | 1.49x | 1.91x | 4.4x | 1.48x | 1 of 3 |
| [`uniq`](bench/results/uniq.json) | 4.09x | 1.87x | 2.22x | 1.08x | 1 of 3 |
| [`wc`](bench/results/wc.json) | 2.29x | 2.3x | 2.34x | 0.54x | 2 of 3 |
<!-- /results -->

Inputs are synthetic: 64 MB of text from a fixed seed, read from a warm cache. Each linked file has the machine, versions, options and raw medians. Speed is wall time. CPU time is listed next to it so that extra threads can't pass as efficiency.

## What it does

- Lists 149 target tools in [`tools.csv`](tools.csv). A folder in `tools/` means work has started.
- Compares each tool's output and exit code with the original.
- Benchmarks only tools that pass that comparison.
- Keeps a tool open until it reaches all three goals.

## How it works

Every tool is its own small Blood package in `tools/NAME`, on top of a shared package, `kit/`, for arguments, files and error messages. `./dev` compiles it to a static program with a pinned compiler in a container that has no network. `check.py` runs the tool and the original on the same files, with fixed cases and seeded random ones from `cases/NAME.py`. `bench/bench.py` alternates the two and records time, CPU and peak memory through a small C program.

## Run it

You need Linux on x86-64-v3, Podman, Python 3.10 or later, a C compiler with a static C library, and `curl`. Bubblewrap is needed to check tools that delete files or signal processes. The originals must be the versions named in the results; `./dev originals` builds a container that has them, and `./dev pinned wc` checks there.

```sh
git clone https://github.com/RahilBhavan/bloodbox && cd bloodbox
./dev setup        # download Blood 0.0.21, verify its checksum, build the image
./dev build wc     # compile to bin/wc
./dev check wc     # compare with /usr/bin/wc
./dev bench wc     # check, then benchmark
```

## Repository layout

- `tools/`: one folder per tool
- `kit/`: code the tools share
- `cases/`: what to check and benchmark for each tool
- `bench/`: the benchmark, its C timer and saved results
- `oracles/`: reference programs for tools that have no standard original
- `docs/`: goals and benchmark rules
- `toolchain/`: the compiler container

## Documentation

- [Goals and benchmark rules](docs/GOALS.md): what counts as reached, and what counts as cheating
- [Contributing](CONTRIBUTING.md)
- [Security](SECURITY.md)

## Scope and limits

- This is a learning and performance project. Blood is pre-alpha. Don't replace your system tools with these.
- Tools support the options listed at the top of their source, not every option of the original.
- Results come from one machine and will differ on yours.
- Independent work, not affiliated with Anomaly or the GNU project.

## License

MIT. See [LICENSE](LICENSE).

Part of [Rahil Bhavan's projects](https://github.com/RahilBhavan).
