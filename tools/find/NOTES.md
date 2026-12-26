# find

The walker reads directory entries in filesystem order. It keeps a descriptor for each ancestor and uses relative names for metadata lookups and deletion. With link following enabled it compares device and inode against the current chain of ancestors. A link to a directory visited on another branch can still be traversed.

The expression parser gives implicit and explicit conjunction the same precedence. Options that affect traversal take effect while parsing, even if evaluation will skip them. Each batched command has a separate argument buffer. Directory batches run before descending or closing the directory. Only the child changes its working directory.

Minute tests compare against the preceding minute interval, while day tests start at the requested age. The reference treats `-daystart` as a change to later time comparisons, including when it follows negation. `-used` compares access and status change times independently of the current clock.

## Checks and open work

The checks use the C locale and disposable trees. Separate scenarios compare the remaining names after deletion, bytes written by file actions, prompts, and diagnostics for cycles. Reading a directory or link can change its access time, so the access-time comparison uses fresh trees and explicit timestamps. Owner names come from local account files. Network account lookup is outside these checks.

Open work includes high precision beyond 15 significant digits for `%S`, daylight saving transitions, debug options and less common warnings, more regular expression dialects, security labels and unusual date formats. The optimization level is accepted but does not reorder tests. The walker still holds a descriptor per level and can hit the descriptor limit on deep trees.

## Performance

The benchmark checks passed, but the host load exceeded the quiet limit. No timing or memory floor yet. Measure how much of a name-only walk goes to metadata lookups before deciding when the directory entry type can replace a stat call.
