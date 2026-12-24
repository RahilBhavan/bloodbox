ODD = ['missing.txt', 'folder', '', '-', '/proc/self/comm', '/sys/kernel/mm/transparent_hugepage/enabled', '/dev/null', 'a:b']
COUNTS = ['0', '1', '2', '3', '10', '100', '-0', '-1', '-2', '-3', '-100', '-60000', '4096', '-4096', '4097', '131072', '131073', '-131072',
          '1k', '1K', '1kB', '1b', '-1b', '1M', '2MB', '1KiB', '+5', ' 7', '99999999999999999999', '-99999999999999999999', '5Y']
BAD = ['x', '', '1x', '0x1', '1Ki', '1bb', '--1', '+-1', '1 ', '1g', '1e', '1.5']
FLAGS = ['-q', '-v', '-z', '--quiet', '--silent', '--verb', '--zero-terminated', '-qv']

CHECKS = [[o, n, f] for o in ('-n', '-c') for n in ('0', '1', '3', '-1', '-3', '5000', '-5000') for f in TEXT + ODD]
CHECKS += [[o, n, via + f] for o in ('-n', '-c') for n in ('2', '-2', '-200000') for f in TEXT for via in '<|']
CHECKS += [[o + n, 'plain.txt'] for o in ('-n', '-c', '--lines=', '--bytes=') for n in COUNTS + BAD]
CHECKS += [[o, 'many.txt'] for o in ('-5', '-5c', '-5b', '-5k', '-5m', '-5l', '-5kl', '-5bl', '-5cl', '-5q', '-5v', '-5z', '-5zv', '-5bkc', '-5x', '-5cx',
                                     '-5n1', '-05', '-5bkmcl', '-99999999999999999999', '-9999999999999999999k')]
CHECKS += [['-1', '-2', 'plain.txt'], ['plain.txt', '-2'], ['-q5'], ['-n', '1', '-3'], ['--', '-5'], ['--', '-dash.txt'], ['-x'], ['--nope'], ['-n'], ['-c'],
           ['--lines'], ['--v'], ['--lines', '2', 'plain.txt'], ['-n2', '-c3', 'plain.txt'], ['-c3', '-n2', 'plain.txt'], ['-zn2', 'nul.txt'], ['-zn-1', 'nul.txt'],
           ['plain.txt', '>full'], ['-c', '9999999', 'many.txt', '>full'], ['-n', '1', '-', '-', '<plain.txt'], ['-v', '<plain.txt'],
           ['POSIXLY_CORRECT=1', 'plain.txt', '-n1'], ['plain.txt', 'missing.txt', 'fields.txt'], ['missing.txt', 'fields.txt', 'plain.txt']]
WEIRD = ["it's", 'a\\b', '\x01', '\n', 'é', '1é', '"']
CHECKS += [[o + v, 'plain.txt'] for o in ('-n', '-c', '--nope=') for v in WEIRD]


def random_case(rng):
    case = [rng.choice(FLAGS)] if rng.random() < .3 else []
    if rng.random() < .8:
        count = rng.choice(COUNTS) if rng.random() < .5 else str(rng.choice([1, -1]) * int(10 ** rng.uniform(0, 7)))
        case += rng.choice([['-n', count], ['-c', count], ['-n' + count], ['-c' + count], ['--lines=' + count], ['--bytes', count]])
    case += [rng.choice(TEXT) if rng.random() < .85 else rng.choice(ODD) for _ in range(rng.choice([0, 1, 1, 1, 2, 3]))]
    if rng.random() < .1:
        case.insert(0, '-%d%s' % (rng.randrange(300), ''.join(rng.choices('bkmclqvz', k=rng.randint(0, 3)))))
    return case + [rng.choice('<|') + rng.choice(TEXT)]


POSITION = True   # `(head -n 1; cat) < file` has to work
BENCH = [['-n', '1000000', '{text}'], ['-n', '-1000', '{text}'], ['-c', '50000000', '{text}'], ['{text}']]
