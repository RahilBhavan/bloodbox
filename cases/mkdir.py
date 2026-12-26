import os, random, subprocess

MODES = ['700', '755', '0', '1777', '2755', '4711', '00755', '00000', '7777', '777', '77', '7', '0700', 'u=rwx,go=', 'a-x', '+t', 'g+s', '+x', '-w', 'u=g', '=', 'o+w,g=u', 'a=', 'u=', 'g-s', 'a-s', '=rwx', '=rwxt', '+rt', 'o+w,+t', 'g+w,+t', 'ug+t', 'a++x', '=,u+rwx',
         'u-rwx', '+X', 'a-x+X', 'g=o', 'o=u-w', 'u=rw+x-r', '=t', '-t', '+s', 'u+s', 'g=rx', 'g+s,g=rx', 'a+rwx', '=755', '+20', '-1', '+0', 'g=s', 'u=s,g=u', 'go-rwx', '+rwxt', 'a=rx,u+w',
         'x', '8', '77777', '', 'u', 'u+x,', ',u+x', 'u+7', '+7x', '-', 'z+x', 'u+q', '0x1', '7,u+x', '+9', 'u=gx', '-w,', '100000', '00000000755', '=,=', '+x+', 'a', 'rwx']
PARTS = ['a', 'b', 'c', 'd e', "it's", 'n\nl', 'file', 'good', 'bad', 'closed', 'locked', 'group', '.', '..', 'x' * 300, '-dash', 'é', 'loop', 'lfile', 'a', 'b']


def some_path(rng):
    path = rng.choice(['', '', '', '', './', 'a/', 'b//']) + rng.choice(['/', '/', '/', '//', '/./']).join(rng.choices(PARTS, k=rng.choice([1, 1, 2, 2, 3, 4]))) + rng.choice(['', '', '', '/', '//', '/.'])
    return path if path.count('..') <= 1 and not path.startswith('..') else 'a'


def command(rng):
    args = [rng.choice([[], ['-p'], ['-p'], ['-v'], ['-pv'], ['--parents'], ['--verbose', '-p']])]
    if rng.random() < .45:
        mode = rng.choice(MODES) if rng.random() < .6 else ','.join(rng.choice(['', 'u', 'g', 'o', 'a', 'ug', 'go']) + rng.choice('+-=') + rng.choice(['', 'r', 'w', 'x', 'X', 's', 't', 'rw', 'rx', 'rwx', 'u', 'g', 'o', 'st', 'rwxst', 'xt', 'ws']) for _ in range(rng.choice([1, 1, 2, 3])))
        args.append(rng.choice([['-m', mode], ['-m' + mode], ['--mode=' + mode], ['--mode', mode]]))
    if rng.random() < .08:
        args.append(rng.choice([['-Z'], ['--context'], ['--context=x'], ['-j'], ['--nope'], ['--p'], ['--m'], ['-m'], ['--parents=x'], ['--verb']]))
    rng.shuffle(args)
    return [x for a in args for x in a] + ['--'] * (rng.random() < .5) + [some_path(rng) for _ in range(rng.choice([1, 1, 1, 2, 3, 0 if rng.random() < .2 else 1]))]


def state(top):
    lines = []
    for place, folders, names in os.walk(top):
        for name in sorted(folders + names):
            path = os.path.join(place, name)
            lines.append('%s %o' % (os.path.relpath(path, top), os.lstat(path).st_mode))
        folders.sort()
    return '\n'.join(sorted(lines)).encode('utf-8', 'surrogateescape')


def drawn(seed, count):
    def play(program, folder):
        results = []
        for number in range(count):
            rng = random.Random(seed * 1000 + number)
            top = os.path.join(folder, f'top{number}')
            for name, mode in (('', 0o755), ('real', 0o755), ('closed', 0), ('locked', 0o555), ('group', 0o2755), ('b', 0o755)):
                os.mkdir(os.path.join(top, name))
                os.chmod(os.path.join(top, name), mode)
            for name, to in (('good', 'real'), ('bad', 'nope'), ('loop', 'loop'), ('lfile', 'file')):
                os.symlink(to, os.path.join(top, name))
            open(os.path.join(top, 'file'), 'w').close()
            mask, args = rng.choice([0o022, 0o022, 0o077, 0, 0o027, 0o777, 0o333, 0o100]), command(rng)
            start = program if len(program) == 1 else [top if x == folder and program[k - 1] == '--chdir' else x for k, x in enumerate(program)]
            env = {'PATH': os.environ['PATH'], 'LC_ALL': 'C', **({'POSIXLY_CORRECT': '1'} if rng.random() < .1 else {})}
            done = subprocess.run(start + args, cwd=top, capture_output=True, stdin=subprocess.DEVNULL, env=env, umask=mask, timeout=20)
            results.append(b'%o %r %d\n%b%b%b' % (mask, args, done.returncode, done.stdout, done.stderr, state(top)))
            for place, folders, _ in os.walk(top):   # so that everything can be removed again
                for name in folders:
                    if not os.path.islink(os.path.join(place, name)):
                        os.chmod(os.path.join(place, name), 0o755)
        return 0, b'\n'.join(results).replace(program[-1].encode(), b'mkdir'), b''
    play.about = f'folders {seed}'
    return play


CHECKS = [[], ['-p'], ['-m', 'x'], ['-m', '700'], ['-m'], ['-j', 'a'], ['--mod'], ['--mode'], ['-m', "it's\n", 'a'], ['--context=x'], ['--verbose=1', 'a'], ['--c=x', '-m', 'q', 'a']]
def full(program, folder):
    with open('/dev/full', 'wb') as out:
        done = subprocess.run(program + ['-v', 'made', 'more'], cwd=folder, stdout=out, stderr=subprocess.PIPE, env={'PATH': os.environ['PATH'], 'LC_ALL': 'C'})
    return done.returncode, str(sorted(os.listdir(folder))).encode(), done.stderr


full.about = 'full output'
SCENARIOS = [full] + [drawn(seed, 30) for seed in range(60)]
# After the first run the folders are there, and that is what is measured.
BENCH = [['-p', '{made}/a/b/c'], ['-pm', '700', '{made}/d']]
