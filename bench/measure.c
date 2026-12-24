/* Runs commands in turn and prints one line per run: index wall_ns cpu_us peak_kb exit.
 * Usage: measure time|peak ROUNDS OUTFILE -- CMD ARGS... [-- CMD ARGS...]...
 * `time` leaves the peak at 0. `peak` stops each command as it exits and reads its exact peak from
 * /proc, because the kernel's quick figure (ru_maxrss) can miss a few hundred KB per CPU and counts
 * this program's memory too. Stopping costs time, so the two are never measured together.
 * Output goes to OUTFILE, which is emptied before the clock starts. A last argument `</PATH` is the file
 * that the command reads as its standard input.
 * With one argument it does nothing, which gives the cost of launching any program. */
#define _GNU_SOURCE
#include <errno.h>
#include <fcntl.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/ptrace.h>
#include <sys/resource.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>

static void start(char **cmd, char *input, char *file, int traced) {
    int out = open(file, O_WRONLY | O_CREAT | O_TRUNC, 0600);
    if (out < 0) _exit(126);
    dup2(out, 1);
    if (input) {
        int in = open(input, O_RDONLY);
        if (in < 0) _exit(126);
        dup2(in, 0);
    }
    if (traced) { ptrace(PTRACE_TRACEME, 0, 0, 0); raise(SIGSTOP); }
    execv(cmd[0], cmd);
    _exit(127);
}

static long read_peak(pid_t pid) {
    char path[64], line[256];
    long kb = 0;
    snprintf(path, sizeof path, "/proc/%d/status", pid);
    FILE *f = fopen(path, "r");
    if (!f) return 0;
    while (fgets(line, sizeof line, f)) sscanf(line, "VmHWM: %ld", &kb);
    fclose(f);
    return kb;
}

/* Lets the command run until its main thread is about to exit, and returns its peak in KB. */
static long peak_of(pid_t pid, int *status) {
    long peak = 0;
    waitpid(pid, status, 0);
    ptrace(PTRACE_SETOPTIONS, pid, 0, PTRACE_O_TRACEEXIT);
    ptrace(PTRACE_CONT, pid, 0, 0);
    while (waitpid(pid, status, 0) == pid && WIFSTOPPED(*status)) {
        int sig = WSTOPSIG(*status);
        if (*status >> 8 == (SIGTRAP | PTRACE_EVENT_EXIT << 8)) { peak = read_peak(pid); sig = 0; }
        else if (sig == SIGTRAP) sig = 0;                      /* the stop after execve */
        ptrace(PTRACE_CONT, pid, 0, sig);
    }
    return peak;
}

int main(int argc, char **argv) {
    if (argc == 2) return 0;
    if (argc < 6) return 64;
    int traced = !strcmp(argv[1], "peak"), rounds = atoi(argv[2]), n = 0;
    char **cmds[16], *inputs[16] = {0};
    for (int i = 4; i < argc; i++)
        if (!strcmp(argv[i], "--")) { argv[i] = NULL; if (n == 16) return 64; cmds[n++] = &argv[i + 1]; }
        else if (n && !strncmp(argv[i], "</", 2) && (i + 1 == argc || !strcmp(argv[i + 1], "--"))) { inputs[n - 1] = argv[i] + 1; argv[i] = NULL; }
    for (int r = 0; r < rounds; r++)
        for (int k = 0; k < n; k++) {
            int c = (k + r) % n, status;          /* rotate the order each round */
            long peak = 0;
            struct timespec a, b;
            struct rusage u;
            memset(&u, 0, sizeof u);
            if (truncate(argv[3], 0) && errno != ENOENT) return 74;
            clock_gettime(CLOCK_MONOTONIC, &a);
            pid_t pid = traced ? fork() : vfork();
            if (pid < 0) return 71;
            if (!pid) start(cmds[c], inputs[c], argv[3], traced);
            if (traced) peak = peak_of(pid, &status);
            else wait4(pid, &status, 0, &u);
            clock_gettime(CLOCK_MONOTONIC, &b);
            printf("%d %lld %lld %ld %d\n", c, (b.tv_sec - a.tv_sec) * 1000000000LL + b.tv_nsec - a.tv_nsec,
                   (u.ru_utime.tv_sec + u.ru_stime.tv_sec) * 1000000LL + u.ru_utime.tv_usec + u.ru_stime.tv_usec,
                   peak, WIFEXITED(status) ? WEXITSTATUS(status) : 255);
        }
    return 0;
}
