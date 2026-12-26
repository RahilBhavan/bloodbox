"""Synthetic byte streams and independent checksum lists for sha256sum."""
import hashlib
import os
import random

READS_ONLY = True
BOUNDARIES = [0, 1, 55, 56, 63, 64, 65, 119, 120, 127, 128, 129, 4095, 4096, 65535, 65536, 65537]
NAMES = ['new\nline.txt', 'ret\rurn', 'back\\slash', 'with space.txt', 'bad\udcff', 'p)q']
LISTS = ['valid', 'tagged', 'wrong', 'missing-list', 'invalid', 'mixed', 'short', 'long-list',
         'dash', 'odd', 'empty.txt', 'absent', 'folder', 'combined', 'seeded', 'control', 'variants']


def PREPARE(folder):
    def write(name, data):
        with open(os.path.join(folder, name), 'wb') as out:
            out.write(data)
    rng = random.Random(256)
    names = ['plain.txt', 'empty.txt', 'bad_utf8.txt', 'nul.txt', *NAMES]
    for name in NAMES:
        write(name, rng.randbytes(93))
    for size in BOUNDARIES:
        name = 'bytes%d' % size
        write(name, rng.randbytes(size))
        names.append(name)
    normal, tagged = [], []
    for name in names:
        with open(os.path.join(folder, name), 'rb') as src:
            digest = hashlib.sha256(src.read()).hexdigest().encode()
        raw = os.fsencode(name)
        escaped = raw.replace(b'\\', b'\\\\').replace(b'\r', b'\\r').replace(b'\n', b'\\n')
        prefix = b'\\' if raw != escaped else b''
        normal.append(prefix + digest + b'  ' + escaped)
        tagged.append(prefix + b'SHA256 (' + escaped + b') = ' + digest)
    h = normal[0][:64]
    write('valid', b'\n'.join(normal))
    write('tagged', b'\r\n'.join(tagged) + b'\r\n')
    write('wrong', h+b'  empty.txt\n'+h+b' *nul.txt\n')
    write('missing-list', h+b'  absent\n')
    write('invalid', b'# comment\n\ninvalid\n'+b'f'*63+b'  plain.txt\n')
    write('mixed', b'bad\n'+normal[0]+b'\ninvalid\n')
    write('short', h+b' plain.txt\n'+h+b' plain.txt\n')
    write('long-list', b'x'*200000+b'\n'+normal[0])
    write('dash', h+b'  -\n')
    write('odd', b'  '+h.upper()+b' *plain.txt\n'+h+b' plain.txt\n\\'+h+b'  bad\\t\n')
    write('combined', b'\n'.join([normal[0], h+b'  absent', h+b'  folder', h+b'  nul.txt', b'wrong']))
    write('control', b'\x00\n'+normal[0]+b'\0ignored\n\r\n  #comment\n')
    write('variants', b'SHA256(plain.txt)='+h+b'\n'+h+b'\t*plain.txt\n'+normal[0])
    write('seeded', b'\n'.join(rng.choices(normal+tagged+[b'bad',b'',b'#comment'], k=120)))


CHECKS = [['-c','valid','short'], ['-c','short','valid'], [], ['-','-','|plain.txt'], ['--','-dash.txt'], ['-b','missing','folder','plain.txt'],
          ['--binary','--text','plain.txt'], ['--text','--tag'], ['--tag','-b'], ['-zc'], ['-bc'],
          ['-ct'], ['--tag','-c'], ['--bad'], ['-x'], ['--st'], ['--zero=yes'], ['--help=x'], ['--version=x'], ['>full'],
          ['-cw','|plain.txt'], ['-c','dash','<plain.txt'], ['-c','valid','wrong','tagged'],
          ['--check','--strict','--quiet','--status','--warn','--ignore-missing','combined']]
CHECKS += [['-t','--tag','--ignore-missing'], ['-cz','--tag','-bt'], ['--tag','-t','-b'],
           ['-c','--ignore-missing','--strict','--quiet','--warn','--status','mixed']]
CHECKS += [[flag] for flag in ('--ignore-missing','--quiet','--status','--warn','--strict')]
CHECKS += [opts+NAMES for opts in ([], ['--tag'], ['-z'], ['-b'], ['--tag','--zero'])]
CHECKS += [['bytes%d' % n for n in BOUNDARIES]]
CHECKS += [['-c',*opts,name] for name in LISTS for opts in
           ([],['-w'],['--quiet'],['--status'],['--strict'],['--ignore-missing'])]


def random_case(rng):
    if rng.randrange(5) == 0:
        return rng.choices(['-t','-b','-c','-w','--tag','--strict','--ignore-missing',
                            '--quiet','--status','-z'], k=rng.randrange(1,10))+['valid']
    if rng.randrange(2):
        return ['-c', *rng.choices(['--ignore-missing','-w','--quiet','--status','--strict'], k=rng.randrange(6)),
                *rng.choices(LISTS, k=rng.randrange(1,4)), '|plain.txt']
    return [*rng.choices(['-b','-t','--tag','-z'], k=rng.randrange(4)),
            *rng.choices(NAMES+['-','empty.txt','bad_utf8.txt','nul.txt','no_newline.txt','long.txt',
                               'folder','absent','random.bin'], k=rng.randrange(5)), '|every_byte.bin']


BENCH = [['{text}'], ['--binary','<{text}'], ['--tag','{text}']]
