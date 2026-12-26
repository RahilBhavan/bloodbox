# sha256sum

Blood's standard library supplies the digest through `std.crypto.Sha256`. The command streams each input through a 64 KiB buffer and formats the resulting bytes. Verification reads one list line at a time, retaining partial lines across reads. Only a named list can use `-` to refer to standard input.

The first untagged checksum determines whether to expect a mode marker. That choice persists across list files. Error counts and line numbers start over for each file. Among `--quiet`, `--status` and `--warn`, the last option wins. Strict checking and ignoring missing files are independent of that choice.

The cases generate expected digests with Python's `hashlib`. They cover SHA-256 padding boundaries, input buffer boundaries, mixed text and binary records, escaped names, tagged output, malformed lines, unlisted and unreadable inputs, and several lists in one command. The unit test checks the standard digest of `abc` after two updates.

## Performance

The host exceeded the quiet limit, so no timing or memory floor is available. The benchmark compares a regular file, standard input and tagged output. Separate digest costs from input and formatting costs before changing the read size.
