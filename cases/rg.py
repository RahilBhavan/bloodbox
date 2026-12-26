"""rg: patterns, which files are searched, and every way to print what was found, in random folders."""
import os, random, re, subprocess

NAMES = ['a', 'b.txt', 'c.md', 'd.py', 'e.rs', 'Makefile', '.hid', '.env.txt', 'f g', 'x{y', 'é.txt', 'n[1].c', 'UP.TXT', 'log.log', 't.json', 'main.js', '-dash', 'a.b.c', '#h#', '!bang']
FOLDERS = ['src', 'doc', '.cfg', 'a b', 'build', 'Deep', 'src2', 'n[1]']
WORDS = [b'foo', b'bar', b'Foo', b'foobar', b'foo-bar', b'a', b'b', b'ab', b'12', b'x_1', 'é'.encode(), '日本'.encode(), b'', b'  ', b'\t', b'the end', b'FOO', b'foofoo', b'.', b'$5']
GLOBS = ['*.txt', '*.md', 'a', 'src', 'src/', '/src', '/a', 'src/a', 'src/*', '**/a', 'src/**', '**/src/*.txt', '*', '!*', '!a', '!*.txt', '!src/', '*.{txt,md}', '[a-c]*', '[!a]*', '?', '\\!bang', '\\#h#', '# note', '', 'a ', 'a\\ ', 'a/', '!/src/a', 'x\\{y', 'n\\[1\\].c', '*/a', 'src/**/a', '**', '.*', '!.*', '!.hid', '!.cfg', '.cfg/', '*.log', 'log.*', '/*', '!/*.py', 'É.txt', 'é*', 'Deep/src', 'up.txt', '*.[tm]*', 'b.t?t', '//a', 'a//b', './a', '*a*', '***', 'a**', '**a', '{a,b}*', '{a,{b,c}*}', 'd*.p*']
BAD_GLOBS = ['[', '{a', 'a}', '[z-a]', 'a\\', '[a', '*.[', 'x[', '{[}', '[]', '[!]', '[]a]', '[a-]', '[-a]', 'a[b', '[^a]']
PATTERNS = ['foo', 'bar', 'Foo', 'a', 'b', '^', '$', '^$', 'o+', 'fo*', '\\bfoo\\b', '\\w+', '\\d+', '.', '.*', 'foo|bar', '(f)(o+)', '(?P<n>o)(.)?', 'zzz', '[^a-z]', 'é', '\\s$', '^\\s*', 'x_', 'a|b|1', 'end$', '^foo', '(?i)foo', 'foo.*bar', '\\$5', '-', '日', '\\p{L}+', 'o\\b', '(?:foo){2}', '\\S+\\s\\S+', '[[:upper:]]', 'line 1', 'needle', '\\x00', '(?-u:\\xff)']
SPANNING = ['foo\\n', '\\nfoo', 'a\\nb', '\\n\\n', '(?s).+', 'foo\\s+bar', '[^x]+', '\\n', '\\n$', '^\\n', '(?m)^a$', '\\A.', '.\\z', '(?s)foo.*?bar', 'r\\r?\\n', '\\s+', '(?-m)^foo', 'o\\n+(.)']
BAD = ['(', '[', 'a{2,1}', '*', 'a)', '\\q', '(?<n', '(?P<1>a)', '[z-a]', '\\p{Nope}', '(?=a)', '(a)\\1', 'a**', 'foo\\n', '\n', 'a\nb', '\\', '(?z)a', '[[:nope:]]', 'x{99999}']
REPLACE = ['X', '', '$1', '${1}x', '$n', '[$0]', '$$', '$9', '$1$2', '${n}', '$1x', 'é', '$', '${', 'a$ b', '\\n']
LIMIT = 20
SHOW = [['-n'], ['-N'], ['-c'], ['--count-matches'], ['-l'], ['--files-without-match'], ['-o'], ['-v'], ['-i'], ['-S'], ['-s'], ['-w'], ['-x'], ['-F'], ['-H'], ['-I'], ['--heading'], ['--no-heading'], ['-b'], ['--column'], ['--no-column'], ['--vimgrep'], ['-q'], ['--trim'], ['-0'], ['-a'], ['--binary'], ['--stats'], ['--json'], ['--passthru'], ['--crlf'], ['--null-data'], ['-p'], ['--color=always'], ['--color=always', '--colors=match:bg:blue'], ['--colors=path:none', '--color=always'], ['--color=always', '--colors=highlight:bg:yellow'], ['--include-zero'], ['--no-unicode'], ['--stop-on-nonmatch'], ['--context-separator=XX'], ['--no-context-separator'], ['--field-match-separator=\\t'], ['--field-context-separator=~'], ['--no-mmap'], ['--mmap'], ['-E', 'none'], ['--path-separator=+'], ['--line-buffered'], ['--block-buffered'], ['--max-columns-preview']]
WALK = [['--hidden'], ['-.'], ['-u'], ['-uu'], ['-uuu'], ['--no-ignore'], ['--no-ignore-dot'], ['--no-ignore-vcs'], ['--no-ignore-exclude'], ['--no-ignore-global'], ['--no-ignore-parent'], ['--no-ignore-files'], ['--no-require-git'], ['--ignore-file-case-insensitive'], ['--glob-case-insensitive'], ['-L'], ['--one-file-system'], ['-tpy'], ['-ttxt'], ['-Ttxt'], ['-tall'], ['-Tall'], ['-tmd', '-Tmd'], ['-Tmd', '-tmd'], ['--type-add=foo:*.{log,md}', '-tfoo'], ['--type-add=foo:include:md,py', '-tfoo'], ['--type-clear=txt', '-ttxt'], ['--no-messages'], ['--no-ignore-messages'], ['--ignore-file=ig'], ['--ignore-file=nope'], ['--files'], ['--files']]


