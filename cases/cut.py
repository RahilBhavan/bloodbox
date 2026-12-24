# With no field selected (--complement -f1-), the original loses text of lines without a delimiter at
# every 64 KB of input. That can't be matched on purpose, so those cases use smaller inputs.
SMALL = [name for name in TEXT if len(FILES[name]) < 60_000]


def selects_nothing(case):
    if '--complement' not in case or case[0] not in ('-f', '-F'):
        return False
    next_free = 1
    for low, high in sorted((int(p.split('-')[0] or 1), int(p.split('-')[-1] or 2 ** 64)) for p in case[1].replace(' ', ',').split(',')):
        if low > next_free:
            return False
        next_free = max(next_free, high + 1)
    return next_free >= 2 ** 64 - 1


LISTS = ['1', '2', '3', '1-2', '2-', '-2', '1,3', '3,1', '2-3,5-7,9', '1-3,2-4', '1-2,3-4', '5-', '1-', '10-20', '100', '1 3', '1,2,2,1', '18446744073709551614', '2-18446744073709551614', '3-3',
         ','.join(str(n) for n in range(1, 90, 3)), ','.join('%d-%d' % (n, n + 1) for n in range(200, 1, -5))]
BAD = ['0', '', ',', '-', 'a', '1,a', '1a', '1a,2', '1-a', '1-2-3', '1--2', '--', '0-1', '2-1', '2-0', '-0', '1,,2', ',1', '1,', '1-,', '18446744073709551615', '99999999999999999999', '1-99999999999999999999x', '99999999999999999999-', '1.5', '+1', ' 1', '1 ', '0,a', '3-1,a']
DELIMS = [[], ['-d', ' '], ['-d:'], ['-d', 'a'], ['-w'], ['--whitespace-delimited=trimmed'], ['-d', ''], ['-d', '\n']]
FLAGS = [['-s'], ['--complement'], ['-O', 'X'], ['--output-delimiter=<->'], ['-O', ''], ['-z'], ['-n'], ['-O', '\n']]
MODES = ['-b', '-c', '-f', '-F']

CHECKS = [[m + n, *d, f] for m in ('-b', '-f') for n in ('1', '2-3', '2,4-') for d in (DELIMS if m == '-f' else DELIMS[:1]) for f in TEXT]
CHECKS += [[m, n, 'fields.txt', '-d:'][:3 + (m == '-f')] for m in MODES for n in LISTS + BAD]
CHECKS += [['-f2', '-d ', via + f] for f in TEXT for via in '<|']
CHECKS += [['-f1', '-d:', f] for f in ('missing.txt', 'folder', '', '-', '/dev/null', '/proc/self/comm')]
CHECKS += [['fields.txt'], ['-f'], ['-d'], ['-f1', '-f2'], ['-b1', '-f1'], ['-f', 'a', '-f1'], ['-f', 'a', '-dab'], ['-b', 'a', '-d:'], ['-b', 'a', '-s'], ['-b1', '-s', '-d:'], ['-b1', '-w'], ['-s'], ['-d:'],
           ['-w', '-d:', '-f1'], ['-w', '-d:', '-b1'], ['-F1', '-d:'], ['-w', '-d:', '-f0'], ['-x'], ['--nope'], ['--o', 'x'], ['--c', '1'], ['-w', '--whitespace-delimited=x', '-f1'], ['--whitespace-delimited=', '-f1'],
           ['--whitespace-delimited=t', '-f1', 'spaces.txt'], ['--complement', '-f1-', '-d:', 'fields.txt'], ['--complement', '-b1-', 'fields.txt'], ['--complement', '-s', '-f1-', '-d:', 'fields.txt'],
           ['-F1,2', '-O', 'X', 'spaces.txt'], ['-O', 'X', '-F1,2', 'spaces.txt'], ['-F', '1', '-w', 'spaces.txt'], ['-f1', 'missing.txt', 'fields.txt', 'plain.txt'], ['-f1', '-', '-', '<plain.txt'],
           ['-f1', 'plain.txt', '>full'], ['-b1-', 'many.txt', '>full'], ['-b1-', 'large.txt', '>full'], ['-f1', 'plain.txt', '--', '-dash.txt'], ['plain.txt', '-f1'], ['POSIXLY_CORRECT=1', '-f1', 'plain.txt', '-s'],
           ['-zf2', '-d', '', 'nul.txt'], ['-zf1', '-d', '', 'plain.txt'], ['-f2', '-d', '\n', '-s', 'no_newline.txt'], ['-f1', '-d', '\n', '-s', 'one_newline.txt']]

CHECKS += [[*flags, '-d', '\n', via + f] for f in ('one_newline.txt', 'only_newlines.txt', 'with space.txt', 'no_newline.txt', 'empty.txt', '-dash.txt') for via in '<|'
           for flags in (['-f1'], ['-f2'], ['-f2-'], ['-s', '-f1'], ['-s', '-f2'], ['-s', '-f9'], ['--complement', '-f1'], ['--complement', '-f1-'], ['-s', '--complement', '-f1-'], ['-z', '-f2'])]
CHECKS += [[*flags, '--complement', '-f1-', f] for f in SMALL for flags in ([], ['-d:'], ['-w'], ['-s'], ['-O', 'X'], ['-z'])]
WEIRD = ["it's", 'a\\b', '\x01', '\n', 'é', '1é', '"']
CHECKS += [[o + v, 'plain.txt'] for o in ('-f', '-c', '--nope=', '--whitespace-delimited=') for v in WEIRD]


def random_case(rng):
    lists = LISTS + ['%d-%d' % (a, a + rng.randrange(40)) for a in (rng.randint(1, 60), rng.randint(1, 6))] + [str(rng.randint(1, 90)) for _ in range(4)]
    mode = rng.choice(MODES + ['-f'] * 4)
    case = [mode, ','.join(rng.choice(lists) for _ in range(rng.choice([1, 1, 1, 2, 3])))]
    if mode == '-f' or rng.random() < .05:
        case += rng.choice(DELIMS + [['-d', chr(rng.randrange(1, 127))]])
    for flag in FLAGS:
        if rng.random() < .2:
            case += flag
    case += [rng.choice(TEXT) for _ in range(rng.choice([0, 1, 1, 1, 2, 3]))]
    case.append(rng.choice('<|') + rng.choice(TEXT))
    if selects_nothing(case):
        case = [part[:part[0] in '<|'] + rng.choice(SMALL) if part.lstrip('<|') in TEXT else part for part in case]
    return case


POSITION = True
BENCH = [["-d ", '-f2', '{text}'], ['-b', '1-10', '{text}'], ['-d ', '-f3-5,8', '{text}'], ['-d ', '-f1,3', '-O', ',', '{text}'], ['-c', '5-', '{text}'], ['-w', '-f2', '{text}']]
