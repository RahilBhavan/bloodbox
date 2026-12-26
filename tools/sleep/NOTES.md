# sleep

Parse every argument before waiting. This lets one invocation report several bad intervals, and a bad argument after an infinite interval fails immediately. A minus sign normally starts an option. After option parsing, negative zero is a valid interval.

The command adds the intervals before converting the total to a timespec. Rounding a fraction up can carry into the seconds field. On interruption the next call uses the remaining time from nanosleep. Very long and infinite delays use bounded chunks.

The scenarios check the elapsed time against the requested lower bound using a monotonic clock. They include addition, mixed units and hexadecimal fractions. There is no tight upper bound on scheduling delay. Three long waits, including infinity, must still be waiting when the sandboxed timeout ends them. Restart after a handled signal still needs a live comparison.

## Performance

The machine exceeded the quiet limit, so there is no measured floor yet. Zero intervals exercise startup and parsing. The 10 ms case includes the requested wait in the measured time. Any implementation that returns early fails the timing requirement regardless of its speed ratio.
