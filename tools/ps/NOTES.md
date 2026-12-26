# ps

The Linux reader takes process IDs from the numeric entries under `/proc`. Each row uses the task's stat and status files. A command name can include spaces and closing parentheses, so parsing starts after the last closing parenthesis. Thread views enumerate each process's task directory. Quick selection uses the given PID order and visits only those IDs.

## Checks and limits

Checks run serially in a private PID namespace. Otherwise a comparison can see another copy of ps in the process list. PID 1 supplies stable identity fields, and a child waiting for EOF supplies a long argument list with spaces and a newline. Tests of volatile fields in the regular suite check headers and formatting. In a separate local comparison the two commands inspected the same idle child and agreed on the ten views checked, including CPU time, memory, start time, elapsed time, full output and thread output. Busy processes can change state between reads.

The implementation targets Linux on x86-64 with 100 clock ticks per second and 4 KiB pages. Account names come from local files. The field table in `columns.blood` lists the supported names. Other personalities, forest and hierarchy views, security labels, signal masks, some BSD option combinations, page breaks, terminal sizing and less common format fields remain open. CPU percentages for short-lived processes need closer comparison.

## Performance

The host exceeded the quiet limit. No measured floor yet. The benchmark runs the timer inside the isolated namespace. It covers startup and a small process table. A large controlled process table still needs a separate fixture. Measure the cost of reading boot and account data for views that only display process IDs and command names.
