/* Runs commands in turn and prints one line per run: index wall_ns cpu_us peak_kb exit.
 * A small parent matters: Linux counts the parent's memory in a child's peak.
 * Usage: measure ROUNDS OUTFILE -- CMD ARGS... [-- CMD ARGS...]... */
#define _GNU_SOURCE
#include <fcntl.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/resource.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>

int main(int argc, char **argv) {
    if (argc < 5) return 64;
    int rounds = atoi(argv[1]), n = 0;
    char **cmds[16];
    for (int i = 3; i < argc; i++)
        if (!strcmp(argv[i], "--")) { argv[i] = NULL; if (n == 16) return 64; cmds[n++] = &argv[i + 1]; }
    for (int r = 0; r < rounds; r++)
        for (int k = 0; k < n; k++) {
            int c = (k + r) % n, status;          /* rotate the order each round */
            struct timespec a, b;
            struct rusage u;
            clock_gettime(CLOCK_MONOTONIC, &a);
            pid_t pid = vfork();
            if (pid < 0) return 71;
            if (!pid) {
                int out = open(argv[2], O_WRONLY | O_CREAT | O_TRUNC, 0600);
                if (out < 0) _exit(126);
                dup2(out, 1);
                execv(cmds[c][0], cmds[c]);
                _exit(127);
            }
            wait4(pid, &status, 0, &u);
            clock_gettime(CLOCK_MONOTONIC, &b);
            printf("%d %lld %lld %ld %d\n", c, (b.tv_sec - a.tv_sec) * 1000000000LL + b.tv_nsec - a.tv_nsec,
                   (u.ru_utime.tv_sec + u.ru_stime.tv_sec) * 1000000LL + u.ru_utime.tv_usec + u.ru_stime.tv_usec,
                   u.ru_maxrss, WIFEXITED(status) ? WEXITSTATUS(status) : 255);
        }
    return 0;
}
