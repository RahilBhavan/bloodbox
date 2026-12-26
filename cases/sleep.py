"""Small waits, malformed arguments, and monotonic lower bounds on the full delay."""
import subprocess
import time

READS_ONLY = True
VALID = ['0','0s','0m','0h','0d','0.','+.0',' .0m','\t+0.0','0x0','0X0P+3','0x1p-19s',
         '1e-6','1e-10m','1e-14d','0e9999','1e-5000','0x1p-4000','0.00001s']
INVALID = ['', 's', '0S','0ms','1w','0 ', '0.0 s','0\n','\n','1,2','0x','0x.p0','0x1p',
           'nan','NaN','nan(0)','++0','+-0','+', '.', '1e','1e+', '1e-','1z',"a'b",'bad\udcff']
CHECKS = [[], ['--'], ['-'], ['-1'], ['-0'], ['--','-1'], ['--','-0.0s'], [' -0'],
          ['0','-x'], ['bad','-x'], ['--bad'], ['--help=x'], ['--version=x'],
          ['0','--','-0','0'], ['0','bad','0','xx'], ['0','|bad_utf8.txt'], ['0','<nul.txt'],
          ['0','>full'], ['inf','bad'], ['infinity','bad'], ['1e5000','bad'], ['0'*10000],
          ['POSIXLY_CORRECT=1','0','-1'], ['--','-0x0p4'], ['--','-0e9999']]
CHECKS += [[x] for x in VALID + INVALID]


def random_case(rng):
    choices = VALID + INVALID + ['--','-1','-0','-x','--unknown']
    return rng.choices(choices, k=rng.randrange(1,9))


def delay(args, minimum):
    def play(command, folder):
        start = time.monotonic_ns()
        p = subprocess.run([*command,*args], cwd=folder, capture_output=True, timeout=5)
        elapsed = time.monotonic_ns() - start
        if elapsed < minimum:
            raise AssertionError(f'{args} returned after {elapsed} ns, before {minimum} ns')
        return p.returncode, p.stdout, p.stderr
    play.about = 'elapsed time for ' + str(args)
    return play


SCENARIOS = [delay(['0.04','0.03s','3e-2'],100_000_000),
             delay(['.001m','0.00001h','0.000001d'],182_400_000),
             delay(['0x1p-4'],62_500_000)]
BENCH = [['0'], ['.01'], ['0s','0m','0h','0d']]


def long_wait(value):
    def play(command, folder):
        # The timeout runs inside the same private process namespace as its child.
        import os
        if command[0] != '/usr/bin/bwrap' and os.environ.get('BLOODBOX_CONTAINED') != '1':
            raise RuntimeError('the long sleep check requires process isolation')
        p = subprocess.run([*command[:-1], '/usr/bin/timeout', '--foreground', '0.1', command[-1], value],
                           cwd=folder, capture_output=True, timeout=5)
        if p.returncode != 124:
            raise AssertionError(f'{value} did not wait for the timeout: {p.returncode}')
        return p.returncode, p.stdout, p.stderr
    play.about = 'timeout interrupts ' + value
    return play


SCENARIOS += [long_wait(value) for value in ('infinity','1e5000','999999999999d')]
