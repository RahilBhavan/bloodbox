import os, random, socket

BASE = 1_700_000_000
NAMES = ['a', 'b.txt', 'B.TXT', 'c.tar.gz', 'run', 'run.sh', '.hidden', '.x~', 'b~', 'sp ace', "it's", 'new\nline', 'q"uote', 'back\\s', 'tab\t', '\udcff\udce9', 'é', '-dash', '#x', '~t', 'a=b', 'a#b', 'x~y',
         'file1', 'file10', 'file9', 'file01', 'file-1.2.tar.gz', 'file-1.10.tar.gz', 'long' * 9, '{', '}', '[x]', 'a*b', 'a?b', '$v', 'a:b', 'x,y', '\x01', '\x7f', "a'b\"c", "'", '日本', 'Makefile', '%41', 'a&b', '^', '!']


def put(place, size, when, mode=0o644):
    with open(place, 'wb') as f:
        f.truncate(size) if size > 100_000 else f.write(b'x' * size)
    os.chmod(place, mode)
    os.utime(place, ns=(when * 10**9 + 1000, when * 10**9 + size * 1001 % 10**9))


def PREPARE(folder):
    """A folder `t` with files of every type, sizes, ages and names that need quoting."""
    import time
    rng, now = random.Random(4), int(time.time())
    top = os.path.join(folder, 't')
    os.mkdir(top)
    ages = [now - 100, now - 86400 * 200, now + 7200, 0, BASE, BASE + 1, now - 15778476 - 60, now - 15778476 + 600, 4102444800, -86400 * 400]
    for i, name in enumerate(NAMES):
        put(os.path.join(top, name), rng.choice([0, 1, 9, 100, 1023, 1024, 1025, 5000, 10239, 10240, 99_999, 5_000_000, 1023 * 1024, 1048576 * 10 - 1, 5 * 10**9]), rng.choice(ages), rng.choice([0o644, 0o644, 0o600, 0o755, 0o444]))
    for name, mode in (('suid', 0o4755), ('suidn', 0o4644), ('sgid', 0o2755), ('sgidn', 0o2644), ('stick', 0o1644), ('stickx', 0o1755), ('none', 0), ('all', 0o777)):
        put(os.path.join(top, name), 1, BASE, mode)
    for name, mode in (('dir', 0o755), ('empty', 0o755), ('sticky', 0o1777), ('ow', 0o777), ('stickyonly', 0o1755), ('d ir', 0o755), ('dir/sub', 0o755), ('dir/sub/deep', 0o700), ('dir.d', 0o755), ('.git', 0o755), ('closed', 0o000), ('names', 0o444), ('dir/a:b', 0o755)):
        place = os.path.join(top, name)
        os.mkdir(place)
        for k in range({'empty': 0, 'closed': 0, 'dir': 9}.get(name, 3)):
            put(os.path.join(place, f'f{k}' * (k + 1)), k * 700, BASE + k * 1000)
    os.mkdir(os.path.join(top, 'many'))
    for k in range(300):
        put(os.path.join(top, 'many', ''.join(rng.choices('abcXYZ019._-', k=rng.randrange(1, 18))) + str(k)), k * k, BASE + rng.randrange(10**7))
    for name, to in (('la', 'a'), ('ld', 'dir'), ('lbad', 'nope'), ('loop', 'loop'), ('labs', '/usr'), ('lrun', 'run'), ('lsp', 'sp ace'), ('ll', 'la'), ('dir/up', '..'), ('dir/lrel', 'sub/deep'), ('lsuid', 'suid'), ('lfifo', 'fifo'), ('ldot', './dir/'), ('lfar', 'nope/x')):
        os.symlink(to, os.path.join(top, name))
    os.mkfifo(os.path.join(top, 'fifo'))
    here = os.getcwd()
    os.chdir(top)
    with socket.socket(socket.AF_UNIX) as s:
        s.bind('sock')
    os.chdir(here)
    os.link(os.path.join(top, 'b.txt'), os.path.join(top, 'hard'))
    for name in ('dir', 'empty', 'sticky', 'dir/sub', '.', 'many', 'ow', 'd ir', 'dir.d', '.git', 'stickyonly', 'dir/a:b', 'dir/sub/deep', 'names', 'closed'):
        os.utime(os.path.join(top, name), (BASE, BASE + 5))
    for name, mode in (('closed', 0o000), ('names', 0o444)):
        os.chmod(os.path.join(top, name), mode)


