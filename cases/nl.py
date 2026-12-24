STYLES = ['a', 't', 'n', 'pe', 'p^[a-m]', r'p\(a\|b\).*\1', 'p[[:digit:]]$', r'p\<t', 'p']
OPTIONS = [[], ['-ba'], ['-bn'], ['-bpe'], ['-ha', '-fa'], ['-ha', '-ba', '-ft', '-p'], ['-ba', '-l3'], ['-ba', '-l2', '-ha'], ['-w1'], ['-w', '3', '-s', ' '], ['-s', ''], ['-s', 'separator'], ['-w30', '-s', 'long separator'], ['-w40'],
           ['-nln'], ['-nrz'], ['-nrn'], ['-nln', '-w1'], ['-nrz', '-w12'], ['-i5'], ['-i-1'], ['-i0'], ['-v0'], ['-v-3'], ['-v-3', '-nrz'], ['-v-3', '-nln'], ['-v98', '-w2'], ['-v98', '-w2', '-nln'], ['-v98', '-w2', '-nrz'], ['-v999998'],
           ['-d', 'x'], ['-d', ''], ['-d', '', '-ba', '-ha', '-v5'], ['-d', ':'], ['-d', 'one', '-ba'], ['-d', '01', '-ha', '-p'], ['-v-12', '-ba', '-nrz'], ['-v', '9223372036854775806'], ['-v-9223372036854775807', '-i-1', '-ba'], ['-i9223372036854775807']]
PATTERNS = ['', '*a', r'\(*a\)', r'a\|b', r'a\|*b', '^*a', 'a**', r'a\+b', r'a\?b$', r'\+a', r'\?a', r'\{1\}a', r'^\{1\}', r'a\{2\}', r'a\{2,\}', r'a\{,1\}b', r'a\{2,1\}', r'a\{2', r'a\{x\}', r'a\{99999\}', r'a\{1\}\{2\}', r'\(a', r'a\)', r'\(\)',
            r'\(a\)\1', r'\2', r'\(a\)\2', 'a^b', r'\(^a\)', 'a$b', r'\(a$\)', r'a\|^b', '$', '^', '^$', '^^a', 'a$$', '[', 'a[', '[^', '[]', '[a', '[]a]', '[^]a]', '[a-]', '[b-a]', '[[:alpha:]]', '[[:foo:]]', '[[:alpha:', '[:alpha:]', '[[.a.]]',
            '[[=a=]]', '[[.xx.]]', '[a-c-e]', '[\\]', r'[\n]', r'\w', r'\W', r'\s', r'\S', r'\<a', r'a\>', r'\ba', r'\Bb', r'\`a', r"a\'", r'a\{1,2\}$', r'\n', r'\t', r'\.', r'\/', r'\{', r'\}', 'a{2}', 'a+b', 'é', r'\ ', r'\a', '\\', r'a\{0\}',
            r'\(a*\)*b', r'\(a\|ab\)\(c\|bcd\)*$', '[[:space:][:digit:]]', r'\(ab\)*\1$', r'\(*\)', r'a\{1a', '[[:alpha:]-z]', '[a-[:alpha:]]', r'\(^*a\)', r'x\|', r'\|x', '[^a]', '.', r'a\{1x\}', r'a\{,\}', r'a\{\}', r'a\{1,2,3\}', r'a\{,x',
            r'\(a\{200\}\)\{200\}', r'\(\)*', r'^\{1\}a', r'a\|\{1\}', r'\(\{1\}\)', '^.$', '^..$', r'^\W*$', '[^[:print:]]', r'\([a-z]\)\1', r'^\(.*\)\1$', r'a\>*', r'a\>\{2\}*', r'a\>**', r'\(\>\)\{2\}', r'a\b\+', r"b\'*", r'\B*', r'a\|^*', r'\(a\)\|\1', r'\(\(a\)\|b\)\2', r'\(a\)\(b\|\1\)', r'\(a\)\|\(b\)\1']
NUMBERS = ['+5', '5k', '0x5', '05', '-1', '0', '99999999999999999999', '2147483648', '2147483647x', '-99999999999999999999', '9223372036854775808', '9223372036854775807', '-9223372036854775808', '-9223372036854775809', 'x', '', ' 5', '5 ', '+', '-', '--5', '\t7']
SECTIONS = [name for name in FILES if name.startswith('sections')]

