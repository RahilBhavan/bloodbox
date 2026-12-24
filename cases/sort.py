ORDER = [[], ['-n'], ['-g'], ['-h'], ['-M'], ['-V'], ['-R', '--random-source=random.bin'], ['-f'], ['-d'], ['-i'], ['-df'], ['-dfi'], ['-b'], ['-Vf'], ['-Rf', '--random-source=random.bin'], ['-id'], ['-Vd']]
HOW = [[], ['-r'], ['-u'], ['-s'], ['-ru'], ['-rs'], ['-us']]
KEYS = [['-k2'], ['-k2,2'], ['-k1.2,1.3'], ['-k2b,3'], ['-k2.2b,3.1b'], ['-t:', '-k2'], ['-t', ' ', '-k2,2n'], ['-k1,1n', '-k2r'], ['-k2,1'], ['-k3,3', '-k1,1r'], ['-k1.2'], ['-k9'], ['+1'], ['+0.1', '-1.2'], ['+1b', '-2n'], ['-k1,1.0'], ['-t0', '-k1,1', '-k2g'], ['-k1,1f', '-k1,1']]
RUNS = ['plain.txt', 'fields.txt', 'repeat.txt', 'letters.txt', 'spaces.txt', 'nul.txt', 'every_byte.bin', 'numbers.txt', 'versions.txt', 'mixed.txt', 'stamps.txt']