def text(rng, late):
    """What a file holds. Now and then something that isn't text, or more than a block."""
    end = rng.choice([b'\n'] * 6 + [b'\r\n', b'\0'])
    kind = rng.random()
    if kind < .04:
        return b''
    lines = [rng.choice([b' ', b'', b'-', b' ']).join(rng.choices(WORDS, k=rng.choice([0, 1, 1, 2, 3, 5]))) for _ in range(rng.choice([1, 2, 5, 9, 30]))]
    if kind < .12:
        lines[rng.randrange(len(lines))] += rng.choice([b'\0', b'\xff\xfe', b'\xc3', b'\0\0foo', b'a\0b'])
    if kind > .97:
        lines = [b'%s line %d' % (rng.choice(WORDS), i) for i in range(9000)]
        if late and rng.random() < .7:
            lines[rng.randrange(9000)] += b' foo\0 needle'
    if .95 < kind < .97 and not late:
        lines.append(b'foo ' * 30_000 + b'needle')
    data = end.join(lines) + rng.choice([b'', end, end, end])
    if .12 < kind < .15:
        data = b'\xef\xbb\xbf' + data
    if .15 < kind < .18:
        big = rng.random() < .5
        data = (b'\xfe\xff' if big else b'\xff\xfe') + data.decode('utf-8', 'replace').encode('utf-16-be' if big else 'utf-16-le') + rng.choice([b'', b'', b'\0\xd8'])   # NOTES.md says why not one byte
    return data


def rules(rng):
    lines = rng.choices(GLOBS, k=rng.choice([1, 1, 2, 4])) + (rng.choices(BAD_GLOBS, k=rng.choice([1, 2])) if rng.random() < .15 else [])
    rng.shuffle(lines)
    return (rng.choice(['\n'] * 5 + ['\r\n']).join(lines) + rng.choice(['', '\n'])).encode()


