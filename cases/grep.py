"""grep: what a pattern matches, what is printed for it, and which files are searched."""
STARTER = [a + ['-F', 'a', f] for a in ([], ['-c'], ['-v'], ['-n']) for f in TEXT]
WORDS = ['one', 'a', 'word', 'line 4', 'e', 'x', '1', 'missing words', ' ', '\t']
BASIC = ['a*', '^a', 'a$', '^$', '^', '$', '.', 'o.e', '[a-c]', '[^a-c]', '[[:digit:]]\\+', 'a\\|b', '\\(a\\)\\1', '\\<l', 'e\\>', '\\bo', '\\Bn', '\\w\\+', '\\W', '\\s', '\\S\\+$', 'a\\{2\\}', 'a\\{1,\\}b', 'x\\?1', '\\.', '*a', '^*', 'a^b', 'a$b', '\\(^a\\)', '\\(a\\|b\\)*c', '[]a]', '[a\\]', 'line 1[0-4]*$', '.*', 'n.*e', '\\xff', '[\\n]']
EXTENDED = ['a+', 'a|b', '(a|b)+', '(a)(b)\\2\\1', '(.)\\1', 'a?', 'a{2}', 'a{1', 'a{,2}b', 'a{,}', '()', '(|a)', 'a|', '|', '^(a|1)', '(^|x)b', '(a|b|1)$', '\\<(one|two)\\>', '[0-9]+ word[0-9]*5 ', '(one|three|word7)', '+a', '?', '{1}a', 'a**', 'a+?', '(a*)+', '(a*)*b', 'x{0}', '((((a))))', 'a|b|c|d|e|f|1', ')', 'a)', '\\(', '\\{', 'o{1,2}n?e']
BAD = ['[', 'a\\{1', '\\(', '\\)', 'a\\', '[[:foo:]]', '[:alpha:]', '[b-a]', 'a\\{2,1\\}', 'a\\{x\\}', '\\1', '[[.a.]]', '[[=a=]]', '[[.xx.]]', '\\d', '\\é', 'a\\{40000\\}', '[a', '[]', '[^]', '\\{1\\}', '[[:alpha:', '[:space:]x']
BAD_EXTENDED = ['(', '(a', 'a{2,1}', 'a{99999}', '\\1', '(a)\\2', '[', 'a\\', '*a', 'a|*b', '(*a)', '^*', '(+', '\\d', '\\"', '[:space:]']
SHOW = [[], ['-n'], ['-c'], ['-v'], ['-o'], ['-b'], ['-i'], ['-w'], ['-x'], ['-l'], ['-L'], ['-q'], ['-H'], ['-nb'], ['-ob'], ['-on'], ['-vn'], ['-vc'], ['-m2'], ['-vm3'], ['-a'], ['-an'], ['-ao'], ['-I'], ['-z'], ['-s'], ['-T'], ['-nT'], ['-HnbT'], ['--color=always'], ['--color=always', '-nHb'], ['--color=always', '-v'], ['--color=always', '-o'], ['-iw'], ['-ix'], ['-ow'], ['-ov'], ['-lv'], ['-cm1'], ['-om1'], ['-A1'], ['-B1'], ['-C2'], ['-2n'], ['-nA1', '-m2'], ['-vB2'], ['-A1', '-o'], ['-c', '-A1'], ['--color=always', '-nC1'], ['-A1', '--group-separator=X Y'], ['-A1', '--no-group-separator'], ['-Z'], ['-lZ'], ['-HZn']]
RUNS = ['plain.txt', 'fields.txt', 'repeat.txt', 'letters.txt', 'spaces.txt', 'no_newline.txt', 'nul.txt', 'every_byte.bin', 'bad_utf8.txt', 'empty.txt', 'only_newlines.txt', 'crlf.txt', 'patterns.txt']

