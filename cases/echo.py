PIECES = ['a', 'b c', ' ', '\\', '\\\\', '\\a', '\\b', '\\c', '\\e', '\\f', '\\n', '\\r', '\\t', '\\v', '\\0', '\\01', '\\012', '\\0123', '\\01234', '\\1', '\\12', '\\123', '\\1234', '\\400', '\\777', '\\0777', '\\8', '\\08', '\\x', '\\x4', '\\x41', '\\x414', '\\xg', '\\X41', '\\q',
          '\\E', '\\"', 'é', '\udcff', '\n', '\t', '%s', '-n', '\x01', '7', 'f']
OPTIONS = ['-n', '-e', '-E', '-ne', '-nE', '-en', '-eE', '-Ee', '-nn', '-neEne', '-', '--', '-x', '-nx', '-en ', '--help', '--version', '--hel', '-n-', '- n', '']
CHECKS = [[], ['>full'], ['a', '>full'], ['-n', '>full'], ['--help', 'x'], ['--version', '-n'], ['x' * 5000], ['-e', 'x' * 4095 + '\\n'], ['a'] * 3000, ['x' * 1010], ['x' * 1019], ['x' * 1018, ''], ['', ''], ['POSIXLY_CORRECT=1', '--help'], ['POSIXLY_CORRECT=1', '--version'], ['POSIXLY_CORRECT=', '-e', 'a\\tb']]
CHECKS += [[*posix, o, *more] for posix in ([], ['POSIXLY_CORRECT=1']) for o in OPTIONS if not o.startswith('--h') and o != '--version' for more in ([], ['a\\tb'], ['-n', 'a\\tb'], ['-E', 'a\\tb'], ['-e', 'a\\tb', '-n'])]
CHECKS += [['-e', p + q] for p in PIECES for q in PIECES]


def random_case(rng):
    case = ['POSIXLY_CORRECT=1'] * (rng.random() < .2) + rng.choices(OPTIONS, k=rng.choice([0, 1, 1, 2, 3]))
    case += [''.join(rng.choices(PIECES, k=rng.choice([0, 1, 2, 4, 30, 700 if rng.random() < .1 else 3]))) for _ in range(rng.choice([0, 1, 1, 2, 5]))]
    return [*case, 'end'] if case and case[-1] in ('--help', '--version') else case


READS_ONLY = True
BENCH = [['a', 'few', 'words'], ['-e', 'one\\ttwo\\n']]