PLACES = ['t', 't', 't', 't/dir', 't/many', 't/empty', 't/ld', 't/la', 't/lbad', 't/loop', 't/a', 't/run', 't/sp ace', "t/it's", 't/new\nline', 't/names', 't/closed', 't/fifo', 't/sock', 't/suid', 't/d ir', 't/dir/', 't/ld/', 't/a/', 'nope', '', '.', './t', 't/dir/a:b',
          't/labs', 't/ll', 't/hard', 't/ow', 't/sticky', '/dev/null', 't//dir', 't/b.txt', 't/c.tar.gz', 't/{', 't/dir.d', '/dev/zero', 't/dir/up', 't/lsuid']
FILES_ONLY = [f't/{n}' for n in NAMES] + ['t/suid', 't/hard', '/dev/null', 't/dir/f0', 't/none']
SHORT = 'aAbBcCdDfFgGhHiklLmnNopqQrRsStuUvxXZ1'
WORDS = {'--sort': ['none', 'size', 'time', 'version', 'extension', 'name', 'width'], '--time': ['atime', 'access', 'use', 'ctime', 'status', 'mtime', 'modification', 'birth', 'creation'],
         '--format': ['across', 'horizontal', 'commas', 'long', 'verbose', 'single-column', 'vertical'], '--indicator-style': ['none', 'slash', 'file-type', 'classify'],
         '--quoting-style': ['literal', 'shell', 'shell-always', 'shell-escape', 'shell-escape-always', 'c', 'c-maybe', 'escape', 'locale', 'clocale'],
         '--color': ['always', 'never', 'auto', 'yes', 'none', 'tty'], '--hyperlink': ['always', 'never', 'auto'], '--classify': ['always', 'never', 'auto'],
         '--time-style': ['full-iso', 'long-iso', 'iso', 'locale', 'posix-iso', 'posix-long-iso', '+%F', '+%s.%N', '+%a %b\n%c', '+%-d %_H %^a %#p %3N %y', '+', '+x%%y%Q', '+%:z %::z %Z', '+%5Y|%j|%U|%V|%G|%u|%l'],
         '--block-size': ['1', 'K', 'M', 'KB', 'KiB', "'1", "'K", '10', '1000', 'human-readable', 'si', '1kB', 'k', 'G', '512', '1M', '3K', 'MB', 'm', 'T'],
         '--width': ['0', '1', '10', '20', '40', '60', '79', '80', '81', '132', '200', '0x20', '010', '999999999999999999999'], '--tabsize': ['0', '1', '2', '3', '4', '8', '16'],
         '--hide': ['*.txt', 'a*', '[!a-m]*', '*[0-9]', '.*', '?'], '--ignore': ['*.txt', 'f*', '[a-c]*', '*\\ *', '.h*', '*~', '[[:upper:]]*']}
PLAIN = ['--author', '--group-directories-first', '--full-time', '--zero', '--si', '--show-control-chars', '--file-type', '--dereference-command-line-symlink-to-dir', '--color', '--color', '--color', '--hyperlink', '--no-group', '--all', '--recursive', '--dired', '--size']
VARIABLES = {'LS_COLORS': ['di=1', 'di=1:ex=2:*.gz=3:*.txt=4', 'or=5:ln=6:mi=7', 'ln=target:di=1:ex=2', 'ln=target:or=9', 'or=0:mi=4', 'mi=4', 'no=1:fi=2', 'no=1:di=0', 'rs=0:no=1', 'lc=<:rc=>:ec=END:di=1', 'lc=<:rc=>:di=1', 'di=\\e^[\\x41\\101\\_a', 'mh=33',
                           'su=:ex=1', 'su=0:sg=00:st=0:ow=0:tw=0', '*.TXT=1:*.txt=2', '*.TXT=1', '*.txt=31:*b.txt=32', '*TAR.GZ=1:*.gz=2', 'cl=X:di=1', 'xx=1', 'di', '*.gz', 'di=1:ab', 'pi=1:so=2:bd=3:cd=4:do=5', 'fi=7', 'ex=0', 'di=1::', 'ln=', 'tw=1:ow=', 'rs=:di=2', '*=9', 'ca=1'],
             'TERM': ['xterm', 'dumb', '', 'screen-256color', 'foo', 'con80x25', 'mycolorterm'], 'COLORTERM': ['', '1'], 'QUOTING_STYLE': ['shell', 'c', 'nope', 'locale', 'shell-escape', ''], 'TIME_STYLE': ['iso', '+%Y', 'posix-iso', 'nope', 'full-iso', '+a\nb\nc'],
             'BLOCK_SIZE': ['K', '1', 'nope', 'human-readable', '1M'], 'LS_BLOCK_SIZE': ['K', 'si', '0'], 'BLOCKSIZE': ['K', '1', '512'], 'POSIXLY_CORRECT': ['1'], 'COLUMNS': ['30', '0', 'x', '', '100', '7'], 'TABSIZE': ['4', '0', 'x', ''],
             'TZ': ['UTC', 'Asia/Kolkata', 'America/New_York', 'EST5EDT', '<+0330>-3:30', '', 'Australia/Lord_Howe']}