TRICKY = ['a^*b', 'a\\<*b', '(^*b)', '^{1}a', '{1}a', 'a\\b*b', '$+a', '^$*', '(a|^)*b', '(^|a)b', '(a|b$)', '(^a|b)+$', '(a)*\\1b', '(a|ab)(c|bcd)?', '((a)|b)*\\2', '(a(b)?)\\1', '(a?)(b?)\\1', '(\\<a)\\1', 'a.*b.*c|b', '(b|a)*c?a', '.\\b.', '\\B.\\B', '[[:upper:][:digit:]]+', '[^[:alnum:]]+', '\\W\\w', 'X?Y?Z?0', '(X|Y)(Z|0)?1*', '[a-Z]', '[9-0]', '(((((a)))))\\5', '(a)|b\\1', 'a|b|', '(*)', '(+)', '(*))', '(a|*)', '(^*)', '*)']
MORE = ['\\(a\\|b\\)\\1*', '\\(*\\)', '\\(^*\\)', 'a\\|*b', 'a\\<*b', '\\<*b', '^**', '$*', 'a$*', '^$*', 'a*\\{2\\}', 'a\\{,2\\}b', 'a\\{0\\}b', '\\(a*\\)*\\1', '\\(a\\)*\\1', '\\+a', '\\?a', '^\\+a', '\\{1\\}a', '\\(\\{1\\}b\\)', '\\`a', "a\\'", '[[.a.]-c]', '[a[.-.]]', '[]-a]', '[%--]']
CONTEXT = [['-A2'], ['-B2'], ['-C1'], ['-3'], ['-1', '-n'], ['-A1', '-B3', '-b'], ['-A0'], ['-B1', '-v'], ['-C2', '-m3'], ['-A3', '-m1'], ['-A3', '-m1', '-v'], ['-B9999'], ['-A9999', '-n'], ['-A1', '-c'], ['-A1', '-l'], ['-A1', '-o'], ['-B1', '-H', '-T'], ['-C1', '--group-separator='], ['-C1', '--group-separator', '\t'], ['-12', '-n'], ['-A1', '-5'], ['-5A1']]
MANY = [['a', 'plain.txt', 'empty.txt', 'letters.txt'], ['-c', 'a', 'plain.txt', 'nope', 'repeat.txt'], ['-l', 'a', 'plain.txt', 'repeat.txt', 'spaces.txt'], ['-L', 'a', 'plain.txt', 'repeat.txt', 'empty.txt'], ['-h', 'a', 'plain.txt', 'repeat.txt'], ['-H', 'a', '<plain.txt'], ['a', '-', 'repeat.txt', '<plain.txt'],
    ['-A1', 'a', 'plain.txt', 'repeat.txt', 'no_newline.txt'], ['-c', 'a', '-', '-', '<plain.txt'], ['--label=x y', '-H', 'a', '<plain.txt'], ['-Lv', 'a', 'plain.txt', 'empty.txt'], ['-m1', 'a', 'repeat.txt', 'letters.txt'], ['-Z', 'a', 'repeat.txt', 'letters.txt'], ['-q', 'a', 'nope', 'repeat.txt'], ['-q', 'a', 'repeat.txt', 'nope'], ['-q', 'zz', 'repeat.txt', 'nope'],
    ['a', "quote's.txt", 'with space.txt', 'new\nline.txt', '--', '-dash.txt'], ['i', "quote's.txt", 'with space.txt', 'new\nline.txt', '-dash.txt'], ['-s', 'a', 'nope', 'repeat.txt'], ['a', 'folder'], ['-s', 'a', 'folder'], ['a', 'folder', 'repeat.txt'], ['-d', 'skip', 'a', 'folder', 'repeat.txt'], ['-r', 'a', 'folder'], ['-r', 'a', 'folder', 'repeat.txt'], ['a', ''], ['a', 'plain.txt/x'], ['--exclude=*.txt', 'a', 'repeat.txt'], ['--include=r*', 'a', 'repeat.txt', 'plain.txt'], ['--exclude=r*', '--include=*.txt', 'a', 'repeat.txt', 'plain.txt'], ['--include=*.txt', '--exclude=r*', 'a', 'repeat.txt', 'plain.txt', 'every_byte.bin'], ['--exclude-from=names0.txt', 'a', 'plain.txt'],
    ['a', 'nul.txt', 'repeat.txt'], ['-H', 'a', 'nul.txt'], ['-s', 'a', 'nul.txt'], ['-I', 'a', 'nul.txt', 'repeat.txt'], ['-c', '-I', 'a', 'nul.txt', 'repeat.txt'], ['-lI', 'a', 'nul.txt', 'repeat.txt'], ['-LI', 'a', 'nul.txt', 'repeat.txt'], ['-vI', 'a', 'nul.txt'], ['--color=always', '-H', 'a', 'nul.txt'], ['--binary-files=text', 'b', 'nul.txt'], ['--binary-files=binary', 'b', 'nul.txt'], ['--binary-files=without-match', 'b', 'nul.txt']]
