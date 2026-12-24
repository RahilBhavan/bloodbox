import itertools, subprocess
LETTERS = [[], ['-n'], ['-b'], ['-s'], ['-E'], ['-T'], ['-v'], ['-A'], ['-e'], ['-t'], ['-u']]
MIXES = [['-' + ''.join(m)] for k in range(1, 7) for m in itertools.combinations('bnsETv', k)]
TAILS = ['no_newline.txt', 'only_newlines.txt', 'one_newline.txt', 'empty.txt', 'plain.txt', 'crlf.txt', 'bad_utf8.txt']

CHECKS = [[*o, f] for o in LETTERS + [['-nsET'], ['-bs'], ['-bE'], ['-nv'], ['-sA']] for f in TEXT] + [[*m, f] for m in MIXES for f in ('spaces.txt', 'every_byte.bin', 'letters.txt', 'crlf.txt')]
CHECKS += [[*o, a, b, a] for o in ([], ['-n'], ['-b'], ['-s'], ['-ns'], ['-E'], ['-bsE'], ['-A']) for a in TAILS for b in TAILS]
CHECKS += [[*o, via + f] for o in ([], ['-n'], ['-A']) for f in TEXT for via in '<|']
CHECKS += [['-n', 'large.txt', 'large.txt'], ['-s', 'no_newline.txt', 'large.txt', 'only_newlines.txt'], ['-bE', 'large.txt', 'many.txt', 'large.txt'], ['-ns', 'only_newlines.txt', 'sections_large.txt', 'only_newlines.txt'], ['-b', 'sections_large.txt', 'sections_large.txt'],
           ['-s', 'sections_large.txt'], ['-n', 'sections_large.txt'], ['-A', 'sections_large.txt'], ['-E', 'no_newline.txt', 'sections_large.txt'], ['large.txt', 'plain.txt'], ['-', '<plain.txt'], ['plain.txt', '-', 'plain.txt', '<many.txt'], ['-', '-', '<plain.txt'],
           ['-n', '-', 'plain.txt', '|plain.txt'], ['missing.txt'], ['missing.txt', 'plain.txt', 'folder'], ['folder', 'plain.txt'], ['-n', 'folder', 'plain.txt'], [''], ['/dev/null'], ['-', '<folder'], ['--', '-dash.txt'], ['plain.txt', '-n'], ['POSIXLY_CORRECT=1', 'plain.txt', '-n'],
           ['plain.txt', '>full'], ['large.txt', '>full'], ['-n', 'plain.txt', '>full'], ['-n', 'large.txt', '>full'], ['large.txt', 'plain.txt', '>full'], ['empty.txt', '>full'], ['-x'], ['--nope'], ['--show'], ['--show-a', 'crlf.txt'], ['--number', 'plain.txt'], ['--number-n', 'plain.txt'],
           ['--n', 'plain.txt'], ['--squeeze-blank', 'only_newlines.txt'], ['--show-ends', 'crlf.txt'], ['--show-tabs', 'plain.txt'], ['--show-nonprinting', 'every_byte.bin'], ['--number=1'], ['with space.txt', 'new\nline.txt', "quote's.txt"]]
WEIRD = ["it's", 'a\\b', '\x01', '\n', 'é', '1é', '"']
CHECKS += [[v] for v in WEIRD] + [['-' + v] for v in WEIRD]


def random_case(rng):
    files = rng.choices(TEXT + TAILS * 2 + ['-'], k=rng.choice([1, 2, 3, 5]))
    return rng.choice(LETTERS + MIXES * 2) + files + [rng.choice('<|') + rng.choice(TEXT)]


def shell(line, about):
    """A scenario for what redirections alone can do: files that are read and written at once, and closed
    descriptors. A tool that misses that it feeds itself is stopped at 10 MB."""
    def play(command, folder):
        with open(f'{folder}/self', 'wb') as out:
            out.write(b'one\n\n\ntwo\r\nlast')
        with open(f'{folder}/big', 'wb') as out:
            out.write(b'0123456789\n' * 1000)
        done = subprocess.run(['bash', '-c', 'ulimit -f 10000; ' + line, 'bash', *command], cwd=folder, capture_output=True, timeout=10, env={'LC_ALL': 'C', 'PATH': '/usr/bin'})
        return done.returncode, done.stdout + b'|' + open(f'{folder}/self', 'rb').read(), done.stderr
    play.about = about
    return play


SCENARIOS = [shell(line, line) for line in [
    '"$@" self >> self', '"$@" -n self >> self', '"$@" < self >> self', '"$@" self 1<> self', '"$@" - < self 1<> self', '"$@" self big > self', '"$@" big self > self', '"$@" -n big self big > self', '"$@" big self >> self',
    '"$@" < /dev/null >> self', '(read x; "$@") < self 1<> self', '(echo x; "$@" self) 1<> self', '"$@" <&-', '"$@" -n <&-', '"$@" self - self <&-', '"$@" self >&-', '"$@" /dev/null >&-', '"$@" missing >&-', '"$@" self 2>&-', '"$@" missing 2>&-',
    '"$@" self | cat', '"$@" -n big | head -n 2', '(sleep .1; echo a; sleep .1; echo b) | "$@" -n', '(sleep .1; printf "a\\r"; sleep .1; printf "\\nb") | "$@" -E', '"$@" self big self > other; cat other']]
POSITION = True
BENCH = [['{text}'], ['-n', '{text}'], ['-b', '{text}'], ['-s', '{text}'], ['-A', '{text}'], ['-v', '{text}'], ['-nsE', '{text}']]
