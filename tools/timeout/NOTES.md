# timeout

Supports coreutils 9.12 options except help and version. The checks use synthetic commands under process isolation. Never run signal tests against existing processes.

The parent blocks signals and waits for a signal or the remaining time on a monotonic clock. It checks the child's status before each wait. In the usual mode it verifies that it leads its own process group before starting the child. In foreground mode it signals the child alone.

A positive interval that underflows must still start a timer. Treating it as zero let a command run to completion with `1e-400`. The duration reader now keeps that case distinct from `0e-400`.

Command lookup uses a stack buffer for short search paths and reads the full value into a larger buffer when needed. The checks include a search path longer than the first buffer and a text executable without a shebang.

## Open

- A second signal can race with a core dump. Earlier comparisons with a 50 ms grace period sometimes reached KILL before the dump completed. The regular checks exercise escalation with signals that do not dump core. Core dump timing remains unverified.
- No measured floor yet. The benchmark runs the same reader under each wrapper with a disabled timer. Its wall time includes the child, but the peak memory sample covers only the wrapper. Measure the cost of querying signal dispositions before changing that loop.