def tree(rng, folder, depth=0, late=None):
    """Fills a folder. Returns the paths that are in it."""
    made = []
    # A thread that has seen a long line reads more at a time, and then notices a late NUL at once. So a folder has only one of the two.
    late = rng.random() < .5 if late is None else late
    for name in rng.sample(NAMES, rng.choice([1, 2, 4, 7])):
        made.append(name)
        with open(os.path.join(folder, name), 'wb') as f:
            f.write(text(rng, late))
    for name in ('.gitignore', '.ignore', '.rgignore'):
        if rng.random() < .22:
            with open(os.path.join(folder, name), 'wb') as f:
                f.write(rules(rng))
    if rng.random() < (.5 if depth == 0 else .1):
        os.makedirs(os.path.join(folder, '.git/info'))
        with open(os.path.join(folder, '.git/info/exclude'), 'wb') as f:
            f.write(rules(rng))
    if depth < 3:
        for name in rng.sample(FOLDERS, rng.choice([0, 1, 2, 3] if depth else [1, 2, 3])):
            os.mkdir(os.path.join(folder, name))
            made += [name] + [f'{name}/{x}' for x in tree(rng, os.path.join(folder, name), depth + 1, late)]
    if rng.random() < .15:
        os.symlink(rng.choice(['.', '..', 'a', 'src', 'nowhere']), os.path.join(folder, 'link'))
        made.append('link')
    return made


def command(rng, paths):
    while True:
        args, data = draw(rng, paths)
        # Here the original prints lines that don't belong there, some of them twice, and even crashes (NOTES.md).
        details = {'-v', '-r', '-o', '-p', '--json', '--vimgrep', '--color=always'}
        if not ('-U' in args and details & set(args) and any(re.match('-m[0-9]', x) for x in args)):
            return args, data


def draw(rng, paths):
    """Random arguments, and what goes to standard input if anything does."""
    args, data = [], None
    for _ in range(rng.choice([0, 1, 1, 2, 2, 3, 5])):
        args += rng.choice(SHOW)
    for _ in range(rng.choice([0, 0, 1, 2])):
        args += rng.choice(WALK)
    if rng.random() < .25:
        args += [rng.choice(['-g', '-g', '-g', '--iglob']), rng.choice(['', '', '!']) + rng.choice(GLOBS if rng.random() < .95 else BAD_GLOBS)]
    if rng.random() < .3:
        args += [f'-{rng.choice("ABC")}{rng.choice([0, 1, 1, 2, 5])}']
    if rng.random() < .1:
        args += [f'-m{rng.choice([0, 1, 1, 2, 3])}']
    if rng.random() < .1:
        args += [f'-M{rng.choice([0, 1, 5, 12, 40])}']
    if rng.random() < .1:
        args += [f'-d{rng.choice([0, 1, 2, 3])}']
    if rng.random() < .05:
        args += ['--max-filesize', rng.choice(['0', '10', '50', '1K', '1M'])]
    if rng.random() < .15:
        args += ['-r', rng.choice(REPLACE)]
    several = rng.random() < .15
    if several:
        args += ['-U'] + ['--multiline-dotall'] * (rng.random() < .3)
    args += rng.choice([['--sort', 'path']] * 4 + [['--sortr', 'path'], ['-j1'], ['-j3'], []])
    if '--files' not in args:
        pattern = lambda: rng.choice(BAD if rng.random() < .04 else SPANNING if several and rng.random() < .7 else PATTERNS)
        kind = rng.random()
        if kind < .8:
            args += ['-e', pattern()]
        elif kind < .9:
            args += ['-e', pattern(), '-e', pattern(), '-e', 'zqzq']   # NOTES.md says why there is a third
        else:
            args, data = args + ['-f', '-'], rng.choice(['\n', '\r\n']).join(pattern() for _ in range(rng.choice([0, 1, 2, 3]))).encode() + rng.choice([b'', b'\n'])
    kind = rng.random()
    if kind < .4:
        pass
    elif kind < .5:
        args += [rng.choice(['.', './', './', '..', '../top', '-', './.'])]
        if args[-1] == '-' and data is None:
            data = text(rng, True)
    else:
        args += ['--'] + [rng.choice(['', '', '', './']) + rng.choice(paths) + rng.choice([''] * 9 + ['/']) for _ in range(rng.choice([1, 1, 1, 2, 3]))]
        if rng.random() < .05:
            args.append('nope')
    return args, data


