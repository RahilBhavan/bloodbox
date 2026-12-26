"""Synthetic trees for find. Mutating actions get their own disposable trees."""
import os
import subprocess
import time

READS_ONLY = True


def PREPARE(folder):
    def p(name):
        return os.path.join(folder, name)
    for name in ('tree', 'tree/sub', 'tree/sub/deep', 'tree/empty', 'tree/.hidden'):
        os.mkdir(p(name))
    for name, data in [('a.txt', b'x\0y'), ('B.TXT', b''), ('sub/c.txt', b'c'*513),
                       ('sub/deep/long', b'x'*200000), ('sub/bad\udcff', b'\xff'),
                       ('space name', b'no newline'), ('line\nbreak', b''), ('.hidden/.a', b'abc')]:
        with open(p('tree/'+name), 'wb') as out:
            out.write(data)
    with open(p('tree/sparse'), 'wb') as out:
        out.truncate(1048576)
    os.chmod(p('tree/a.txt'), 0o751)
    os.link(p('tree/a.txt'), p('tree/hard'))
    os.mkfifo(p('tree/pipe'))
    for name, target in [('link','a.txt'), ('dirlink','sub'), ('broken','missing')]:
        os.symlink(target, p('tree/'+name))
    for n,name in enumerate(('a.txt','B.TXT','sub/c.txt')):
        os.utime(p('tree/'+name), ns=(1000000000, 1000000000+n))
    with open(p('invalid-roots'), 'wb') as out:
        out.write(b'\0tree/a.txt\0\0tree/link')
    with open(p('roots'), 'wb') as out:
        out.write(b'tree/sub\0tree/link\0')


TESTS = [['-fstype','tmpfs'], ['-fstype','unknown'], ['-name','*.txt'], ['-iname','*.txt'], ['-name','[a-z]*'], ['-name','[[:upper:]]*'],
         ['-path','*/sub/*'], ['-iwholename','*B.TXT'], ['-lname','*'], ['-ilname','A*'],
         ['-type','f,d'], ['-type','p'], ['-xtype','l'], ['-xtype','d'], ['-empty'],
         ['-perm','751'], ['-perm','/111'], ['-perm','-u+r'], ['-links','+1'], ['-size','0c'],
         ['-size','+1k'], ['-size','-2b'], ['-size','1'], ['-size','1M'], ['-executable'],
         ['-readable'], ['-writable'], ['-samefile','tree/a.txt'], ['-newer','tree/a.txt'],
         ['-user','root'], ['-group','root'], ['-nouser'], ['-nogroup'], ['-uid','+1'],
         ['-newermt','@1'], ['-newerct','@1'], ['-newermm','tree/a.txt'], ['-mtime','+10'], ['-mtime','-0.5'], ['-daystart','-mtime','0'], ['-mmin','-60'], ['-true'], ['-false'], ['-regex','.*[.]txt'],
         ['-iregex','.*[.]TXT'], ['-type','l'], ['-type','d'], ['-type','f']]
FORMATS = ['%F:%S:%10S:%.2S\\n', '%#m %04m %+d %05d %.4m %.1d %08s %-6d\\n', '%t|%TY-%Tm-%Td %TH:%TM:%TS|%T+|%Ts|%TF|%TN|%Tz|%u|%g\\n', '%p\\n', '%P:%H:%f:%h:%d:%y:%Y:%l\\n', '%m %M %s %b %k %i %n %D %U %G\\n',
           '%10s %-14f %.3p %%\\t%p\\0', '%p\\cend', '%T@ %C@\\n']
CHECKS = [[], ['.'], ['tree/'], ['tree','missing','tree/a.txt'], ['missing'], ['tree/a.txt/'],
          ['tree','!','-daystart','-false'], ['tree','-daystart'], ['tree','!','-daystart'],
          ['tree','-ls'], ['-files0-from','invalid-roots'], ['tree','-exec','echo','x{}','{}','+'],
          ['tree','-depth'], ['tree','-mount','-noleaf'], ['-H','tree/dirlink'], ['-L','tree'],
          ['tree','-name','sub','-prune','-o','-print'], ['tree','-prune'], ['tree','-quit'],
          ['tree','-print','-quit'], ['tree','-print0',',','-print'], ['tree','-false','-a','-print'],
          ['tree','-type','d','-o','-type','f','-print'], ['tree','-mindepth','2','-maxdepth','2'],
          ['-files0-from','roots'], ['-files0-from','-','|names0.txt'], ['-files0-from','missing'],
          ['PATH=/usr/bin','tree','-execdir','/usr/bin/printf','<%s>','{}',';'],
          ['PATH=/usr/bin','tree','-execdir','/usr/bin/printf','<%s>','{}','+'],
          ['PATH=/usr/bin','tree/sub/c.txt','-execdir','cat','{}',';'],
          ['PATH=/usr/bin','tree','-execdir','{}',';'],
          ['PATH=.:/bin','tree','-execdir','echo','{}',';'],
          ['PATH=relative:/bin','tree','-execdir','echo','{}',';'],
          ['PATH=/usr/bin','tree/a.txt','-okdir','echo','{}',';','|plain.txt'],
          ['tree/a.txt','-ok','echo','{}',';'],
          ['tree','-type','f','-exec','/usr/bin/printf','<%s>','{}',';'],
          ['tree','-type','f','-exec','/usr/bin/printf','<%s>','{}','+'],
          ['tree','-exec','/usr/bin/false',';','-o','-print'], ['tree','-exec','echo'],
          ['-user','bad/name'], ['-group','bad/name'], ['-newermt','bad'], ['-newerzz','x'],
          ['-newerBt','2020-01-01'], ['tree','-files0-from','roots'], ['-O4','tree'], ['-O'], ['-Oxx'], ['-O2x'], ['-type','D'], ['-regextype','bad'],
          ['-files0-from','-','-ok','echo','{}',';','|names0.txt'],
          ['tree','-warn','-d'], ['tree','-warn','-perm','/000'],
          ['tree','-warn','-name','x/y','-nowarn','-iname','x/y'],
          ['tree','-type','f','-warn','-name','*','-maxdepth','1','-mindepth','1'],
          ['tree','-printf','%T'], ['tree','-printf','%'], ['tree','-printf','%q'],
          ['tree','-regextype','posix-extended','-regex','tree/(link|broken)'],
          ['-bogus'], ['-name'], ['-size','1z'], ['-perm','bad'], ['-links','xx'], ['-mtime','bad'], ['-used','bad'],
          ['-maxdepth','-1'], ['-mindepth','bad'], ['-newer','missing'], ['-name','a','b'],
          ['-type','x'], ['-type','ff'], ['-type','d,d'], ['-a'], ['-not'], ['-true','-o'],
          ['('], ['(',')'], ['(','-true'], ['-true',')'], ['-delete','-prune']]
