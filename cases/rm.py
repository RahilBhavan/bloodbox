"""Synthetic trees. check.py requires process and filesystem isolation for every invocation."""
import os
import random
import subprocess


def make(top):
    for name in ('d', 'd/sub', 'e', 'locked', 'closed'):
        os.mkdir(os.path.join(top, name))
    for name in ('a', 'b', 'c', 'empty', 'ro', 'a b', "it's", '-x', 'd/file', 'd/sub/f',
                 'd/\udcff', 'd/new\nline', 'locked/item', 'closed/item'):
        with open(os.path.join(top, name), 'wb') as handle:
            if name != 'empty':
                handle.write(b'test\0\xff')
    for target, name in [('d','ld'), ('a','la'), ('missing','bad'), ('loop','loop'), ('../b','d/up')]:
        os.symlink(target, os.path.join(top, name))
    os.mkfifo(os.path.join(top, 'pipe'))
    os.chmod(os.path.join(top, 'ro'), 0o444)
    os.chmod(os.path.join(top, 'locked'), 0o555)
    os.chmod(os.path.join(top, 'closed'), 0)


def exercise(number, commands):
    def play(program, folder):
        results = []
        for i, (args, answers) in enumerate(commands):
            top = os.path.join(folder, str(i))
            os.mkdir(top)
            make(top)
            start = [top if x == folder and program[k-1] == '--chdir' else x for k, x in enumerate(program)]
            done = subprocess.run(start + args, cwd=top, capture_output=True, input=answers, timeout=10,
                                  env={'LC_ALL':'C', 'PATH':'/usr/bin'})
            for name in ('locked', 'closed'):
                path = os.path.join(top, name)
                if os.path.isdir(path):
                    os.chmod(path, 0o755)
            left = sorted(os.path.relpath(os.path.join(root, n), top)
                          for root, dirs, files in os.walk(top) for n in dirs + files)
            results.append(b'%r %r %d %r %r %r' % (args, answers, done.returncode, done.stdout,
                                                   done.stderr.replace(program[-1].encode(), b'rm'), left))
        return 0, b'\n'.join(results), b''
    play.about = 'tree ' + str(number)
    return play


CHECKS = [[], ['-f'], ['-i'], ['-I'], ['--no-such'], ['-z'], ['--interactive=bad'], ['--interactive='],
          ['--preserve-root=bad'], ['--no-preserve-ro'], ['--v'], ['--dir=x'], ['--force=1']]
FIXED = [
    ['--no-preserve-root','-r','e'], ['-v','--','-x','d/\udcff','d/new\nline'],
    ['-rf','--one-file-system','--preserve-root=all','--interactive=once','-vd','d','e'],
    ['-f','--interactive=no','missing'], ['-r','d','ld/'], ['-id','closed'], ['-rid','closed'],
    ['-ri','pipe','a b','d'], ['-x'], ['--','-x'], ['-v','a','a','missing'], ['-f','missing','a/','a/b',''],
    ['-r','d/.','e/..','.','..'], ['-rf','d/..'], ['-r','no/.','a/..'],
    ['-rv','ld/'], ['-v','ld','la','bad','loop'], ['-d','ld/'], ['-v','e///','d//'],
    ['-iv','a','empty','ro','pipe','la','a b'], ['-dvi','e','d'], ['-rv','closed','locked'],
    ['-I','a','b','c','ro'], ['-Ir','d'], ['-rvi','d/'], ['--one-file-system','-r','d'],
    ['--preserve-root=all','-r','d'], ['-rfi','d'], ['-rif','d'], ['-r','--interactive=once','d'],
    ['--interactive=never','missing'], ['-v','d/file','d/sub/f'], ['-frv','d','d/file'],
    ['-r','--','-x','a b',"it's"], ['-i','a','b','c'], ['-ri','closed','locked'],
]
ANSWERS = [b'y\n'*24, b'n\n', b'yes\nno\nY\ny\n'*4, b'']
NAMES = ['a','b','empty','d','e','d/','d/sub','d/file','la','ld','ld/','loop','bad','ro','missing',
         'locked','closed','pipe','a b',"it's",'./a','a/','a/b','d/.','no/.','d/sub/..','d/up','-x','']
OPTIONS = ['-r','-R','-f','-i','-I','-v','-d','-riv','-rf','--interactive','--interactive=once',
           '--interactive=no','--interactive=yes','--one-file-system','--preserve-root','--dir']


def drawn(seed):
    rng = random.Random(seed)
    return [(rng.choices(OPTIONS, k=rng.randrange(5)) + ['--'] + rng.choices(NAMES, k=rng.randrange(1,6)),
             rng.choice(ANSWERS)) for _ in range(12)]


SCENARIOS = [exercise(i, [(a, reply) for reply in ANSWERS]) for i, a in enumerate(FIXED)]
SCENARIOS += [exercise(100+i, drawn(i)) for i in range(30)]
# Deletion benchmarks require fresh isolated trees on every repetition.
BENCH = [['target'], ['-r', 'target']]
