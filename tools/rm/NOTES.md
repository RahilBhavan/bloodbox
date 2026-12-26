# rm

Test only inside the check.py sandbox. The synthetic checks compare prompts, stdout, stderr, status and all surviving names on fresh trees. They include empty and nonempty directories, missing paths, protected files, hard-to-quote names, a FIFO, dangling links and a link to a directory. The root override is checked on a disposable empty directory only. No check targets a system directory.

## Walk

The first operand is relative to the working directory. Each child is relative to its open parent. The walk uses fstatat without following the final link, opens directories with O_NOFOLLOW and checks the device and inode again before descending. Names for diagnostics are separate from the names used for unlinkat. As with the reference, a trailing slash on a command-line link to a directory can cause the target's contents to be removed.

Declining a file prompt can still leave a prompt for its parent. Declining to descend skips that subtree. A failed removal suppresses the parent removal. The reference keeps ignoring absent operands when --interactive=no follows -f.

## Open

Mount boundaries and prompts on a real terminal are unverified. The walk holds an open descriptor per level. Deep hierarchies can reach the descriptor limit. Measure the cost of fetching metadata for every noninteractive file before considering a direct unlink attempt.

The benchmark recreates one synthetic file or a tree in memory before each timed run and checks that the target is gone afterwards. No measured floor yet.