CHECKS += [['tree',*t] for t in TESTS]
CHECKS += [[root,'-printf',fmt] for root in ('tree','tree/','tree/sub','tree/link') for fmt in FORMATS]


def random_case(rng):
    def expr(n):
        if not n or rng.random()<.45:
            return rng.choice(TESTS)
        if rng.random()<.25:
            return [rng.choice(['!','-not']),*expr(n-1)]
        return ['(',*expr(n-1),*rng.choice([[],['-o'],['-and'],[','],['-a'],['-or']]),*expr(n-1),')']
    return [rng.choice(['-P','-L','-H']), rng.choice(['tree','tree/sub','tree/dirlink','tree/']),
            *rng.choice([[],['-depth'],['-mindepth','1'],['-maxdepth','2']]), *expr(3),
            *rng.choice([[],['-print0'],['-print'],['-printf',rng.choice(FORMATS)]])]


def access_times(cmd, folder):
    # On strictatime mounts, enumeration itself changes directory and link atimes.
    # Use independent trees with the same nanosecond values for this comparison.
    PREPARE(folder)
    names = ['tree', 'tree/sub', 'tree/a.txt', 'tree/link', 'tree/broken', 'tree/sub/c.txt']
    for i, name in enumerate(names):
        os.utime(os.path.join(folder, name), ns=(1000000000+i, 2000000000+i), follow_symlinks=False)
    p = subprocess.run([*cmd, *names, '-maxdepth', '0', '-printf', '%p:%T@:%A@\n'],
                       cwd=folder, capture_output=True, env={'LC_ALL':'C','PATH':'/usr/bin'}, timeout=10)
    return p.returncode, p.stdout, p.stderr


access_times.about = 'access times on files, directories and links'


def ages(cmd, folder):
    now = int(time.time())
    names = []
    for age in (-90000, -120, -15, 10, 45, 75, 115, 20000, 50000, 80000, 90000, 130000):
        name = 'stamp' + str(age)
        names.append(name)
        path = os.path.join(folder, name)
        open(path, 'wb').close()
        os.utime(path, (now + age, now - age))
    expr = []
    for predicate in ('-used', '-mmin', '-mtime'):
        for value in ('0', '1', '2', '+1', '-1', '0.5', '-0.5', '+0.5'):
            if expr:
                expr.append(',')
            expr.extend([predicate, value, '-printf', predicate + value + ':%p\n'])
    p = subprocess.run([*cmd, *names, *expr], cwd=folder, capture_output=True,
                       env={'LC_ALL':'C','PATH':'/usr/bin','TZ':'UTC'}, timeout=10)
    return p.returncode, p.stdout, p.stderr


ages.about = 'fractional minute and day boundaries and access after status change'


def confirm(cmd, folder):
    PREPARE(folder)
    p = subprocess.run([*cmd, 'tree/a.txt', 'tree/B.TXT', '-okdir', 'echo', '{}', ';'],
                       cwd=folder, input=b'yes\nno\n', capture_output=True,
                       env={'LC_ALL':'C','PATH':'/usr/bin'}, timeout=10)
    return p.returncode, p.stdout, p.stderr


confirm.about = 'accept one command and decline the next'


def cycle(cmd, folder):
    os.makedirs(os.path.join(folder, 'dir/sub'))
    os.symlink('..', os.path.join(folder, 'dir/sub/back'))
    p = subprocess.run([*cmd, '-L', 'dir'], cwd=folder, capture_output=True,
                       env={'LC_ALL':'C','PATH':'/usr/bin'}, timeout=10)
    return p.returncode, p.stdout, p.stderr


cycle.about = 'ancestor loop under -L'


def mutation(args):
    def play(cmd, folder):
        PREPARE(folder)
        p = subprocess.run([*cmd,'tree',*args], cwd=folder, env={'PATH':'/usr/bin','LC_ALL':'C'},
                           capture_output=True, timeout=10)
        left = sorted(os.path.relpath(os.path.join(d,f),folder) for d,ds,fs in os.walk(folder) for f in ds+fs)
        data = open(os.path.join(folder,'out'),'rb').read() if 'out' in args else b''
        return p.returncode, p.stdout+repr(left).encode()+data, p.stderr
    play.about = str(args)
    return play


SCENARIOS = [access_times, cycle, confirm, ages] + [mutation(a) for a in [['-name','*.txt','-delete'], ['-delete'], ['-empty','-delete','-print'],
                                   ['-fprint','out'], ['-fprint0','out'], ['-fprintf','out','%P:%y\\n']]]
BENCH = [['{names}','-print0'], ['{copies}','-type','f','-size','+1k'], ['{copies}','-name','*7','-print']]
