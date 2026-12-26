"""Synthetic format strings and operands for the C locale."""
import random

READS_ONLY = True
ESC = ['\\' + c for c in ['a','b','c','e','E','f','n','r','t','v','"',"'",'\\','0','0123','1234','777','0777','8','x','x4','xFe','x4g','u123','u0000','u00e9','uD800','U0001F600','UFFFFFFFF','']]
VALUES = ['', '0', '1', '2', '012', '08', '0b11', '0xFE', '-1', ' 2', '+3', '42x', "'a", '"xtra', 'é', '\udcff', 'a b', 'a:b', "a'b", 'a\nb', '9223372036854775808', '18446744073709551616']
REAL = ['1.5','-0','1e-5','1e-4','1e-20','0.1','1.9999','123.456789','0x1.2p3','inf','-INF','nan','9.9999999','2.5','3.5','1e30','3.14159265358979323846']
CONV = 'diuoxXcsbqfFeEgGaA'
FLAGS = ['', '-', '+', ' ', '0', '#', "'", 'I', '#0', '+-', 'l', 'll', 'L', 'z', 'j', 't', 'h', '10', '05', '.0', '.3', '10.4']
CHECKS = [[], ['--'], ['--','--help'], ['--version','extra'], ['-n','a b'], ['%%'], ['%'], ['%w'], ['%B'], ['%0$s'], ['%1$%'], ['%s','x','>full'], ['%s','x'*70000], ['%s']+['x']*500, ['%q','a:b','\n','a\x01b'], ['%c%s%b%q%d'], ['%s%2$s%s','a','b','c','d'], ['%2$*1$d','2','3','4'], ['%*2$d','2','3','4'], ['%*.*s','-10','2','abc'], ['%*s','2147483648','abc'], ['%.*d','2147483648','1'], ['%d','1','|nul.txt'], ['POSIXLY_CORRECT=1','%d',"'abc"]]
CHECKS += [[x+'end'] for x in ESC] + [['%b!',x] for x in ESC]
CHECKS += [['<%'+flag+c+'>','42'] for c in CONV for flag in FLAGS]
CHECKS += [['%'+c+'|',*VALUES] for c in CONV]
CHECKS += [['%'+flag+c+'|',*REAL] for c in 'fFeEgGaA' for flag in ['', '#.0', '.1', '+020.5', ' .20']]


CHECKS += [
    ['%d\\c', 'oops'], ['%d%b', 'oops', '\\c'], ['%I+08.2f', '-42', 'inf'],
    ['%I10g', '1e9'], ['%2147483648d', '1'], ['%.2147483648d', '1'],
    ['%1$*2$.*3$f', '2', '4', '1'], ['%1$*0$d', '2'],
    ['%.20000e', '0.125'], ['%.20000a', '1.5'], ['%#.20000g', '0.0001'],
    ['%a', '0x1.' + 'f'*500 + 'p-4', '0x1.0000000000000001' + '0'*80 + '1'],
    ['%a', '1e5000', '1e-5000', '0x1p-16445', '1e-4940'],
]


def floating_cases():
    # Synthetic decimal operands with more significant digits than a binary64 can retain.
    rng = random.Random(1)
    for _ in range(1800):
        flag = rng.choice('#+0 ')
        precision = rng.randrange(30)
        conversion = rng.choice('aAFfEegG')
        value = str(rng.randrange(-10**25, 10**25)) + 'e' + str(rng.randrange(-350, 350))
        yield [f'%{flag}20.{precision}{conversion}', value]


CHECKS += list(floating_cases())


def random_case(rng):
    bits = ['%', '%%', ' ', 'foo', '%b', '%q', '%s', '%c', '%d', '%#x', '%2$s', '%1$d', *ESC]
    fmt = ''.join(rng.choice(bits) if rng.randrange(3)==0 else '%'+rng.choice(FLAGS)+rng.choice(CONV) for _ in range(rng.randrange(1,6)))
    return [fmt, *rng.choices(VALUES + REAL + ESC, k=rng.randrange(8))]


BENCH = [['%s: %04d\\n', 'item', '42'], ['%q %b', 'two words', 'a\\tb'], ['%+.6g', '123.456789']]
