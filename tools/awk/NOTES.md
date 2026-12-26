# awk

The C-locale interpreter parses programs into indexed expression and statement nodes. A rule has a phase, an optional range and an action. The evaluator keeps a range flag for each rule, and passes control transfers back to enclosing statements. Associative arrays use open addressing. Numeric input keeps both its original spelling and its value, so a field can be printed unchanged after a numeric comparison.

Input is read in blocks, keeping the unfinished record across reads. Field assignments rebuild the record with OFS. Regular expressions use the shared Blood matcher. The decimal formatter shared with printf rounds the exact digits of the binary value. Mathematical functions use the system math library.

## Limits

The checked subset covers byte strings, field and record separators, FIELDWIDTHS, FPAT, named and standard input, expressions, loops, functions with scalar and array arguments, arrays, substitutions, formatted output and the BEGIN, BEGINFILE, ENDFILE and END phases. Programs run in the check sandbox. Named files support getline, print and printf redirection, close and fflush. CSV mode handles quoted fields, embedded newlines and default split. Shell commands, extensions, locale-specific behavior and additional diagnostics remain open. Array iteration order can differ.

## Performance

The host load exceeded the quiet limit. No measured floor yet. The first version splits every record eagerly and copies field strings. Compare those costs with expression dispatch on field-count, projection and regex workloads.