WRONG = [[], ['-E'], ['-e'], ['-f'], ['-f', 'nope', 'plain.txt'], ['-f', 'folder', 'plain.txt'], ['-E', '-F', 'a', 'plain.txt'], ['-G', '-E', 'a', 'plain.txt'], ['-A', 'x', 'a', 'plain.txt'], ['-B', '-1', 'a', 'plain.txt'], ['-C', '', 'a', 'plain.txt'], ['-A', '1k', 'a', 'plain.txt'], ['-A', '99999999999999999999', 'a', 'plain.txt'], ['-m', 'x', 'a', 'plain.txt'], ['-m', '', 'a', 'plain.txt'], ['-m', '-5', 'a', 'plain.txt'], ['-m', '99999999999999999999', 'a', 'plain.txt'], ['-m0', 'a', 'plain.txt'], ['-m0', '-L', 'a', 'plain.txt'], ['-m0', '-c', 'a', 'plain.txt'], ['-m0', '(', '-E'],
    ['-d', 'x', 'a', 'plain.txt'], ['-d', 're', 'a', 'plain.txt'], ['-d', 'rec', 'a', 'folder'], ['-D', 'x', 'a', 'plain.txt'], ['-D', 'read', 'a', 'plain.txt'], ['--binary-files=x', 'a', 'plain.txt'], ['--no', 'a'], ['--files', 'a'], ['--fi', 'a'], ['--b', 'a'], ['--co', 'a'], ['--ex', 'a'], ['--re', 'a'], ['--in', 'a'], ['--line', 'a'], ['--nope', 'a'], ['--count=1', 'a'], ['--regexp'], ['-k', 'a', 'plain.txt'], ['-u', 'a', 'plain.txt'], ['-1x', 'a', 'plain.txt'], ['--contex', 'a', 'plain.txt'],
    ['--exclude-from=nope', 'a', 'plain.txt'], ['>full', 'a', 'repeat.txt'], ['>full', 'a', 'repeat.txt', 'nope'], ['>full', 'a', 'nope', 'repeat.txt'], ['>full', 'a', 'large.txt'], ['>full', 'line', 'many.txt'], ['>full', '-c', 'a', 'repeat.txt'], ['>full', '-q', 'a', 'repeat.txt'], ['>full', '-l', 'a', 'repeat.txt'], ['>full', 'zz', 'repeat.txt'], ['>full', 'a', 'large.txt', 'nope']]