CHECKS = [[*o, *h, f] for o in ORDER for h in HOW for f in RUNS] + [[*h, f] for h in HOW for f in TEXT]
CHECKS += [[*o, *k, f] for o in ORDER[:8] for k in KEYS for f in ('spaces.txt', 'mixed.txt', 'fields.txt')]
CHECKS += [[*k, *h, f] for k in KEYS for h in HOW[1:] for f in ('spaces.txt', 'mixed.txt')]
CHECKS += [[*o, f] for o in ORDER for f in ('many.txt', 'large.txt')] + [[*k, 'large.txt'] for k in KEYS] + [['-u', '-k2.1,2.6', 'large.txt'], ['-rsk2.1,2.5', 'large.txt'], ['--parallel=1', 'large.txt'], ['--parallel=3', 'large.txt']]
CHECKS += [[*k, *h, 'stamps.txt'] for k in KEYS + [['-k1,1', '-k3,3'], ['-k2,2f', '-k1,1r'], ['-fk2'], ['-fk2,2', '-k3,3n']] for h in HOW]
CHECKS += [['-z', *o, f] for o in ORDER for f in ('nul.txt', 'names0.txt', 'random.bin', 'every_byte.bin')] + [['-z', '-k2', f] for f in ('nul.txt', 'random.bin')]
CHECKS += [[o, *k, f] for o in ('-c', '-C', '-cu', '-cr') for k in ([], ['-k2'], ['-n']) for f in TEXT + ['numbers.txt', 'ordered.txt']] + [['-cz', 'nul.txt'], ['-cz', 'random.bin']]
CHECKS += [['-c', *o, f] for o in ([], ['-u'], ['-n'], ['-ns'], ['-snu'], ['-k2,2'], ['-r'], ['--parallel=2', '-ns']) for f in ('steps.txt', 'steps_late.txt', 'steps_twice.txt', 'large.txt')] + [['-cs', '-k9', 'large.txt'], ['-c', '-s', '-k9', '<large.txt'], ['-c', '|steps_late.txt'], ['-C', 'steps_late.txt'], ['-cz', 'steps.txt']]
CHECKS += [['-m', *o, *f] for o in ([], ['-u'], ['-r'], ['-s', '-k2,2'], ['-n'], ['-nu'], ['-nsu']) for f in (['steps.txt'], ['steps.txt', 'steps.txt'], ['steps.txt', 'large.txt'], ['steps.txt', 'ordered.txt', 'no_newline.txt'], ['steps.txt', 'folder'], ['steps.txt', 'missing.txt'])]
CHECKS += [['-ms', *o, 'large.txt', 'steps.txt'] for o in (['-k9'], ['-uk9'], ['-k9', '-z'])] + [['-m', 'steps.txt', 'empty.txt', 'steps.txt', '>full'], ['-m', 'steps.txt', '-', '<steps.txt'], ['-m', '--parallel=1', 'steps.txt', 'steps.txt']]
CHECKS += [['-m', *h, f, g] for h in HOW for f in ('ordered.txt', 'plain.txt', 'repeat.txt', 'empty.txt') for g in ('ordered.txt', 'letters.txt', 'no_newline.txt')] + [['-m', 'spaces.txt'], ['-m', '-u', 'repeat.txt'], ['-mn', 'numbers.txt', 'many.txt']]
CHECKS += [[*o, via + f] for o in ([], ['-n'], ['-c']) for f in TEXT for via in '<|']
CHECKS += [[*o, 'plain.txt', '-', 'no_newline.txt', 'repeat.txt', '<letters.txt'] for o in ([], ['-u'], ['-s', '-k2'], ['-m'], ['-c'])] + [['-', '-', '<plain.txt'], ['large.txt', '-', 'many.txt', '|large.txt'], ['']]
NUMBERS = ['', '0', '1', '2', '-1', '+1', ' 1', '1 ', 'x', '1x', '0x1', '1k', '1K', '1b', '1%', '101%', '1kB', '1KiB', '1Q', '1E', '15E', '16E', '1c', '1t', '99999999999999999999', '18014398509481983', '18014398509481984', '01']
# With -S 0 the original needs a temporary file even for this.
CHECKS += [[o, n, '-T', 'folder', 'plain.txt'] for o in ('-S', '--parallel', '--batch-size') for n in NUMBERS if o != '--parallel' or len(n) < 9]   # it runs out of memory
WEIRD = ["it's", 'a\\b', '\x01', '\n', 'é', '1é', '"', 'a b']
CHECKS += [[*o, v] for o in (['-k'], ['-t'], ['-S'], ['--parallel'], ['--batch-size'], ['--sort'], ['-c'], ['-c', 'a'], ['--files0-from=names0.txt'], ['--files0-from'], ['-o', '/dev/full', 'plain.txt'], ['plain.txt', '-o'], ['-R', 'plain.txt', '--random-source'], []) for v in WEIRD]
SPECS = ['', '0', '1,', '1.', '1,0', '1.0', '1,1.0', '1,1.', '1,x', '1n,1x', '1x', '1,2,3', '1.2.3', '-1', ' 1', '+1', '1, 2', '99999999999999999999', '1.99999999999999999999', '1,99999999999999999999.99999999999999999999', '1nn', '1gn', '1Mn', '1d,1n', '1fR', '1VR', '1i,2h', '1,1é', '1bdfr,2b', '1n,', '1.x']
CHECKS += [['--random-source=random.bin', '-k', s, 'mixed.txt'] for s in SPECS] + [['-n', '-k', s, 'mixed.txt'] for s in ('1', '1b', '1r', '1d', '1,1f')]
OLD = ['+0', '+1', '+1.1', '+1x', '+', '+.1', '+1.', '+0n', '+1b', '+1.0b', '+99999999999999999999', '+99999999999999999999.1b', '+0.99999999999999999999']
CHECKS += [[a, *b, 'mixed.txt'] for a in OLD for b in ([], ['-1'], ['-2.1'], ['-0'], ['-1x'], ['-1.'], ['-2r'], ['-0.2'], ['--', '-1'], ['-k1'])] + [['POSIXLY_CORRECT=1', '+1', '-2', 'mixed.txt'], ['POSIXLY_CORRECT=1', 'mixed.txt', '-r'], ['mixed.txt', '-r'], ['--', '+1'], ['--', 'plain.txt', '+1'], ['plain.txt', '--', '+1'], ['POSIXLY_CORRECT=1', 'plain.txt', '+1'], ['mixed.txt', '+1', '-2'], ['+1', '-r', '-2', 'mixed.txt']]
CHECKS += [['-t', t, '-k2', 'fields.txt'] for t in ('', ':', '::', '\\0', '\\n', 'é', ' ', '\\')] + [['-t:', '-t', 'x'], ['-t:', '-t:', 'fields.txt'], ['-t', '\\0', '-k2', 'nul.txt'], ['-z', '-t', '\n', '-k2', 'plain.txt']]
CHECKS += [['--sort=' + w, 'mixed.txt'] for w in ('n', 'numeric', 'g', 'h', 'month', 'v', 'x', '', 'm')] + [['--check=' + w, 'mixed.txt'] for w in ('quiet', 's', 'd', 'x', '', 'diagnose-first', "it's")] + [['--sort', '']]
CHECKS += [[*o, 'plain.txt'] for o in (['-gn'], ['-gM'], ['-dn'], ['-in'], ['-fn'], ['-Mi'], ['-hd'], ['-RM'], ['-VR', '--random-source=random.bin'], ['-Vd'], ['-nh'], ['-hgnMRV'], ['-dfin'], ['-nrbd'], ['-cC'], ['-c', '-o', 'x'], ['-C', '-o', 'x'], ['-cm'], ['-n', '--sort=month'], ['-nd', '-k1n'], ['-nd', '-k1b'], ['-nd', '-k1'], ['-y5'], ['-y', '5'], ['-y'], ['-y', '-r'], ['-y', '-x'], ['-y', '-5'], ['-y', ''], ['-y5x'], ['-y', '+1'], ['-ry', '5x'], ['-Tx', '-Ty'], ['-T'], ['-1'], ['-x'], ['--nope'], ['--s'], ['--r'], ['--ran'], ['--compress-program=a', '--compress-program=b'], ['--compress-program=a'], ['-o', 'x', '-o', 'y'], ['--random-source=a', '--random-source=b'], ['--random-source=missing.txt'], ['-R', '--random-source=missing.txt'], ['-R', '--random-source=plain.txt'], ['-R', '--random-source=empty.txt'], ['-R', '--random-source=folder'])]
CHECKS += [['missing.txt'], ['folder'], ['folder', 'missing.txt'], ['missing.txt', 'folder'], ['plain.txt', 'folder'], ['-c', 'missing.txt'], ['-c', 'folder'], ['-c', 'a', 'b'], ['-C', 'a', "it's"], ['-m', 'missing.txt'], ['-m', 'folder'], ['-', '<folder'], ['/dev/null'], ["quote's.txt"], ['-c', 'new\nline.txt', 'x'], ['-cu', 'repeat.txt'], ['with space.txt', '--', '-dash.txt'], ['-c', 'with space.txt'], ['it\'s'], ['a b'],
           ['plain.txt', '>full'], ['large.txt', '>full'], ['page.txt', '>full'], ['many.txt', '>full'], ['-m', 'many.txt', '>full'], ['empty.txt', '>full'], ['-o', '/dev/full', 'plain.txt'], ['-o', '/dev/full', 'large.txt'], ['-o', '/dev/stdout', 'plain.txt'], ['-o', 'folder', 'plain.txt'], ['-o', 'no/such', 'plain.txt'], ['-o', 'no/such', 'missing.txt'], ['-o', 'no/such', 'folder'], ['-o', '', 'plain.txt'], ['plain.txt', '-o', '/dev/stdout'],
           ['--files0-from=names0.txt'], ['--files0-from=missing.txt'], ['--files0-from=folder'], ['--files0-from=empty.txt'], ['--files0-from=nul.txt'], ['--files0-from=names0.txt', 'a'], ['--files0-from=-', '<names0.txt'], ['--files0-from=-', '|names0.txt'], ['--files0-from=-', '<empty.txt'], ['--files0-from=names0.txt', '-c'], ['--files0-from=dash0.txt', '<plain.txt'], ['--files0-from=-', '<dash0.txt'], ['--files0-from=names0.txt', '-m'], ['--files0-from=plain.txt']]


