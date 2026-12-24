A, SETS = 'abcABC 123\n', ['a', 'abc', 'a-c', 'a-z', 'A-Z', '0-9', ' ', '[:lower:]', '[:upper:]', '[:digit:]', '[:space:]', '[:punct:]', '[:alnum:]', '[:alpha:]', '[:blank:]', '[:cntrl:]', '[:graph:]', '[:print:]', '[:xdigit:]', '[=a=]', 'aeiou', r'\n', r'\0', r'\000-\377', r'\001-\177', '']
INTO = ['x', 'xy', 'A-Z', 'a-z', '[:upper:]', '[:lower:]', '[x*]', r'\n', '[x*3]y', 'x-z', '[x*][:upper:]', '[a*]b', ' ', '']
FLAGS = [[], ['-c'], ['-s'], ['-t'], ['-cs'], ['-ct'], ['-st'], ['-cst']]
ODD = ['[:lower:]1', '[:upper:]a', 'a[:lower:]', 'ab[:lower:]', '[:lower:][:digit:]', '[:digit:][:lower:]', '[:lower:][:upper:]', '[:upper:][:lower:]', '[:foo:]', '[:lower:', '[=ab=]', '[==]', '[::]', '[=a=]b', '[x*2]y', '[x*010]y', '[x*]y', '[x*][y*]', '[x*z]', '[x*0]y',
       '[x*99999999999999999999999]y', r'\141', r'\1411', r'\400', r'\777', r'\4000', 'a\\', r'\q', r'a\-c', '\\\\', 'a-', '-a', 'a-c-e', '[a-c]', 'a-[:digit:]', r'\x41', r'\8', 'a--', '--c', r'a-\143', r'c-\141', r'\n-\t', r'\\-a', '[a-', '[', '[a', '[a*', '[x*3', '[x*3]]',
       '[]*3]', r'[\]*2]y', '[a-c*2]', '[x*08]', '[x*-1]', '[x* 1]y', '[x*+1]y', '[**2]y', r'[\**2]y', r'[x\*2]y', r'\[:lower:]', r'[\:lower:]', r'[:lower\:]', r'[:lo\wer:]', r'[=\141=]', '[=]=]', '[===]', '[:]', '[:a', '[:a:b', '[:a:b:]', '[=a', 'a-a', 'c-a', '[:*]', '[=*2]y',
       '[:*:]', '[=*=]', '[=*a=]', '[:*a:]', r'[:\n:]', '[:é:]', 'é-a', '[=é=]', 'é', "it's", "[x*']", '[x*18446744073709551615]', '[x*1000000]y', '[x*00]y', '[x* ]', '[x*0x3]y', '[x*\n3]y', 'x' * 60, 'a-zA-Z0-9' * 9, '\x01', '[:[:lower:]:]', '[=[:lower:]=]', r'[x*\063]y', r'[:lower:\]', r'[a\-c]']
SOURCES = ['plain.txt', 'letters.txt', 'every_byte.bin']

CHECKS = [[*f, a, b, '<' + s] for f in FLAGS for a in SETS for b in INTO for s in SOURCES[1 if '-s' in f else 2:]] + [[f, a, '<' + s] for f in ('-d', '-s', '-cd', '-cs') for a in SETS + ODD for s in SOURCES[2:]]
CHECKS += [[f, a, b, '<' + s] for f in ('-ds', '-cds') for a in SETS for b in SETS[::2] + INTO for s in SOURCES[2:]] + [['--', a, b, '<every_byte.bin'] for a in ODD for b in ('x', 'xyz', '[x*]')] + [['--', a, b, '<every_byte.bin'] for b in ODD for a in ('a', 'abcde', 'a-z', '[:lower:]', '[:lower:]12')]
CHECKS += [[*o, via + f] for o in (['a-z', 'A-Z'], ['-d', 'aeiou'], ['-cs', 'a-zA-Z', r'\n'], ['-s', ' '], ['-ds', 'a', 'b-z'], ['-s', r'\0-\377'], ['-cd', 'q'], ['-d', r'\0-\377'], [r'\0-\377', 'x'], ['-s', r'\0-\377', 'x']) for f in TEXT for via in '<|']
CHECKS += [[], ['a'], ['-d'], ['-s'], ['-ds'], ['-ds', 'a'], ['a', 'b', 'c'], ['a', 'b', 'c', 'd'], ['-d', 'a', 'b'], ['-d', 'a', 'b', 'c'], ['-ds', 'a', 'b', 'c'], ['-s', 'a', 'b', 'c'], ['a', 'b', '-d'], ['-Z'], ['-A', 'a', 'b'], ['--nope'], ['--trunc', 'a-c', 'xy', '<plain.txt'],
           ['--complement', 'a', 'x', '<plain.txt'], ['--squeeze', 'a', '<repeat.txt'], ['--delete', 'a', '<plain.txt'], ['--c', 'a', 'x', '<plain.txt'], ['--delete=a'], ['-C', 'a', 'x', '<plain.txt'], ['-d', '-c', 'a', '<plain.txt'], ['POSIXLY_CORRECT=1', r'\400', 'x', '<plain.txt'],
           ['a', 'b', '<folder'], ['a-z', 'A-Z', '<plain.txt', '>full'], ['a-z', 'A-Z', '<large.txt', '>full'], ['a-z', 'A-Z', '|large.txt', '>full'], ['a', 'b\\', '<plain.txt'], ['a\\', 'b\\', '<plain.txt'], ['c-a', '[:foo:]'], ['-d', '[x*]'], ['-ds', '[x*]', '[y*]'], ['-t', 'abc', ''], ['abc', '[x*18446744073709551614]y'], ['a', '[x*9223372036854775807]y', '<plain.txt']]
WEIRD = ["it's", 'a\\b', '\x01', '\n', 'é', '1é', '"']
CHECKS += [[*o, v, '<plain.txt'] for o in ([], ['-d', 'a'], ['a', 'b'], ['-ds']) for v in WEIRD]


def random_set(rng):
    return ''.join(rng.choice(SETS + INTO + ODD + list('abcxyz019 :[]-*=\\')) for _ in range(rng.choice([1, 1, 2, 3])))


def random_case(rng):
    flags = rng.choice(FLAGS + [['-d'], ['-cd'], ['-ds'], ['-cds'], ['-s']])
    one = any('d' in f for f in flags) and not any('s' in f for f in flags)
    return flags + ['--'] + [random_set(rng) for _ in range(1 if one else 2)] + [rng.choice('<|') + rng.choice(TEXT)]


POSITION = True
BENCH = [['a-z', 'A-Z', '<{text}'], ['[:lower:]', 'n-za-m', '<{text}'], [r'\0-\377', r'\1-\377\0', '<{text}'], ['-d', 'aeiou', '<{text}'], ['-cd', 'a-z', '<{text}'], ['-s', 'a-z', '<{text}'], ['-cs', 'a-z', r'\n', '<{text}']]