LISTS = [['-f', 'words.txt'], ['-F', '-f', 'words.txt'], ['-f', 'empty.txt'], ['-f', 'one_newline.txt'], ['-f', 'only_newlines.txt'], ['-f', 'no_newline.txt'], ['-e', 'a', '-e', 'b'], ['-e', 'a', '-f', 'repeat.txt'], ['-f', '-', '<words.txt'], ['-f', 'repeat.txt', '-f', 'words.txt'], ['-f', 'crlf.txt'], ['-F', '-f', 'nul.txt'], ['-f', 'patterns.txt'], ['-E', '-f', 'patterns.txt'], ['-F', '-f', 'patterns.txt'], ['-e', 'a\nb\nab'], ['-E', 'a|b\nc*d'], ['-F', 'a\n\nb'], ['-e', '\\d', '-e', 'x'], ['-e', '\\d', '-e', 'a*'], ['-e', '\\d', '-e', '\\d'], ['-E', '(a)\\1\n(b)\\1'], ['-E', '(a)\n\\1'], ['-e', '\\(a\n\\)'], ['-e', '\\+\na'], ['-E', '\\+\na'], ['-e', '\\.\n\\d'], ['-ie', '\\d\nx'], ['-we', '\\d\nx'], ['-e', '\\]\n\\/'], ['-e', '\\<\n\\/'], ['-e', '\\}\n\\/'], ['-e', '*a\n\\/'], ['-Ee', '{\n\\/'], ['-Ee', ')\n\\/'], ['-e', '$a\n\\/'], ['-e', 'a^\n\\/']]
COLORS = ['mt=01;32', 'ms=1:mc=2:sl=3:cx=4:fn=5:ln=6:bn=7:se=8', 'rv:sl=3:cx=4', 'ne', 'xx=3', 'ms=x:sl=3', 'ms=', 'sl=3:ms=', 'ms=1::sl=3', 'ms=4=5', 'ne=1:sl=3', 'cx=2:rv=1']

CHECKS = STARTER + [[*s, w, f] for s in SHOW for w in ('a', 'e') for f in TEXT if not f.startswith(('large', 'long')) or s in SHOW[:13]]
CHECKS += [[*s, p, f] for s in SHOW for p in BASIC[::3] for f in RUNS[:8:2]] + [[*s, '-E', p, f] for s in SHOW for p in EXTENDED[::3] for f in RUNS[1:9:2]]
CHECKS += [[*s, p, f] for s in ([], ['-o'], ['-c'], ['-w'], ['-x'], ['-i']) for p in BASIC + MORE for f in RUNS[::2]] + [[*s, '-E', p, f] for s in ([], ['-o'], ['-c'], ['-w'], ['-i']) for p in EXTENDED + TRICKY for f in RUNS[::2]]
# The original prints no matches here for lines like `bab`, though it chooses them (NOTES.md).
CHECKS = [c for c in CHECKS if c[:3] != ['-o', '-E', '(^a|b)+$']]
CHECKS += [['-F', *s, p, f] for s in SHOW for p in WORDS + ['', 'a.b', '\\', 'a\nb', '\n', 'a\n'] for f in ('plain.txt', 'letters.txt')] + [['-F', *s, p, f] for s in ([], ['-c'], ['-n'], ['-m3']) for p in WORDS for f in ('many.txt', 'large.txt')]
CHECKS += [[*o, p, 'plain.txt'] for o in ([], ['-F'], ['-i'], ['-w']) for p in BAD] + [['-E', p, 'plain.txt'] for p in BAD_EXTENDED + TRICKY]
CHECKS += [[*c, p, f] for c in CONTEXT for p in ('a', 'line', '1') for f in ('repeat.txt', 'letters.txt', 'fields.txt', 'nul.txt', 'no_newline.txt', 'late_nul.txt')]
CHECKS += [*MANY, *WRONG] + [[*o, *l, f] for l in LISTS for o in ([], ['-o'], ['-c'], ['-x'], ['-w']) for f in ('letters.txt', 'plain.txt')]
CHECKS += [[*s, p, f] for f in ('late_nul.txt', 'blocks.txt') for p in ('a', 'needle', 'after', '^[0-9]*7 a', 'zz') for s in ([], ['-c'], ['-n'], ['-v'], ['-vn'], ['-b'], ['-o'], ['-l'], ['-L'], ['-q'], ['-a'], ['-an'], ['-I'], ['-In'], ['-cI'], ['-z'], ['-A1'], ['-nB2'], ['-m9'], ['-H'], ['-c', '-v'], ['-i'], ['-w'])]
CHECKS += [[f'GREP_COLORS={c}', '--color=always', *s, 'a', f] for c in COLORS for s in ([], ['-n'], ['-v'], ['-C1', '-H'], ['-vA1'], ['-o'], ['-c', '-H']) for f in ('repeat.txt', 'crlf.txt')] + [[f'GREP_COLOR={c}', '--color=always', 'a', 'repeat.txt'] for c in ('1;33', '', 'x', '4;')] + [['--color', 'a', 'repeat.txt'], ['--colour=auto', 'a', 'repeat.txt'], ['--color=never', 'a', 'repeat.txt'], ['--color=yes', 'a', 'repeat.txt']]
CHECKS += [[*s, p, i] for p in ('a', 'e', 'zz') for i in ('<repeat.txt', '<many.txt', '|repeat.txt', '|many.txt', '<nul.txt', '|nul.txt', '<empty.txt') for s in ([], ['-c'], ['-m1'], ['-m2', '-A1'], ['-q'], ['-l'], ['-n'], ['-D', 'skip'], ['--line-buffered'], ['-U'], ['-T', '-n'], ['-cm1'], ['-vm1'])]
POSITION = True