CHECKS = [[*o, f] for o in OPTIONS for f in TEXT] + [['-bp' + p, f] for p in PATTERNS for f in ('patterns.txt', 'letters.txt', 'every_byte.bin', 'plain.txt', 'sections.txt')]
CHECKS += [[*o, via + f] for o in ([], ['-ba', '-l2'], ['-bpe']) for f in TEXT for via in '<|']
CHECKS += [['-h' + h, '-b' + b, '-f' + f, *more, 'sections.txt'] for h in STYLES for b in STYLES for f in STYLES for more in ([], ['-p'])]
CHECKS += [[o + n, 'plain.txt'] for o in ('-v', '-i', '-l') for n in NUMBERS] + [['-w' + n, 'empty.txt'] for n in NUMBERS] + [['-w', n, 'plain.txt'] for n in ('x', '0', '-1', '100', '5000')]
CHECKS += [['plain.txt', 'no_newline.txt', 'sections.txt', 'plain.txt'], ['sections.txt', 'large.txt', 'sections.txt'], ['large.txt', 'large.txt'], ['-p', '-i7', 'large.txt', 'plain.txt'], ['-ba', 'missing.txt', 'plain.txt', 'folder', 'no_newline.txt', '-', '<plain.txt'],
           ['-', '-', '<plain.txt'], ['folder'], ['missing.txt'], [''], ['/dev/null'], ['plain.txt', '>full'], ['large.txt', '>full'], ['-bpe', 'many.txt', '>full'], ['-', '<folder'], ['--', '-dash.txt'], ['plain.txt', '-ba'],
           ['POSIXLY_CORRECT=1', 'plain.txt', '-ba'], ['-b', 'x', '-v', 'z'], ['-b', 'x', '-f', 'y', '-h', 'w'], ['-b', 'x', '-Q'], ['-n', 'x', '-b', 'x'], ['-w0', '-bx'], ['-bax', 'plain.txt'], ['-btt', 'plain.txt'], ['-bnn', 'plain.txt'], ['-n', 'r'],
           ['-bpe', '-hp('], ['-bpe', r'-fp\('], ['-bpa', '-bt', 'plain.txt'], ['--body-numbering=a', 'plain.txt'], ['--body=a', 'plain.txt'], ['--number=5'], ['--number-w=5', 'plain.txt'], ['--no-renumber', 'sections.txt'], ['--nope'], ['-b'], ['--no=1'],
           ['--s', 'x'], ['--section=ab', 'plain.txt'], ['--join-blank-lines=2', '-ba', 'only_newlines.txt'], ['--h'], ['-d', '', '-d', ':', 'fields.txt'], ['-d', '', '-ba', '-d:', 'fields.txt'], ['-d', 'one', '-d', 'l', 'plain.txt'], ['-d', 'y' * 40, '-dx', 'plain.txt'], ['-d', '', '-d', 'w', '-d', ':', 'fields.txt'], ['-s', 'x' * 40, 'plain.txt'], ['-d', 'y' * 40, 'plain.txt'], ['-s', 'x' * 5000, 'plain.txt'], ['-w', '1000', '-s', 'x' * 100, 'letters.txt'],
           ['-v1000000000000', 'large.txt'], ['-v-5', 'large.txt'], ['-v-5', '-nrz', 'large.txt'], ['-i-3', '-nln', 'large.txt'], ['-l4', '-ba', 'large.txt'], ['-v9223372036854775000', 'large.txt'], ['-i4000000000000', 'large.txt']]
CHECKS += [[*o, f] for f in SECTIONS for o in OPTIONS + [['-ha', '-p'], ['-ht', '-bp1', '-fp2', '-i2'], [r'-bp\(.\)\1', '-ha']]]
WEIRD = ["it's", 'a\\b', '\x01', '\n', 'é', '1é', '"']
CHECKS += [[o, v] for o in ('-b', '-h', '-f', '-n', '-v', '-i', '-l', '-w', '-Q') for v in WEIRD] + [['-s', v, '-d', v, 'plain.txt'] for v in WEIRD] + [[v] for v in WEIRD]


# The original's matcher contradicts itself in two shapes, so random patterns leave them out (see NOTES.md):
# a group that holds an anchor and is repeated by count, and a repeated group whose text is referred back to.
ANCHORS = ['^', '$', r'\<', r'\>', r'\b', r'\B']
ATOMS = ['a', 'b', 'c', '1', ' ', '.', '[ab]', '[^a]', '[a-c1]', '[[:alpha:]]', '[^[:alnum:] ]', r'\w', r'\W', r'\s', r'\S', '*', r'\.', '\\\\', '{', '+', r'\{', ']']
REPEATS = ['', '', '', '', '*', r'\+', r'\?', r'\{2\}', r'\{1,3\}', r'\{,2\}', r'\{0,1\}', r'\{2,\}', '**']


def random_pattern(rng, back=None, depth=0):
    back = rng.random() < .3 if back is None else back
    parts = []
    for _ in range(rng.randrange(1, 5)):
        atom, repeats = rng.choice(ATOMS + ANCHORS + ([r'\1', r'\2'] * 3 if back else [])), REPEATS
        if depth < 3 and rng.random() < .3:
            atom = r'\(' + random_pattern(rng, back, depth + 1) + r'\)'
            repeats = [''] if back else REPEATS[:5] + [r'\?'] if any(x in atom for x in ANCHORS) else REPEATS
        elif rng.random() < .01:
            atom = r'\)'
        parts.append(atom + rng.choice(repeats))
        if rng.random() < .15:
            parts.append(r'\|')
    return ''.join(parts)


def random_case(rng):
    case = []
    if rng.random() < .6:
        return ['-bp' + random_pattern(rng), rng.choice(['patterns.txt', 'patterns.txt', 'plain.txt', 'fields.txt', 'sections.txt'])]
    for _ in range(rng.choice([1, 2, 3])):
        case += rng.choice(OPTIONS + [['-' + rng.choice('bhf') + rng.choice(STYLES)], ['-l%d' % rng.randrange(6)], ['-v%d' % rng.randrange(-2000, 2000)], ['-w%d' % rng.randrange(1, 40)], ['-i%d' % rng.randrange(-50, 200)]])
    return case + rng.choices(TEXT + SECTIONS, k=rng.choice([1, 1, 2, 3])) + [rng.choice('<|') + rng.choice(TEXT)]


POSITION = True
BENCH = [['{text}'], ['-ba', '{text}'], ['-bn', '{text}'], ['-bpne*dle', '{text}'], ['-ba', '-l2', '{text}'], ['-nrz', '-w12', '-i5', '{text}'], [r'-bp\([a-z]\)\1$', '{text}']]
