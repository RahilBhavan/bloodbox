"""Every command runs in a tree of its own, of which everything is compared afterwards."""
import hashlib, os, random, shlex, shutil, socket, stat, subprocess, time

OLD = 1_000_000_000
WAIT = 10   # seconds, for commands that read a pipe nobody writes to


def make(top):
    """The files every case starts from. Folders get their times last."""
    p = lambda *x: os.path.join(top, *x)
    os.umask(0o022)

    def put(name, data=b'', mode=0o644, age=0):
        with open(p(name), 'wb') as f:
            f.write(data)
        os.chmod(p(name), mode)
        os.utime(p(name), ns=((OLD + age) * 10**9 + 111, (OLD + age) * 10**9 + 123456789))
    for d, mode in (('d', 0o755), ('d/sub', 0o750), ('d/sub/deep', 0o755), ('e', 0o755), ('e/d', 0o700), ('empty', 0o755), ('u', 0o755), ('u/v', 0o711), ('u/v/w', 0o755), ('shut', 0o755), ('fixed', 0o755), ('odd', 0o755), ('sticky', 0o755), ('full', 0o755)):
        os.mkdir(p(d), mode)
        os.chmod(p(d), mode)
    put('a', b'alpha\n')
    put('b', b'beta\n' * 3, 0o600, 100)
    put('nothing', b'')
    put('x', b'#!/bin/sh\n', 0o755)
    put('ro', b'read only\n', 0o444, 50)
    put('none', b'secret\n', 0, 7)
    put('suid', b's\n', 0o6755)
    put('wide', b'w\n', 0o777, -5)
    put('sp ace', b'space\n')
    put("it's", b'q\n')
    put('-n', b'dash\n')
    put('long', bytes(range(256)) * 1200, 0o640)
    put('zeros', bytes(300_000), 0o644)
    put('mixed', b'x' * 5000 + bytes(100_000) + b'y' * 70_000 + bytes(8192) + b'z', 0o644)
    put('d/f', b'd/f\n', 0o644, 10)
    put('d/g', b'd/g\n', 0o600, 20)
    put('d/sub/s', b's\n', 0o444)
    put('d/sub/deep/z', b'z\n')
    put('d/one', b'linked\n')
    os.link(p('d/one'), p('d/two'))
    os.link(p('d/one'), p('hard'))
    put('e/f', b'e/f old\n', 0o664, 5)
    put('e/a', b'e/a newer\n', 0o444, 500)
    put('e/b', b'e/b older\n', 0o622, -500)
    put('e/b~', b'backup\n')
    put('e/x.~3~', b'numbered\n')
    put('e/x', b'e/x\n', 0o644, 0)
    put('e/d/f', b'e/d/f old\n', 0o600, 5)
    put('e/d/sub', b'a file, not a folder\n')
    put('u/v/w/t', b'path\n')
    put('shut/in', b'in\n')
    put('fixed/in', b'fixed\n')
    put('full/a', b'full/a\n')
    os.mkdir(p('full/d'))
    os.mkdir(p('full/b'))
    put('odd/n\new', b'nl\n')
    put('odd/\udcff', b'bad\n')
    for to, name in (('a', 'la'), ('d', 'ld'), ('nope', 'lbad'), ('loop', 'loop'), ('e', 'le'), ('../a', 'd/up'), ('f', 'd/lf'), ('sub', 'd/ls'), ('gone', 'd/lgone'), ('../b', 'e/lb'), ('../d', 'e/ld'), ('missing', 'e/lm'), ('b', 'lb'), ('../a', 'e/la')):
        os.symlink(to, p(name))
        os.utime(p(name), ns=(OLD * 10**9, (OLD + 3) * 10**9), follow_symlinks=False)
    os.mkfifo(p('fifo'), 0o640)
    os.mkfifo(p('d/sub/pipe'))
    for n in ('fifo', 'd/sub/pipe', 'full/d', 'full/b'):
        os.utime(p(n), (OLD, OLD))
    with open(p('holes'), 'wb') as f:
        f.write(b'start')
        f.seek(1 << 20)
        f.write(b'middle' * 1000)
        f.truncate(3 << 20)
    os.utime(p('holes'), (OLD, OLD))
    try:
        os.setxattr(p('x'), 'user.note', b'value')
        os.setxattr(p('d'), 'user.dir', b'folder')
    except OSError:
        pass
    for d in ('d/sub/deep', 'd/sub', 'd', 'e/d', 'e', 'empty', 'u/v/w', 'u/v', 'u', 'shut', 'fixed', 'odd', 'sticky', 'full'):
        os.utime(p(d), ns=((OLD + 30) * 10**9, (OLD + 40) * 10**9 + 5))
    os.chmod(p('sticky'), 0o1777)
    os.chmod(p('fixed'), 0o555)
    os.chmod(p('shut'), 0)
    os.utime(top, (OLD, OLD))