def neutral(args, code, out, err):
    """Results without times and without the order that threads give them."""
    out = re.sub(rb'"(elapsed|elapsed_total)":\{[^}]*\}', b'', out) if '--json' in args else out
    out = re.sub(rb'\n[0-9.]+ seconds', b'\n0 seconds', out) if '--stats' in args else out
    if '-q' in args and code == 0:   # how much is looked at before the first match is chance
        err = b''
    fixed = '--sort' in args or '--sortr' in args
    lines = [x if fixed else b''.join(sorted(re.split(rb'(?<=[\n\0])', x))) for x in (out,)]
    told = err.splitlines()
    if not fixed and '-j1' not in args:   # two threads of the original may both tell what is wrong with one ignore file
        told = set(told)
    return code, lines[0], b'\n'.join(sorted(told))


def ask(program, folder, args, data):
    env = {'PATH': os.environ['PATH'], 'HOME': os.path.join(os.path.dirname(folder), 'home'), 'LC_ALL': 'C'}
    done = subprocess.run(program + args, cwd=folder, capture_output=True, env=env, timeout=LIMIT, **({'stdin': subprocess.DEVNULL} if data is None else {'input': data}))
    return neutral(args, done.returncode, done.stdout, done.stderr)


def prepare(rng, folder):
    """A home folder with settings for git, and next to it the folder to search."""
    os.makedirs(os.path.join(folder, 'home/.config/git'))
    if rng.random() < .3:
        with open(os.path.join(folder, 'home/.config/git/ignore'), 'wb') as f:
            f.write(rules(rng))
    if rng.random() < .3:
        with open(os.path.join(folder, '.ignore' if rng.random() < .5 else '.gitignore'), 'wb') as f:
            f.write(rules(rng))
    top = os.path.join(folder, 'top')
    os.mkdir(top)
    paths = tree(rng, top)
    with open(os.path.join(top, 'ig'), 'wb') as f:
        f.write(rules(rng))
    return top, paths


def drawn(seed, count):
    def play(program, folder):
        rng = random.Random(seed)
        top, paths = prepare(rng, folder)
        results = []
        if len(program) > 1:   # the sandbox ends with the folder that it starts in
            program = program[:-2] + [top] + program[-1:]
        for _ in range(count):
            args, data = command(rng, paths)
            results.append(b'%r %r\n%b%b' % (args, *ask(program, top, args, data)))
        return 0, b'\n'.join(results).replace(folder.encode(), b'/folder'), b''
    play.about = f'random folder {seed}'
    return play


