MODES = [[], ['-c'], ['-d'], ['-u'], ['-D'], ['-cd'], ['-cu'], ['-du'], ['-Du'], ['-dD'], ['-duD'], ['--all-repeated=prepend'], ['--all-repeated=separate'], ['--all-repeated=none'], ['-u', '--all-repeated=separate'],
         ['--group'], ['--group=append'], ['--group=both'], ['--group=prepend'], ['--group=separate']]
KEYS = [[], ['-i'], ['-f1'], ['-s1'], ['-w1'], ['-w0'], ['-s', '3'], ['-w', '5'], ['-f2'], ['-1'], ['-f1', '-s1', '-w2'], ['-s5', '-i'], ['+2'], ['-w', '1', '-i'], ['-f99999999999999999999999']]
# Files whose lines repeat, which few of the shared inputs do.
RUNS = ['repeat.txt', 'letters.txt', 'spaces.txt', 'page.txt', 'only_newlines.txt', 'crlf.txt', 'nul.txt', 'every_byte.bin', 'large.txt']

CHECKS = [[*m, f] for m in MODES for f in TEXT] + [[*m, *k, f] for m in MODES for k in KEYS for f in RUNS]
CHECKS += [[*m, '-z', f] for m in MODES for f in ('nul.txt', 'names0.txt', 'every_byte.bin', 'random.bin', 'plain.txt')]
CHECKS += [['-z', *k, f] for k in KEYS for f in ('nul.txt', 'random.bin', 'every_byte.bin')]
CHECKS += [[*m, via + f] for m in (['-c'], []) for f in TEXT for via in '<|']
CHECKS += [[o, n, 'repeat.txt'] for o in ('-f', '-s', '-w') for n in ('x', '', '-1', '+1', ' 1', '1 ', '1k', '1b', '0x1', '99999999999999999999', '01', '+', '-')]
CHECKS += [['--group', o, 'repeat.txt'] for o in ('-c', '-d', '-D', '-u', '-i')]
CHECKS += [['-c', '-D'], ['-c', '--all-repeated=separate'], ['--group=x'], ['--group='], ['--all-repeated=x'], ['--all-repeated=s', 'repeat.txt'], ['--group=a', 'repeat.txt'], ['-x'], ['--nope'], ['-f'], ['--skip'], ['--c'],
           ['missing.txt'], ['folder'], [''], ['/dev/null'], ['repeat.txt', '/dev/stdout'], ['repeat.txt', '-'], ['-', '/dev/stdout', '<repeat.txt'], ['-', '-', '|repeat.txt'], ['repeat.txt', 'folder'], ['repeat.txt', 'no/such'],
           ['missing.txt', 'no/such'], ['a', 'b', 'c'], ['a', 'b', "c'd", 'e'], ['repeat.txt', '>full'], ['large.txt', '>full'], ['-c', 'many.txt', '>full'], ['--', '-dash.txt'], ['--', '+1'], ['+1', '--', 'repeat.txt'], ['+x'], ['+1x'],
           ['+1', 'fields.txt'], ['-1', 'spaces.txt'], ['-12', 'spaces.txt'], ['-1', '-2', 'spaces.txt'], ['-1', '-f0', 'spaces.txt'], ['-f3', '-1', 'spaces.txt'], ['-f1', '-f2', 'spaces.txt'], ['-1c2', 'spaces.txt'], ['repeat.txt', '-c'],
           ['POSIXLY_CORRECT=1', '-c', 'repeat.txt'], ['POSIXLY_CORRECT=1', 'repeat.txt', '/dev/stdout', '-c'], ['-99999999999999999999999', 'spaces.txt'], ['+0', 'repeat.txt'], ['+99999999999999999999', 'repeat.txt'], ['-', '<folder']]
WEIRD = ["it's", 'a\\b', '\x01', '\n', 'é', '1é', '"']
CHECKS += [[*o, v] for o in (['-f'], ['a', 'b'], ['--group'], ['a']) for v in WEIRD] + [['--group=' + v] for v in WEIRD]


def random_case(rng):
    case = list(rng.choice(MODES))
    for _ in range(rng.choice([0, 1, 1, 2])):
        case += rng.choice(KEYS + [['-f%d' % rng.randrange(5)], ['-s%d' % rng.randrange(20)], ['-w%d' % rng.randrange(20)]])
    if rng.random() < .15:
        case.append('-z')
    if rng.random() < .8:
        case.append(rng.choice(TEXT + RUNS))
    return case + [rng.choice('<|') + rng.choice(TEXT + RUNS)]


POSITION = True
BENCH = [['{text}'], ['-c', '{text}'], ['-d', '-w', '1', '{text}'], ['-c', '-f', '1', '-w', '2', '{text}'], ['-i', '-u', '{text}'], ['--group', '{text}']]
