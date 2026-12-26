# jq

Supports the whole language of jq 1.8.2 with modules, regular expressions and dates, and every option except `--help`, `--build-configuration` and `--run-tests`, which are refused.

## How it works

- `read.blood` reads JSON a piece at a time and goes on where it stopped. Strings without escapes and numbers in the usual way of writing stay where they were read. `print.blood` writes it.
- `heap.blood` holds values in three growing blocks. Nothing is counted: going back to a fork frees what came after it, except for what is being collected. Lists and objects that one handle leads to change in place.
- `lang.blood` parses programs, `code.blood` turns them into instructions with a place for each result, and `run.blood` runs those. Each function is translated when it is first called, once for values and once for paths.
- `builtin.blood` has the functions. About half are native (`native.blood`, `values.blood`, `dates.blood`), the others are written in the language and read only when a program uses them.
- `match.blood` is a backtracking matcher for Perl's syntax as Oniguruma reads it, with the Unicode tables that `rg` uses.
- Mathematics comes from the C library.

## Known differences

- After a syntax error the original sometimes goes on and reports more of them. Here it stops at the first one.
- `gamma`, `lgamma`, `atanh`, `y0`, `y1` and similar functions can differ in the last digit, because the C library is another one.
- Patterns: the absent operator `(?~...)` is refused. After an empty match inside a character of several bytes, the next place can differ. A class in a look-behind with `i` can be accepted where the original refuses it.
- A copy that never ends in the original isn't checked, nor is anything that depends on the time.

## Floor

Not measured yet.