def grid(seed, count):
    """Limits, context and ways to print, all together on two small files, where the original has most of its odd rules."""
    texts = {'c': b'foo foo\nfoo 2\nx\n\nfoo 3 foo\nfoo 4\nq\nfoo 5', 'd': b'a 2\nb 2\n\nfoo 2\nx\nfoo\n', 'v': b'ab\n\ncd\nb\n\n\nxyz\n\nq\n', 'z': b'x\ny\n',
             'n': b'aaaa\nbb\0c\0d\ne\nx\ny\n', 'm': b'x\naaaa\0b\0c', 'r': b'a \r\nfoo 2\r\n\r\nx\rb\r\r\n2\r'}

    def play(program, folder):
        rng = random.Random(seed)
        top = os.path.join(folder, 'top')
        os.makedirs(os.path.join(folder, 'home'))
        os.mkdir(top)
        for name, data in texts.items():
            with open(os.path.join(top, name), 'wb') as f:
                f.write(data)
        if len(program) > 1:
            program = program[:-2] + [top] + program[-1:]
        results = []
        for _ in range(count):
            pattern = rng.choice(['foo', 'x', 'q', '2', '2$', '^', '^$', 'foo|\\n\\n', '2\\n', '(?s)2.*foo|b', '\\z', '\\n\\z', 'o\\b|\\z', '\\s$', 'b\\n\\n'])
            way = rng.choice([[], ['-U']]) if '\\n' not in pattern and '(?s)' not in pattern else ['-U']
            args = way + rng.choice([[], ['-v']]) + rng.choice([[], ['-A1'], ['-A3'], ['-A6'], ['-B2'], ['-C2'], ['--passthru']])
            args += [] if '-U' in way and '-v' in args else rng.choice([[], ['-m1'], ['-m2'], ['-m3']])   # NOTES.md says why
            args += rng.choice([[], ['-c'], ['--count-matches'], ['-o'], ['--json'], ['--stop-on-nonmatch'], ['--crlf'], ['--column'], ['-M2'], ['--vimgrep'], ['--color=always'], ['-r', '[$0]']])
            if '-U' in way and any(re.match('-m[0-9]', x) for x in args) and args[-1] in ('--json', '--vimgrep', '--color=always', '[$0]', '-o'):
                args = [x for x in args if not re.match('-m[0-9]', x)]
            args = ['-n', '--stats', *args, '-e', pattern, *rng.choice([[], ['./']]), *rng.sample(sorted(texts), rng.choice([1, 1, 2]))]
            if '--sort' not in args:
                args[:0] = ['--sort', 'path']
            if '-v' in args and './' in args and {'m', 'n'} & set(args):
                continue   # counts in a named binary file that is read, NOTES.md
            results.append(b'%r %r\n%b%b' % (args, *ask(program, top, args, None)))
        return 0, b'\n'.join(results).replace(folder.encode(), b'/folder'), b''
    play.about = f'grid {seed}'
    return play


ATOMS = ['a', 'b', 'c', 'ab', 'x', 'é', '日', 'K', 'k', 's', 'S', 'ſ', 'ß', '1', '0', ' ', '_', '-']
CLASSES = ['.', '\\w', '\\W', '\\d', '\\D', '\\s', '\\S', '[a-c]', '[^a]', '[^é]', '[à-ÿ]', '\\p{L}', '\\p{Lu}', '\\P{L}', '\\pN', '[[:alpha:]]', '[^\\w]', '[a-z&&[^b]]', '(?-u:\\w)', '(?-u:.)', '(?-u:\\xff)', '(?-u:[^a])', '\\p{Greek}', '[\\x{800}-\\x{ffff}]', '[日-本]']
PLACES = ['^', '$', '\\b', '\\B', '\\b{start}', '\\b{end}', '\\b{start-half}', '\\b{end-half}', '\\<', '\\>', '(?-u:\\b)', '(?-u:\\B)']


def some_pattern(rng, depth=0):
    out = ''
    for _ in range(rng.choice([1, 1, 2, 2, 3])):
        kind = rng.random()
        part = rng.choice(ATOMS) if kind < .45 else rng.choice(CLASSES) if kind < .7 else rng.choice(PLACES) if kind < .78 else 'a'
        if kind >= .78 and depth < 3:
            part = rng.choice(['(', '(?:', '(?i:']) + some_pattern(rng, depth + 1) + rng.choice(['', '|' + some_pattern(rng, depth + 1), '|']) + ')'
        if rng.random() < .3:
            part = (part if len(part) == 1 or part[0] in '([\\' else f'(?:{part})') + rng.choice(['*', '+', '?', '*?', '+?', '??', '{2}', '{1,2}', '{0,3}?', '{2,}'])
        out += part
    return out


