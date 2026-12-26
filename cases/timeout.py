"""Only run under check.py's process and filesystem isolation."""
import os


def PREPARE(folder):
    # Without a shebang, an executable text file is passed to the shell.
    path = os.path.join(folder, 'script')
    with open(path, 'w') as handle:
        handle.write('printf "%s\\n" "$0" "$@"\n')
    os.chmod(path, 0o755)


CHECKS = [
    [], ['1'], ['-v'], ['-k'], ['-s'], ['-3', 'true'], ['--', '-1', 'true'],
    ['--ver', '1', 'true'], ['--preserve-status=1', '1', 'true'], ['--unknown'],
    ['5', ''], ['5', 'missing-command'], ['5', "a'b"], ['5', './folder'],
    ['5', './plain.txt'], ['5', 'plain.txt/x'], ['5', 'x' * 300],
    ['5', './script', 'a b', '', '--help'], ['PATH=:/usr/bin', '5', 'script', 'arg'],
    ['PATH=' + 'missing:' * 2200 + '/usr/bin', '5', 'true'],
    ['5', 'printf', '%s', 'a' * 4096, '', 'end'],
    ['PATH=', '5', 'true'], ['PATH=.:/usr/bin', '5', 'plain.txt'],
    ['5', 'cat', 'plain.txt', 'nul.txt', 'long.txt', 'no_newline.txt', 'bad_utf8.txt'],
    ['5', 'cat', '|random.bin'], ['5', 'cat', '<every_byte.bin'],
    ['0', 'sh', '-c', 'exit 124'], ['--', '5', 'sh', '-c', 'exit 255'],
    ['5', 'sh', '-c', 'kill -TERM $$'], ['5', 'sh', '-c', 'kill -USR1 $$'],
    ['-v', '.05', 'sleep', '2'], ['-p', '-sINT', '.05', 'sleep', '2'],
    ['-f', '-sKILL', '.05', 'sleep', '2'], ['-sKILL', '.05', 'sleep', '2'],
    ['-fpvk.1', '-s0', '.05', 'sleep', '2'],
    ['--verbose', '--foreground', '--preserve-status', '--kill-after=.1',
     '--signal=SIGTERM', '.05s', 'sleep', '2'],
    ['-v', '-s', 'RTMIN+1', '.05', 'sleep', '2'],
    ['-v', '-s', 'RTMAX-2', '.05', 'sleep', '2'],
    ['-v', '-k', '.1', '-s', 'CONT', '.05', 'sleep', '2'],
    ['1e-400', 'sleep', '2'], ['0e-400', 'true'],
]
DURATIONS = ['0', '10', '1e2', '1E+2d', '0x1p4', '0x.8m', '.5h', '+10s', ' 10',
             'inf', 'Infinity', '1e308d', 'nan', '1w', '1 s', '1 ', '1.2.3', '1e', '.', '0x', '']
SIGNALS = [str(n) for n in range(131)] + [
    'SIG9', 'SIG', 'sigterm', 'HuP', 'IOT', 'IO', 'POLL', 'CLD', 'SIGEXIT', 'EXIT',
    'RTMIN', 'RTMAX', 'RTMIN+31', 'RTMAX-30', 'RTMIN+', 'RTMAX+1', '007', '9 ', ' 9', '']
CHECKS += [[d, 'true'] for d in DURATIONS] + [['-s', s, '5', 'true'] for s in SIGNALS]


def random_case(rng):
    args = rng.sample(['--f', '-p', '-v', '--preserve-status', '-fv'], rng.randrange(6))
    if rng.randrange(2):
        args += ['-s', rng.choice(SIGNALS)]
    if rng.randrange(2):
        args += ['--kill-after=' + rng.choice(DURATIONS)]
    return args + [rng.choice(DURATIONS)] + rng.choice([
        ['true'], ['false'], ['missing-command'], ['sh', '-c', 'exit %d' % rng.randrange(256)],
        ['printf', '%s', '--signal'], ['cat', '|bad_utf8.txt'], ['cat', 'nul.txt', 'plain.txt']])


# A disabled timer never sends a signal. Both wrappers run the same reader.
BENCH = [['0', '/usr/bin/cat', '{text}'], ['-f', '0', '/usr/bin/cat', '{text}']]