WRONG = [['-w', 'x'], ['-T', 'x'], ['-w', '-1'], ['--sort=nope'], ['--sort=e'], ['--time=c'], ['--time=x'], ['--time=a'], ['--format=v'], ['--format='], ['--color=n'], ['--color=x'], ['--block-size=0'], ['--block-size='], ['--block-size=5x'], ['--block-size=1Ki'], ['--block-size=x'], ['--block-size=99999999999999999999'],
         ['--block-size=1Q'], ['--time-style=lo', '-l'], ['--time-style=x', '-l'], ['--time-style=x'], ['--time-style=', '-l'], ['--quoting-style=s'], ['--quoting-style=x'], ['--indicator-style=x'], ['--dired', '--zero'], ['-j'], ['--nope'], ['--s'], ['--si=1'], ['--sort'], ['-w'], ['--time-style=+a\nb\nc', '-l'], ['--hyperlink=x'], ['--classify=x'], ['--dereference-c'], ['--w=3'], ['--in'], ['--h']]


def random_case(rng):
    variables, args = [], []
    for name, values in VARIABLES.items():
        if rng.random() < (.3 if name in ('LS_COLORS', 'TERM') else .04):
            variables.append(f'{name}={rng.choice(values)}')
    for _ in range(rng.choice([0, 1, 1, 1, 2])):
        args.append('-' + ''.join(rng.sample(SHORT, rng.choice([1, 1, 2, 3, 4]))))
    if rng.random() < .25:
        args.append('-l')
    for _ in range(rng.choice([0, 0, 1, 1, 2, 3])):
        if rng.random() < .3:
            args.append(rng.choice(PLAIN))
        else:
            option = rng.choice(list(WORDS))
            args.append(f'{option}={rng.choice(WORDS[option])}')
    if rng.random() < .02:
        args += rng.choice(WRONG)
    rng.shuffle(args)
    places = rng.choices(PLACES, k=rng.choice([0, 1, 1, 1, 1, 2, 3, 5]))
    if any(a.startswith(('--time=a', '--time=u')) or (a[0] == '-' and a[1] != '-' and 'u' in a) for a in args):
        # Looking at links and folders changes when they were last looked at.
        args, places = [*args, '-d'], rng.sample(FILES_ONLY, rng.randrange(1, 9))
    return variables + args + rng.choice([[], []] + [['--']] * 3) + places


ONCE = [[], ['-l'], ['-la', 't'], ['-lR', 't'], ['-RL', 't'], ['-lL', 't'], ['-li', 't'], ['-lc', 't'], ['-ltc', 't'], ['--color', '-l', 't'], ['--color', '-C', 't'], ['--color', '-RF', 't'], ['-l', '/dev'], ['-ln', '/dev'], ['-lad', '/', '/etc', '/dev', '/proc/self/fd/0'], ['--hyperlink', '-l', 't'], ['-f', 't/many'], ['-U', 't/many'],
        ['-l', 't', '>full'], ['t', '>full'], ['-l', '/etc/passwd', '/etc/shadow', '/etc/group'], ['-lh', '/usr/bin'], ['-l', '/usr/bin'], ['-C', '/usr/bin'], ['-v', '/usr/bin'], ['-X', '/usr/bin'], ['-S', '/usr/bin'], ['-s', '/usr/bin'], ['-R', '/etc'], ['-lR', '/etc/ssl'], ['-F', '/usr/bin']]
CHECKS = ONCE + [[*w, 't/dir/f0'] for w in WRONG] + [[f'--{o[2:]}={v}', *extra, 't'] for o in WORDS for v in WORDS[o] if v not in ('atime', 'access', 'use') for extra in ([], ['-l'], ['-C'])]
CHECKS += [[*o, *FILES_ONLY] for o in (['-u'], ['-lu'], ['-lut'], ['--time=atime'], ['--time=use', '-l'], ['--full-time', '--time=access'])]
CHECKS += [[f'{name}={v}', *extra, 't'] for name in VARIABLES for v in VARIABLES[name] for extra in ([], ['-l'], ['-C'], ['--color', '-l'], ['--color', '-x'])]
CHECKS += [['TERM=xterm', '-' + c, *extra, 't', 't/dir'] for c in SHORT.replace('w', '').replace('u', '') for extra in ([], ['-l'], ['-C'], ['-m'], ['--color'])]
READS_ONLY = True
BENCH = [['{names}'], ['-l', '{names}'], ['-lt', '{names}'], ['-C', '{names}'], ['-U', '{names}'], ['-v', '{names}'], ['-F', '{names}'], ['-R', '{files}'], ['-lR', '{files}']]
