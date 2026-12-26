"""Synthetic expression operands and file metadata, under the C locale."""
import os

READS_ONLY = True
UNARY = ['-'+c for c in 'bcdefgGhklLNOprstSuwxnz']
BINARY = ['=', '==', '!=', '>', '<', '-eq', '-le', '-lt', '-ge', '-gt', '-ne', '-nt', '-ot', '-ef']
PATHS = ['plain.txt', 'empty.txt', 'folder', 'missing', 'hard', 'link', 'broken', 'loop', 'pipe', 'special', 'early', 'late', '/dev/null', 'bad_utf8.txt', 'nul.txt', 'no_newline.txt', 'long.txt']
WORDS = ['', 'x', '!', '(', ')', '-a', '-o', '-l', '-n', '-f', '-z', '-q', '-t', '1', '0', '-2', '=', '-eq', '!=', 'plain.txt', 'missing', 'é', '\udcff']
NUMS = ['0','1','-2','+0','-000','+0001','  1\t','-42','+',' ','x','0x10','-l','9'*200,'-1'+'0'*300]


def PREPARE(folder):
    p = lambda n: os.path.join(folder, n)
    os.link(p('plain.txt'), p('hard'))
    for name, target in [('link','plain.txt'), ('broken','missing'), ('loop','loop')]:
        os.symlink(target, p(name))
    os.mkfifo(p('pipe'))
    for name, ns in [('early', 1), ('late', 2), ('special', 3)]:
        with open(p(name), 'wb') as f:
            f.write(b'x')
        os.utime(p(name), ns=(1000000001, 1000000000 + ns))
    os.chmod(p('special'), 0o7751)


CHECKS = [[], [''], ['--help'], ['--version'], ['!'], ['!', ''], ['!', '!'], ['(', ')'], ['-a','x'],
          ['x','-a'], ['x','-o','-n'], ['-n','-o','a'], ['(','a','b',')'], ['(','a','b','c',')'],
          ['-l','é','-eq','2'], ['-l','abc','-eq','-l','xyz'], ['1','-eq','-l','x'], ['a','-a','-t','0','|nul.txt'],
          ['1','-eq','-l'], ['-l','x','=','x'], ['-l','x','-ef','x'], ['x','-ot','-l','a'],
          ['!', '(', 'x', '-o', '', ')'], ['x','-o','a','-gt','b'], ['x','-a','!'], ['!']*50+['x'],
          ['-n','a'*70000], ['-l','x'*4096,'-eq','4096'], ['9'*2000,'-gt','1'+'0'*1999]]
CHECKS += [['(', a, ')', ')'] for a in ['-n', '-o', '=', '!', 'x']]
CHECKS += [['(', '!', '!', '-n', 'x', '-o', '!', '!', '+', '>', '=', ')'],
           ['-l','-eq','=', 'x'], ['x','-a','(','a','b'], ['(', 'a', ')', '-a', '(', 'b', ')']]
CHECKS += [[op, path] for op in UNARY for path in PATHS]
CHECKS += [[a,op,b] for op in ['-ef','-nt','-ot'] for a in PATHS[:12] for b in PATHS[:12]]
CHECKS += [[a,op,'1'] for op in BINARY for a in NUMS]


def random_case(rng):
    if rng.randrange(2):
        return rng.choices(WORDS, k=rng.randrange(1,12))
    def part(depth):
        if depth and rng.randrange(3)==0:
            return ['(', *part(depth-1), rng.choice(['-a','-o']), *part(depth-1), ')']
        prefix = ['!']*rng.randrange(3)
        if rng.randrange(2):
            return prefix+[rng.choice(UNARY),rng.choice(PATHS+WORDS)]
        return prefix+[rng.choice(NUMS+WORDS),rng.choice(BINARY),rng.choice(NUMS+WORDS)]
    return part(3)


BENCH = [['-s', '{text}'], ['-f', '{text}', '-a', '-r', '{text}'], ['100', '-gt', '42']]
