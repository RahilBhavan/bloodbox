# test

The external command in the C locale. Even `--help` and `--version` are strings to test. The separate bracket command treats those differently.

## Expression parsing

Argument count decides how short expressions are read. In particular a binary operator in the middle of three arguments takes priority over an initial exclamation mark. With four arguments, parentheses at both ends leave a two-argument expression. The first draft used the four-argument rules for longer groups as well, which changed diagnoses and the meaning of negation.

The expression parser always evaluates both sides of `-a` and `-o` so it can diagnose malformed operands. Length counts bytes. Integer comparisons skip surrounding whitespace and leading zeroes, then compare signs, digit counts and digits without conversion to a fixed-size integer.

The synthetic cases include hard links, symlinks, a FIFO, modification times a nanosecond apart and deliberately ambiguous expressions. Tests on an interactive terminal and other locales remain open.

## Performance

No measured floor yet. The host exceeded the benchmark load threshold. Measure the cost of scanning operators for short strings and the cost of stat calls for file tests separately.
