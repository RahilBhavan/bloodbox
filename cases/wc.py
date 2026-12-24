COLUMNS = ['-l', '-w', '-c', '-m', '-L', '-lw', '-cL', '--lines', '--words', '--bytes', '--chars', '--max-line-length', '--li', '-lwcmL']
TOTALS = ['--total=auto', '--total=always', '--total=only', '--total=never', '--total=al', '--total=n']
ODD = ['missing.txt', 'folder', '', '-', 'plain.txt/x', '/proc/self/comm', '/sys/kernel/mm/transparent_hugepage/enabled', '/dev/null', 'no such name']

CHECKS = [[flag, f] for flag in ('-l', '-w', '-c', '-L', '-m') for f in TEXT + ODD]
CHECKS += [['--', f] for f in TEXT + ODD]
CHECKS += [flags + [via + f] for via in '<|' for f in TEXT for flags in ([], ['-c'], ['-lL'])]
CHECKS += [['--files0-from=names0.txt'], ['--files0-from=-', '<names0.txt'], ['--files0-from=-', '|names0.txt', '-l'],
           ['--files0-from=names0.txt', 'plain.txt'], ['--files0-from=missing'], ['--files0-from=folder'], ['--files0-from=empty.txt'],
           ['--files0-from=plain.txt'], ['--files0-from=nul.txt'], ['--files0-from'], ['-x'], ['--nope'], ['--lines=3'], ['--total=huh', 'plain.txt'],
           ['--total=a', 'plain.txt'], ['--total='], ['--total'], ['--', '-l'], ['--', '-dash.txt'], ['-dash.txt'], ['plain.txt', '-l'],
           ['POSIXLY_CORRECT=1', 'plain.txt', '-l'], ['POSIXLY_CORRECT=1', '-w', 'spaces.txt'], ['plain.txt', '>full'],
           ['-', '-', '<plain.txt'], ['*', 'a$b', "it's not", 'tab\there', '\x01', '~x', '#x', 'x=y', '{', '"\'']]
WEIRD = ["it's", 'a\\b', '\x01', '\n', 'é', '1é', '"']
CHECKS += [[o + v, 'plain.txt'] for o in ('--total=', '--nope=', '--files0-from=') for v in WEIRD + ['']] + [['--files0-from=names0.txt', v] for v in WEIRD]


def random_case(rng):
    case = ['POSIXLY_CORRECT=1'] if rng.random() < .1 else []
    case += rng.sample(COLUMNS, rng.randint(0, 3)) + rng.sample(TOTALS, rng.random() < .3)
    names = [rng.choice(TEXT) if rng.random() < .8 else rng.choice(ODD) for _ in range(rng.randint(0, 4))]
    if rng.random() < .2:
        names.append(''.join(rng.choices('ab \'"$`\\!*?[]{}~#=;&|<>()^%\n\t\x01\x7f,.:@+-_', k=rng.randint(1, 5))).lstrip('-<|'))
    case += names
    rng.shuffle(case) if case[:1] != ['POSIXLY_CORRECT=1'] else None
    return case + [rng.choice('<|') + rng.choice(TEXT)]


BENCH = [['-l', '{text}'], ['-w', '{text}'], ['-c', '{text}'], ['-L', '{text}'], ['{text}']]