def referring(rng, extended):
    """A pattern that refers back to a group. Repeats inside a repeated group are left out: there the
    original misses matches that exist (NOTES.md)."""
    slash = '' if extended else '\\\\'
    group = slash + '(' + rng.choice(['a', '.', 'a' + slash + '|b', 'ab', '[a-c]', 'X' + slash + '|', '[^a]b', '\\\\w', slash + '(a' + slash + ')b', 'l']) + slash + ')'
    times = rng.choice(['', '', '', '*', slash + '+', slash + '?', slash + '{2' + slash + '}'])
    return rng.choice(['', '^', 'b', '.', 'a*', '\\\\<']) + group + times + rng.choice(['', 'b', '.*', 'c*', '\\\\b']) + '\\\\1' + rng.choice(['', '$', 'a', '*', slash + '{2' + slash + '}', '.*b'])


def random_pattern(rng, extended, depth=0):
    """A pattern that is nearly always correct, and now and then odd."""
    slash = '' if extended else '\\'
    if depth == 0 and rng.random() < .1:
        return referring(rng, extended)
    out = ''
    for _ in range(rng.choice([1, 1, 2, 2, 3, 4])):
        kind = rng.random()
        if kind < .5:
            piece = rng.choice(['a', 'b', 'c', 'X', '0', '1', ' ', 'A', 'ab', 'line', 'o'])
        elif kind < .7:
            piece = rng.choice(['.', '[ab]', '[^a]', '[a-c]', '[[:digit:]]', '[X-Z0]', '\\w', '\\W', '\\s', '\\S', '[^[:space:]]'])
        elif kind < .8:
            out += rng.choice(['^', '$', '\\<', '\\>', '\\b', '\\B'])
            continue
        elif kind < .95 and depth < 2:
            piece = slash + '(' + random_pattern(rng, extended, depth + 1) + rng.choice(['', '', slash + '|' + random_pattern(rng, extended, depth + 1)]) + slash + ')'
        else:
            piece = 'a'
        out += piece + rng.choice(['', '', '', '', '*', slash + '+', slash + '?', slash + '{2' + slash + '}', slash + '{1,2' + slash + '}', slash + '{0,' + slash + '}'])
    if depth == 0 and rng.random() < .2:
        out += slash + '|' + random_pattern(rng, extended, 1)
    return out