def random_case(rng):
    pattern = some_pattern(rng)
    for _ in range(rng.choice([0, 0, 0, 1, 2])):   # something broken, to see what is said about it
        k = rng.randrange(len(pattern) + 1)
        pattern = pattern[:k] + rng.choice(['(', ')', '[', ']', '{', '}', '*', '\\', '-', '&&', '(?', '(?P<n>', '\\p{x', '\\x{', '{2,1}', '[:alpha:]', '\\q', '\\<', '|', '(?x) #', '(?=']) + pattern[k + rng.choice([0, 0, 1]):]
    # The second branch is never found. Without it, the original overlooks some matches for patterns that begin with a place (NOTES.md).
    ways = rng.choice([['-n', '-o', '-b'], ['-n', '-o', '-b'], ['-c'], ['-n'], ['--count-matches'], ['-l'], ['-n', '-v']]) + rng.choice([[], [], ['-i'], ['-w'], ['-x'], ['-a'], ['-U'], ['--no-unicode'], ['--crlf'], ['-S']])
    return [*ways, '-e', f'{pattern}|\\x{{10fffe}}\\x{{10fffd}}' if '--no-unicode' not in ways else pattern, rng.choice(['words.txt', 'utf8.txt', 'bad_utf8.txt', 'letters.txt', 'crlf.txt', 'every_byte.bin', 'patterns.txt', 'mixed.txt'])]


ONCE = ['--type-list', 'a -t nope', 'a -A x', 'a -m -1', 'a --sort foo', 'a --color=foo', 'a --colors=foo', 'a --colors=match:fg:nope', 'a -j x', 'a -d x', 'a --max-filesize 1Z', 'a -M x', 'a --nope', 'a -Y', 'a --type-add nope', 'a -g [', 'a -f nope', '-f empty.txt plain.txt',
        '-f fields.txt plain.txt', '-v -f empty.txt plain.txt', 'a nope', 'a nope --no-messages', 'a plain.txt nope -q', '-c a many.txt late_nul.txt --sort path', '-c line many.txt late_nul.txt --sort path', 'line late_nul.txt', '-v -C1 -M5 four plain.txt', '-v -C1 -M5 --column four plain.txt', '-c needle blocks.txt', '-n needle -m3 blocks.txt', '-c word large.txt', '-c -v word large.txt',
        '-c 9.*9 large.txt', '-c ^[0-9]*7 large.txt', '-o 99999 large.txt', '-l word large.txt', '-n 77777 large.txt', '-C1 77777 large.txt', '-b 77777 large.txt', '-c -i WORD1 large.txt', '-U -c word1\\s large.txt', '--mmap -n 77777 large.txt', '-n 77777 large.txt many.txt', 'a -', '-c a - plain.txt',
        '--files plain.txt', '--files nope', 'a --path-separator xx', 'a -g', 'a --sort path --include-zero -c plain.txt empty.txt', '--files -g *.txt --sort path', '--files -tmd --sort path', '-c the --sort path', '-l a --sort path', '--sort modified -l zzzz']
CHECKS = [line.split(' ') for line in ONCE] + [['-n', way, '-e', pattern, file] for pattern in PATTERNS for file in ('plain.txt', 'utf8.txt', 'nul.txt', 'words.txt') for way in ('-n', '-o')] + [['-e', pattern, 'plain.txt'] for pattern in BAD]
SCENARIOS = [drawn(seed, 25) for seed in range(80)] + [grid(seed, 60) for seed in range(40)]
BENCH = [['-F', 'xxmala', '{text}'], ['-c', 'a', '{text}'], ['-c', '-v', 'needle', '{text}'], ['-n', '-i', 'XXMALA', '{text}'], ['needle|thread|xxmala', '{text}'], ['-c', '[aeiou][a-z]+a ', '{text}'], ['-w', '[a-m]+|xxmala', '{text}'],
         ['-o', '[a-f]+', '{text}'], ['-C1', 'xxmala', '{text}'], ['-U', '-c', 'xxmala [a-z]+\\n', '{text}'], ['-c', '\\p{{Lu}}|xxmala', '{text}'], ['-l', 'word', '{files}'], ['-uu', 'needle|thread', '{files}'], ['--files', '{files}']]