def key(rng):
    end = lambda: rng.choice(['', '.%d' % rng.randrange(1, 5)]) + rng.choice(['', '', rng.choice('bdfghiMnrRV'), 'b'])
    return '-k%d%s' % (rng.randrange(1, 5), end()) + rng.choice(['', ',%d%s' % (rng.randrange(1, 5), rng.choice(['', '.0', '.%d' % rng.randrange(1, 5)]) + rng.choice(['', '', 'b', 'r', 'n']))])


def random_case(rng):
    case = [] if rng.random() < .3 else list(rng.choice(ORDER))
    case += rng.choice(HOW)
    for _ in range(rng.choice([0, 1, 1, 2, 3])):
        case.append(key(rng))
    if rng.random() < .3:
        case.append('-t' + rng.choice([':', ' ', 'a', '.', '1', '\\0']))
    if rng.random() < .15:
        case.append(rng.choice(['-c', '-C', '-m']))
    if rng.random() < .1:
        case.append('-z')
    case += [rng.choice(TEXT + RUNS * 6)] if rng.random() < .8 or '-c' in case or '-C' in case else rng.sample(RUNS, 2)
    if '-m' in case:   # beyond 16 files the original merges in rounds
        case = case[:16]
    return ['--random-source=random.bin', *case]


def shuffled(command, folder):
    """Without a source the order differs every time, but equal lines stay together and nothing is lost."""
    import os, subprocess
    lines = [b'%d\n' % (i % 700) for i in range(5000)]
    seen = []
    for _ in range(2):
        done = subprocess.run(command + ['-R'], input=b''.join(lines), capture_output=True, env={**os.environ, 'LC_ALL': 'C'})
        seen.append(done.stdout.splitlines(True))
    groups = sum(a != b for a, b in zip(seen[0], seen[0][1:])) + 1
    return done.returncode, b'%d groups, same lines %d, two orders differ %d' % (groups, sorted(seen[0]) == sorted(lines), seen[0] != seen[1]), done.stderr


def onto_itself(command, folder):
    import os, subprocess
    path = os.path.join(folder, 'both')
    with open(path, 'wb') as handle:
        handle.write(b'c\nb\na')
    os.chmod(path, 0o640)
    done = subprocess.run(command + ['-o', 'both', 'both'], cwd=folder, capture_output=True, env={**os.environ, 'LC_ALL': 'C'})
    return done.returncode, open(path, 'rb').read() + b'%o' % os.stat(path).st_mode, done.stderr


shuffled.about, onto_itself.about = ['-R without a source'], ['-o onto an input']
SCENARIOS = [shuffled, onto_itself]
BENCH = [['{text}'], ['-n', '{text}'], ['-k', '2,2', '{text}'], ['-u', '{text}'], ['-f', '-r', '{text}'], ['-t', ' ', '-k', '3,3', '-k', '1,1', '{text}'], ['-c', '-s', '-k', '50', '{text}'], ['-m', '{text}', '{text}']]