def random_case(rng):
    case = []
    for _ in range(rng.choice([0, 1, 1, 2, 3])):
        case += rng.choice([['-n'], ['-c'], ['-v'], ['-o'], ['-b'], ['-i'], ['-w'], ['-x'], ['-H'], ['-T'], ['-a'], ['-z'], ['-l'], ['-L'], ['-m%d' % rng.randrange(4)], ['-A%d' % rng.randrange(4)], ['-B%d' % rng.randrange(4)], ['-C%d' % rng.randrange(3)], ['--color=always'], ['-Z'], ['-s'], ['-I']])
    kind = rng.random()
    if kind < .45:
        case += ['-E', '-e', random_pattern(rng, True)]
    elif kind < .8:
        case += ['-e', random_pattern(rng, False)]
    else:
        case += ['-F', '-e', rng.choice(WORDS + ['ab', 'X', 'Ya', '0b', 'one\ntwo'])]
    if rng.random() < .15:
        case += ['-e', rng.choice(WORDS)]
    return case + rng.sample(RUNS + ['words.txt'], rng.choice([1, 1, 1, 2]))


def tree(*arguments):
    """Searches a folder tree that has links, a loop, a pipe, odd names and a folder that can't be read."""
    def play(command, folder):
        import os, subprocess
        for path, text in {'d/f': 'a\n', 'd/e/g.c': 'ab\n', 'd/e/deep/x.txt': 'xa\nb\n', 'd/.hidden': 'a h\n', 'd/bin': 'a\0\n', 'd/e/none': 'zz\n', 'other/f': 'a other\n', 'd/sp ace/-f': 'a\n'}.items():
            os.makedirs(os.path.join(folder, os.path.dirname(path)), exist_ok=True)
            with open(os.path.join(folder, path), 'w') as handle:
                handle.write(text)
        os.symlink('../other', os.path.join(folder, 'd/link'))
        os.symlink('f', os.path.join(folder, 'd/file_link'))
        os.symlink('nowhere', os.path.join(folder, 'd/broken'))
        os.symlink('../../d', os.path.join(folder, 'd/e/loop'))
        # Links are followed and pipes are read with `-R`, which would wait for a writer.
        if '-R' not in arguments and '-Rs' not in arguments:
            os.mkfifo(os.path.join(folder, 'd/pipe'))
        os.mkdir(os.path.join(folder, 'd/closed'), 0)
        with open(os.path.join(folder, 'd/secret'), 'w') as handle:
            os.fchmod(handle.fileno(), 0)
        try:
            done = subprocess.run(command + list(arguments), cwd=folder, stdin=subprocess.DEVNULL, capture_output=True, env={**os.environ, 'LC_ALL': 'C'}, timeout=20)
        finally:
            os.chmod(os.path.join(folder, 'd/closed'), 0o755)
        # The order in a folder depends on the file system, and differs between two folders.
        return done.returncode, b'\n'.join(sorted(done.stdout.split(b'\n'))), b'\n'.join(sorted(done.stderr.split(b'\n')))
    play.about = arguments
    return play


def itself(*arguments, mode='ab'):
    """Prints into a file that is also searched."""
    def play(command, folder):
        import os, subprocess
        path = os.path.join(folder, 'same')
        with open(path, 'wb') as handle:
            handle.write(b'a\nb\n')
        with open(path, mode) as out:
            done = subprocess.run(command + list(arguments) + ['same'], cwd=folder, stdout=out, stderr=subprocess.PIPE, env={**os.environ, 'LC_ALL': 'C'})
        return done.returncode, open(path, 'rb').read(), done.stderr
    play.about = ['into itself', *arguments]
    return play