def look(top, start):
    """Everything in the tree. Times are shown only where they are old, and folders that can't be read are opened first."""
    seen, inodes = {}, {}

    def note(path, name):
        s = os.lstat(path)
        kind = stat.S_IFMT(s.st_mode)
        line = [oct(s.st_mode), s.st_uid, s.st_gid]
        if kind != stat.S_IFDIR:
            line.append(s.st_nlink)
            line.append(inodes.setdefault(s.st_ino, name))
        line.append(s.st_mtime_ns if s.st_mtime_ns < start else 'now')
        if kind == stat.S_IFLNK:
            line.append(os.readlink(path))
        else:
            line.append(s.st_atime_ns if s.st_atime_ns < start and kind != stat.S_IFDIR else '-')
        if kind in (stat.S_IFREG, stat.S_IFDIR):
            os.chmod(path, 0o700)
            try:
                line += [(n, os.getxattr(path, n)) for n in sorted(os.listxattr(path)) if n != 'security.selinux']
            except OSError:
                pass
        if kind == stat.S_IFREG:
            data = open(path, 'rb').read()
            os.chmod(path, stat.S_IMODE(s.st_mode))
            line += [len(data), data[:60] if len(data) < 60 else hashlib.sha256(data).hexdigest()[:16], s.st_blocks // 8 if len(data) > 4096 else '']
        seen[name] = line
        if kind == stat.S_IFDIR:
            for n in sorted(os.listdir(path)):
                note(os.path.join(path, n), name + '/' + n)
    note(top, '.')
    return seen


def clean(top):
    for d, folders, _ in os.walk(top):
        for n in folders:
            q = os.path.join(d, n)
            if not os.path.islink(q):
                os.chmod(q, 0o700)
    shutil.rmtree(top)

FILES = ['a', 'a', 'b', 'nothing', 'x', 'ro', 'none', 'suid', 'wide', 'sp ace', "it's", '-n', 'long', 'zeros', 'mixed', 'holes', 'hard', 'd/one', 'd/two', 'd/f', 'full/a', 'e/a', 'e/f', 'odd/n\new', 'odd/\udcff', './a', 'full/../a', 'u/v/w/t', './/d//f']
OTHERS = ['la', 'lb', 'lbad', 'loop', 'fifo', 'd/up', 'd/lf', 'd/lgone', 'e/lb', 'e/la', 'sock', 'nope', '', 'nope/x', 'a/', 'a/x', 'shut/in', 'lbad/', 'd/sub/pipe']
FOLDERS = ['d', 'd', 'd/', 'd/.', 'e', 'e/d', 'ld', 'ld/', 'le', 'd/ls', 'u', 'u/v', 'u/v/', 'full', 'full/', 'full/.', 'full/b', 'shut', 'fixed', 'empty', 'odd', 'sticky', '.', './d', 'full/d', 'e/ld', 'd/sub/..']
INTO = ['e', 'e', 'e', 'empty', 'empty', 'full', 'd', 'le', 'e/', 'ld', 'sticky', 'fixed', 'shut', 'e/d', 'u', '.', 'full/.', 'nope', 'a', 'lbad', 'e/ld']
NEW = ['new', 'new', 'new', 'e/new', 'new/', 'nope/new', 'fixed/new', 'e/a', 'e/b', 'e/f', 'e/x', 'e/lb', 'e/lm', 'e/la', 'e/ld', 'e/d/f', 'lbad', 'loop', 'la', 'ld', 'x', 'ro', 'none', 'hard', 'd/one', 'd/f', 'full/a', 'full/b', 'full/d', '', 'long', 'holes', 'suid', 'b~']
PARTS = ['mode', 'timestamps', 'ownership', 'links', 'xattr', 'all', 'mode,links', 'time', 'mode,timestamps', 'ownership,links', 'l,x']
RARE = ['--preserve=context', '--preserve=zz', '--backup=zz', '--backup=n', '--backup=e', '--update=o', '--update=n', '--update=x', '--sparse=x', '--reflink=y', '--zz', '-y', '--s', '--re', '--no', '--parents=x', '-S', '-t', '--context=x', '-Z', '--context', '--backup=', '--preserve=', '--ver', '--strip', '--path', '--copy']


def option(rng):
    if rng.random() < .04:
        return [rng.choice(RARE)]
    return rng.choice([['-f'], ['-f'], ['-b'], ['-b'], ['-u'], ['-l'], ['-l'], ['-s'], ['-d'], ['-P'], ['-L'], ['-H'], ['-p'], ['-a'], ['-x'], ['-n'], ['-i'], ['-i'], ['--remove-destination'], ['--remove-destination'], ['--attributes-only'],
                       ['--backup=' + rng.choice(['t', 'numbered', 'nil', 'existing', 'simple', 'never', 'none', 'off'])], ['-S', rng.choice(['.bak', '~', '', 'a/b', '.old'])], ['--preserve=' + rng.choice(PARTS)], ['--preserve=' + rng.choice(PARTS)], ['--no-preserve=' + rng.choice(PARTS)], ['--preserve'],
                       ['--update=' + rng.choice(['all', 'none', 'none-fail', 'older'])], ['--update'], ['--sparse=' + rng.choice(['never', 'auto', 'always'])], ['--reflink=' + rng.choice(['auto', 'never', 'always', 'auto'])], ['--strip-trailing-slashes'], ['--keep-directory-symlink'], ['--copy-contents'], ['--debug']])


def some_command(rng):
    args = [['-' + rng.choice(['r', 'r', 'R', 'rv', 'a', 'av'])] if rng.random() < .55 else [], ['-v'] if rng.random() < .5 else []]
    args += [option(rng) for _ in range(rng.choice([0, 0, 1, 1, 1, 2, 2, 3]))]
    thing = lambda: rng.choice(rng.choice([FILES, FILES, OTHERS, FOLDERS, FOLDERS]))
    shape = rng.random()
    if shape < .5:
        names = [thing(), rng.choice(rng.choice([INTO, NEW, NEW]))]
    elif shape < .6:
        names = [thing()]
        names.append(names[0] if rng.random() < .6 else thing())
    elif shape < .9:
        names = [thing() for _ in range(rng.choice([1, 2, 2, 3]))] + [rng.choice(INTO)]
    else:
        names = [thing() for _ in range(rng.choice([0, 1, 2]))]
    if rng.random() < .1:
        args.append(['--parents'])
    if rng.random() < .1:
        args.append(rng.choice([['-T'], ['-T'], ['-t', rng.choice(INTO)], ['--target-directory=' + rng.choice(INTO)]]))
    if any(a.startswith('--copy') for a in sum(args, [])) or not any(a and a[0][:2] in ('-r', '-R', '-a') for a in args):   # reading a pipe never ends
        names = [n for n in names if n not in ('fifo', 'd/sub/pipe', '.', 'd', 'd/', 'd/.', './d', 'ld', 'ld/', 'd/ls', 'd/sub/..', 'e/ld', 'le', 'e')] or ['a', 'e']
    flat = sum(args, [])
    if '-L' in flat or '-l' in flat or '-H' in flat:   # with these, a folder can be copied into itself without end
        names = [n if n in FILES + OTHERS else 'empty' if k == len(names) - 1 else 'u' for k, n in enumerate(names)]
        args = [[a[0], 'empty'] if a[:1] == ['-t'] else ['--target-directory=empty'] if a and a[0].startswith('--target') else a for a in args]
    if names and names[-1] in ('fifo', 'd/sub/pipe'):
        names[-1] = 'new'
    rng.shuffle(args)
    env = [rng.choice(['VERSION_CONTROL=t', 'VERSION_CONTROL=simple', 'VERSION_CONTROL=zz', 'SIMPLE_BACKUP_SUFFIX=.old', 'POSIXLY_CORRECT=1'])] if rng.random() < .08 else []
    answers = ['|' + rng.choice(['y\n', 'n\n', 'y\ny\ny\n', 'yes\nno\n', 'n\ny\n', '\n', 'Y'])] if ['-i'] in args and rng.random() < .8 else []
    return env + answers + [x for a in args for x in a] + ['--'] * (rng.random() < .3 or any(n[:1] == '-' for n in names)) + names


def case(program, args, folder, mask=0o022, setup=None):
    """Runs one command in a fresh tree. `|text` is what it can read, `NAME=value` a variable."""
    here = os.path.join(folder, 'here')
    os.mkdir(here)
    make(here)
    if setup:
        setup(here)
    env, rest, text = {'PATH': '/usr/bin', 'LC_ALL': 'C'}, [], b''
    for x in args:
        if x.startswith('|'):
            text = x[1:].encode()
        elif not rest and '=' in x and x.split('=')[0].replace('_', '').isupper():
            env.update([x.split('=', 1)])
        else:
            rest.append(x)
    if len(program) > 1:   # inside the sandbox
        program = [here if program[k - 1] == '--chdir' else x for k, x in enumerate(program)]
    start = time.time_ns() - 10**8
    try:
        q = subprocess.run(program + rest, cwd=here, env=env, input=text, capture_output=True, timeout=WAIT, umask=mask)
        result = q.returncode, q.stdout, q.stderr.replace(program[-1].encode(), b'cp')
    except subprocess.TimeoutExpired:
        result = 'timeout', b'', b''
    after = look(here, start)
    clean(here)
    return result, after


def told(args, result, after):
    code, out, err = result
    return b'%r %s\n%b\n%b\n' % (args, str(code).encode(), out, err) + '\n'.join(f'{k!r} {v}' for k, v in sorted(after.items())).encode()


def fixed(args, setup=None):
    def play(program, folder):
        result, after = case(program, args, folder, setup=setup)
        return result[0], result[1] + told(args, result, after), result[2]
    play.about = args
    return play


def drawn(seed, count):
    def play(program, folder):
        rng = random.Random(seed)
        parts = []
        for _ in range(count):
            mask, args = rng.choice([0o022, 0o022, 0o077, 0, 0o027]), some_command(rng)
            parts.append(told(args, *case(program, args, folder, mask)))
        return 0, b'\n'.join(parts), b''
    play.about = f'commands {seed}'
    return play


COMMANDS = r"""
a new
a e
a b new2
a b e
a nope/x
a nope/
a b nope/
a
nope x
nope a e
d new
-r d new
-r d e
-r d empty/
-r d/. new
-r d/ new
a a
a hard
a la
la a
la new
-d la new
-P la new
ld new
-r ld new
-rL ld new
-rH ld new
-a ld new
lbad new
-r lbad new
a lbad
a loop
loop new
a e/lb
a e/lm
-f a e/lm
a ro
-f a ro
none new
none a e
-r shut new
-r fixed new
a fixed/new
-r a fixed
-r d d/new
-r d d
-r . e
-r e e/new
-r fifo new
-r --copy-contents nothing new
suid new
-p suid new
wide new
x new
a x
--preserve=xattr x new
-a x new
-rv d new
-rv e new
-av d new
-v a b e
-vf a b e
-v a la new
-vb a e/f
-vb b e/b
-vfb a b x e
-v --backup=t x e
-v --backup=t b e
-v --backup=nil x b e
-v --backup=simple x e
-v --backup=none x e
-v --backup=off b e
-v --backup=foo x e
VERSION_CONTROL=t -vb b e
VERSION_CONTROL=bad -vb b e
VERSION_CONTROL=bad -v b e
-vS .bak b e
SIMPLE_BACKUP_SUFFIX=.zz -vb b e
SIMPLE_BACKUP_SUFFIX=a/b -vb b e
-vb -S a/b b e
-vb -S '' b e
-vfb a a
-vf a a
-vb a a
-vfb --backup=t a a
-vfb a la
-rvb d e
-rvbT d e/d
-rvT d e/d
-rT d empty
-rT d a
-r d a
-T a e
-T a empty
-u a e/a
-uv b e
-uv a e/a e
-uv --update=none b e
-uv --update=none-fail b e
-v --update=none-fail b a e
-v --update=older b a x e
-v --update=all a e
--update=zz a e
-nv b a e
-n b nope/x
-iv b e
-iv b e |y
-iv b e |yes\nno
-iv b e |n
-iv b a e |y\ny\n
-ifv b a e |y\ny\n
-inv b e |y\n
-niv b e |y\n
-iuv b e |y\n
-iv --backup b e |y\n
-iv a e/lm |y\n
-l a new
-lv a e
-lfv a e
-lv a hard
-lv d/one hard
-lv la new
-lvL la new
-lvP la new
-rlv d new
-lb a e/b
-sv a new
-sv a e
-sv a e/new
-rsv d new
-sfv /etc/passwd e/f
-sfv a b
-sfv a a
-lfv a a
-ls a new
--parents u/v/w/t new
--parents u/v/w/t e
-v --parents u/v/w/t e
-v --parents u/v/w/t u/v e
-rv --parents u/v e
-pv --parents u/v/w/t e
-v --parents ./u/v//w/t e
-v --parents nope/x e
-v --parents a e
-v --parents d/f e
-v --parents e/d/f d
--parents a new
--parents a b
-v --remove-destination a ro
-v --remove-destination a e
-v --remove-destination a la
-v --remove-destination a hard
-v --remove-destination a lbad
-v --remove-destination a a
-v --remove-destination b e/lb
--attributes-only x new
--attributes-only -p x b
--attributes-only x b
--attributes-only -v x b
-r --keep-directory-symlink d e/ld/
-rv --keep-directory-symlink d e
-rvT --keep-directory-symlink d ld
-rvT d ld
-rv full e
-rv full/. e
-rv e/. full
-rv ./d ld empty
-rv d d empty
-v a a empty
-v a full/a empty
-v a hard ./a empty
-rv d/ d/. empty
-rv full/a full/d a empty
-v a/ new
-v --strip-trailing-slashes a/ new
-v --strip-trailing-slashes ld/ new
-rv ld/ new
-rv ld/ empty
-v a new/
-rv d new/
-t e
-vt empty a b
-vt nope a
-vt a b
-t e -T a
-t e -t empty a
-vt empty/ a
-p a new
-p ld/f new
-dp la new
-a d new
--preserve d new
--preserve=mode wide new
--preserve=mode a x
--preserve=timestamps a new
--preserve=ownership suid new
--preserve=links -r d new
--preserve=links d/one d/two hard empty
-a d hard d/one empty
--preserve=links -l d/one d/two empty
--preserve=all x new
--preserve=xattr x a new
--preserve=context a new
--preserve=foo a new
--preserve= a new
--preserve=mode,foo a new
--preserve=mode,all,ti a new
--no-preserve=mode suid new
--no-preserve=mode wide new
--no-preserve=mode b new
--no-preserve=mode -r d/sub new
--no-preserve=mode b e/x
--no-preserve=all -a x new
--no-preserve=xattr -a x new
-a --no-preserve=timestamps x new
--no-preserve=links -a d new
-p --no-preserve=mode suid new
--no-preserve a new
-Z a new
--context a new
--context=foo a new
--reflink a new
--reflink=never a new
--reflink=auto a new
--reflink=x a new
--sparse=always zeros new
--sparse=never holes new
--sparse=auto holes new
--sparse=auto zeros new
--sparse=always mixed new
mixed new
--sparse=x a new
--reflink --sparse=never a new
--reflink=auto --sparse=always a new
--debug a new
--debug -r d new
--debug holes new
--debug --sparse=always zeros new
--debug --reflink=never a new
--debug nothing new
--debug a e
--debug -u b e
--debug --attributes-only a new
--debug -l a new
-x -r d new
-y a new
--foo a new
--s a new
--p a new
--re a new
-S
--backup= a new
-b --attributes-only a e/f
-abdfiHlLnPprsuvxZ a new
-ls -n a new
-l --backup a new
-b -n a new
-b --update=none a new
-b -u a new
-i -n a e/f |y
a new -v
-- -n new
-n -- -n new
-v 'sp ace' "it's" empty
-v odd/. empty
--
a b x
a b hard x
-n -r d d
-nT -r d d
-n a a
-nT -r full e
-u a a
-uT -r d d
--update=none-fail -rT d d
--update=none-fail a a
--update=none-fail -rT d e
--update=none-fail -T a e
-nT a e
-iT a a
-iT -r d d
-iT -r d e
-iT -r d a |y
-nT -r d a
-uT -r d a
-uT a e
-r full full
-r full/. full
-s -r full/. full/.
-n -r full/. full/.
b a/x
b shut/x
b shut/in
-f b shut/in
-r d shut/x
-r d a/x
-l b a/x
-d la a/x
--debug -n a e/f
--debug -u e/b b
--debug --update=none-fail a e/f
--debug -i a e/f |n
--backup=t -v a a full/a empty
-l a a full/a empty
-s -v /etc/passwd /etc/passwd /etc/./passwd .
-n a a full/a empty
-f a a full/a empty
-rv d ''
-rpv d ''
-r --preserve=timestamps d ''
-r --preserve=ownership d ''
-r --preserve=mode d ''
-r --no-preserve=mode d ''
-rT d ''
a ''
-r a ''
-l a ''
-s a ''
-d la ''
-bv a ''
-rbv d ''
a b ''
-t '' a
-rv d full ''
'' new
-n --update=all a e/f
--update=none --update=all a e/f
--update=none-fail --update=all a e/f
--update=all -n a e/f
-u --update=all a b
-i --update=all a e/f |n
--update=all -i a e/f |n
-n --update=older b e/f
--update=older -n b e/f
-n -u b e/f
-u -n b e/f
-i --update=none a e/f |y
--update=none -i a e/f |n
-n --update=none-fail a e/f
--update=none-fail -n a e/f
--update=none-fail -i a e/f |n
-i --update=none-fail a e/f |n
--update=none-fail -u b e/f
-u --update=none-fail b e/f
-u --update=none b e/f
--update=none -u b e/f
-u --update b e/f
--update=older --update=none b e/f
--update=none --update=older b e/f
--update=none --update=none-fail b e/f
--update=none-fail --update=none b e/f
-f -i a e/a |y
-i --remove-destination a e/a |y
-i -s /etc/passwd e/a |y
-i -b a e/a |y
-i -d la e/a |y
-i -d la e/lb |y
-i a lbad |y
-i a e/lm |y
-i -r d e |y\ny\ny\ny
-i -rb d e |y\ny\ny\ny
-v ld/f ld/f
-v --remove-destination ld/f ld/f
-vb ld/f ld/f
-vbf ld/f ld/f
-v --remove-destination ld/f d/f
-v ld/f d/f empty
-v ld/f ld/f empty
-v ld/f d/f ld/../d/f empty
-rv ld/sub ld/sub empty
-rv ld/sub d/sub empty
-rv ld/ ld/new
-rv d ld/new
-rv ld/ d/new
-rv ld/. ld/new
-rv d/ ld
-rv d/. ld
-rv d/. d/ld
-rv d/. d/sub/new
-rv ld/. ld/sub/new
-v a full/a le
-v full/a a -f le
-v a full/a le/ e
-vf a a le
--backup=simple -v a a le
--backup=nil -v a a le
-lvf ld/f ld/f
-lv ld/f d/f
-aPv ld/lf ld/lf
-aPvb ld/lf ld/lf
-aPv ld/lf d/lf
-aPvb ld/lf d/lf
-vb ld/f d/f
-vb --remove-destination ld/f d/f
-vb ld/one d/one
-v --remove-destination ld/one d/one
-v --remove-destination ld/one d/two
-vbf ld/f d/f
-rvT --remove-destination d/. d/sub/..
-rvT -b d/. d/sub/..
-rvT --remove-destination ld/. d
--debug --sparse=never a new
--debug --sparse=never holes new
--debug --reflink=never a fixed/new
--debug --sparse=always a fixed/new
--debug --sparse=always holes new
--debug --sparse=always --reflink=never holes new
-a d/. fixed
-r --preserve=xattr d/. fixed
-a d/. empty
-a x ro
-a x fixed/in
--preserve=xattr x ro
--preserve=xattr x fixed/in
-f --preserve=xattr x ro
--preserve=xattr --attributes-only x wide
-p --parents d/f e
-p --parents d/sub/s e
-a --parents d/sub e
--parents ./d/f sticky
--no-preserve=mode --parents d/sub/s e
--no-preserve=mode --parents d/sub/s empty
--no-preserve=mode b e/b
--no-preserve=mode -r d e
-bf e/f e
-bf e/f e/f
-bvf e/f e/f~
-bv e/b~ e/b
-bv --backup=t e/b~ e/b
-T a ''
-T -l a ''
-rT d/. ''
a /dev/null
a /dev/full
long /dev/full
/dev/null new
/dev/null e/f
-r /dev/null new
/proc/version new
--sparse=always /proc/version new
--debug /proc/version new
/etc/passwd /etc/passwd
-a --attributes-only d/. fixed
-a --no-preserve=links d/. fixed
-a --no-preserve=mode d/. fixed
-a --no-preserve=xattr d/. fixed
-a --preserve=links d/. fixed
-a --attributes-only d/. fixed/in
-a --preserve=xattr d/. fixed
--preserve=xattr -a d/. fixed
-a u/v d/sub/.. fixed
-v -a u/v d/sub/.. ./d/f fixed
--attributes-only -av --no-preserve=links -- u/v d/sub/.. .//d//f fixed
-a e e
-a -b e e
-av -b --parents e e
-av --parents e e
--no-preserve=mode -r sticky new
-a --no-preserve=mode sticky new
-r --no-preserve=mode fixed new
-r --no-preserve=mode shut new
-av -u hard d/. empty
-auv d/one d/two full/a full
-auvb d/one d/two hard e
-r d fixed/new d empty
-a --attributes-only d/. fixed/.
-r --attributes-only --preserve=xattr d/. fixed
-v -i -t e -u -R -l -- 'sp ace' e/f
-r -b d/. ro
-r -H -b d/. ro
-r -H -b d ro
-a -H d empty
-a -H ld empty
-a -H e/ld empty
-a -L ld/ empty
-a -L e/ld empty
-rp ld/ empty
-a ld/ empty
-a -H le/ empty
-r -H --preserve=xattr ld empty
-r --preserve=xattr ld/ empty
POSIXLY_CORRECT=1 a lbad
-r -i d/. d/. |y
-rl -i d/. d/. |y
-r -i d/. d/. |n
-r -i d e/ld/.. |n
-r . ''
-r full/. ''
-r --parents full/../a e
--parents full/../a e
--parents full/../a full/../b e
-b -f -T -r ld ld
-b -f -T -r e/ld e/ld
-b -f -T e/ld e/ld
-b -f -T -d e/ld e/ld
-b -f -T -d e/lb e/lb
-b -f -T -d lb lb
-b -f -d lb lb
-b -f e/f e/f
-b --attributes-only -f -T -r e/ld e/ld
-b --attributes-only -f -T a a
-a --parents e/d e/d
-a --parents e/d empty
-a --parents u/v/w empty
-f -u long loop
-f -n long loop
-vf -i a loop |n
-vf -i a loop |y
-f --update=none-fail a loop
-vf a b loop
-vf --debug a loop
-f -T a loop
-vfb a loop
-vfd la loop
-vfr d loop
-vfL -r full loop
-vfp a loop
-vf --attributes-only a loop
-vf --remove-destination a loop
-f loop a
-fl a loop
-rv --keep-directory-symlink d ''
-b -i a '' |n
-b -i a '' |y
-b -r -i la '' |y
-b -r la ''
-b -r --keep-directory-symlink d ''
-r --copy-contents u ''
-r --preserve=all u ''
-r --preserve=all d fixed/.
-r --preserve=all --attributes-only d/. fixed
-r --preserve=all d/. fixed
-rT --keep-directory-symlink u ld
-r --keep-directory-symlink u/. ld/.
-r --keep-directory-symlink u/. ld
-r --keep-directory-symlink full/. e
-f -u --backup=numbered -v lb lb
-f -b lb lb
-r --keep-directory-symlink --copy-contents u ''
-a --preserve=all d/. fixed
--preserve=all -a d/. fixed
-r --keep-directory-symlink -b ld/ e
"""
CHECKS = []
SCENARIOS = [fixed([x.replace('\\n', '\n') for x in shlex.split(line)]) for line in COMMANDS.strip().splitlines()] + [drawn(seed, 20) for seed in range(60)]


def full(program, folder):
    result = case(program, ['-v', 'a', 'new'], folder)
    with open('/dev/full', 'wb') as out:
        done = subprocess.run(program + ['-v', '/etc/passwd', 'new'], cwd=folder, stdout=out, stderr=subprocess.PIPE, env={'PATH': '/usr/bin', 'LC_ALL': 'C'})
    return done.returncode, told([], *result), done.stderr


full.about = 'full output'
SCENARIOS.append(full)
# After the first run the copies are there and are written again.
BENCH = [['--reflink=never', '{text}', '{memory}'], ['-rT', '{copies}', '{memory}.tree']]