SCENARIOS = [tree(*a) for a in (['-r', 'a', 'd'], ['-r', 'a'], ['-R', '-r', 'a', 'd'], ['-R', '-d', 'recurse', 'a', 'd'], ['-r', '-R', 'a', 'd'], ['-R', '-d', 'read', 'a', 'd'], ['-c', '--exclude-dir=d', 'a', 'd', 'd/'], ['-R', '--exclude-dir=e', 'a', 'd'], ['-L', 'a', 'd', 'd/f'], ['-cs', 'a', 'd'], ['-l', 'a', 'd', 'd/f'], ['-Hcv', 'a', 'd/e'], ['-r', 'a', '.'], ['-R', 'a', 'd'], ['-R', 'a', 'd/e'], ['-rn', 'a', 'd', 'other'], ['-rc', 'a', 'd'], ['-rl', 'a', 'd'], ['-rL', 'a', 'd'], ['-rh', 'a', 'd'], ['-rq', 'a', 'd'], ['-rs', 'a', 'd'], ['-Rs', 'a', 'd'], ['-rI', 'a', 'd'], ['-r', 'a', 'd/'], ['-r', 'a', 'd//'], ['-r', 'a', './d/e'], ['-r', 'a', 'd/link'], ['-r', 'a', 'd/link/'], ['-r', 'a', 'd/file_link'], ['a', 'd/broken'], ['a', 'd/closed'], ['a', 'd/secret'], ['-r', 'a', 'd/closed'], ['-r', 'a', 'd/broken'],
    ['-r', '--include=*.c', 'a', 'd'], ['-r', '--exclude=*.c', 'a', 'd'], ['-r', '--exclude=f', 'a', 'd'], ['-r', '--exclude=f', 'a', 'd/f'], ['-r', '--exclude=d/f', 'a', 'd'], ['-r', '--exclude=d/f', 'a', 'd/f'], ['-r', '--exclude-dir=e', 'a', 'd'], ['-r', '--exclude-dir=d', 'a', 'd'], ['-r', '--exclude-dir=d', 'a', 'd/'], ['-r', '--exclude-dir=.', 'a'], ['-r', '--exclude-dir=.', 'a', '.'], ['-r', '--exclude-dir=e/', 'a', 'd'], ['-r', '--exclude-dir=d/e', 'a', 'd'], ['-r', '--exclude-dir=*', 'a', 'd'], ['-r', '--exclude-dir=e', 'a', 'd/e'], ['-r', '--exclude=[f-h]*', 'a', 'd'], ['-r', '--exclude=.*', 'a', 'd'], ['-r', '--include=f', '--exclude=*', 'a', 'd'], ['-r', '--exclude=*', '--include=f', 'a', 'd'], ['-r', '--include=f', '--exclude-dir=link', 'a', 'd', 'other'],
    ['--exclude-dir=d', 'a', 'd', 'd/f'], ['--exclude=e', '-r', 'a', 'd'], ['-d', 'recurse', 'a', 'd'], ['-d', 'skip', 'a', 'd', 'd/f'], ['-D', 'skip', 'a', 'd/pipe', 'd/f'], ['-r', '-D', 'skip', 'a', 'd'], ['-r', '--color=always', '-n', 'a', 'd'], ['-rZ', 'a', 'd'], ['-rm1', '-A1', 'a', 'd/e/deep'], ['-rv', 'a', 'd/e'], ['-r', '-e', 'a', '--', 'd/sp ace'], ['-r', 'a', 'd/sp ace/-f'], ['-r', 'zz', 'd'], ['-r', 'a', 'nope'], ['-r', 'a', 'd', 'nope'], ['-rq', 'a', 'nope', 'd'])]
SCENARIOS += [itself(*a) for a in (['a'], ['-q', 'a'], ['-c', 'a'], ['-m1', 'a'], ['-m2', 'a'], ['-l', 'a'], ['-L', 'a'], ['-v', 'a'], ['-s', 'a'], ['zz'])] + [itself('a', mode='r+b')]
# Every pattern is found in the small input too.
BENCH = [['-F', 'xxmala', '{text}'], ['-c', 'a', '{text}'], ['-v', 'needle', '{text}'], ['-n', '-i', 'XXMALA', '{text}'], ['-E', 'needle|thread|xxmala', '{text}'],
         ['-c', '-E', '[aeiou][a-z]+a ', '{text}'], ['-w', '-E', '[a-m]+|xxmala', '{text}'], ['-o', '-E', '[a-f]+', '{text}'], ['-c', '-E', '([a-z])\\1', '{text}'],
         ['-C1', 'xxmala', '{text}'], ['-x', '.*[a-f]', '{text}']]
