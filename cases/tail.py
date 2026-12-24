import os, subprocess, time

ODD = ['missing.txt', 'folder', '', '-', '/proc/self/comm', '/sys/kernel/mm/transparent_hugepage/enabled', '/dev/null', 'a:b']
COUNTS = ['0', '1', '2', '3', '10', '100', '-0', '-1', '-2', '-100', '+0', '+1', '+2', '+3', '+100', '4096', '+4096', '4097', '131072', '+131073', '60000',
          '1k', '+1K', '1kB', '1b', '+1b', '1M', '1KiB', ' 7', '99999999999999999999', '+99999999999999999999', '5Y', '+49999', '49999', '50000', '+50001']
BAD = ['x', '', '1x', '-x', '+x', '0x1', '1Ki', '--1', '+-1', '-+1', '1 ', '1g', '+', '-']
FLAGS = ['-q', '-v', '-z', '--quiet', '--silent', '--verb', '--zero-terminated', '-qv', '-vq']

CHECKS = [[o, n, f] for o in ('-n', '-c') for n in ('0', '1', '3', '+1', '+3', '5000', '+5000') for f in TEXT + ODD]
CHECKS += [[o, n, via + f] for o in ('-n', '-c') for n in ('2', '+2', '200000', '70000') for f in TEXT for via in '<|']
CHECKS += [[o, n, 'plain.txt', 'folder', 'fields.txt'] for o in ('-n', '-c') for n in ('0', '1', '9999', '+0', '+1', '+2', '+9999')]
CHECKS += [[o + n, 'plain.txt'] for o in ('-n', '-c', '--lines=', '--bytes=') for n in COUNTS + BAD]
CHECKS += [[o, 'many.txt'] for o in ('-5', '-5c', '-5b', '-5l', '-5k', '-5m', '-5q', '-5cl', '+5', '+5c', '+5b', '+5l', '-b', '-l', '+', '+b', '+c', '+l', '-05', '-5x', '+5x',
                                     '-99999999999999999999', '-9999999999999999999b', '-', '-5cq')]
CHECKS += [['-1', '-2', 'plain.txt'], ['plain.txt', '-2'], ['plain.txt', '+2'], ['-2', 'plain.txt', 'fields.txt'], ['+2', 'plain.txt', 'fields.txt'], ['-q5'],
           ['-2', '--', 'plain.txt'], ['+2', '--', 'plain.txt'], ['+2', '--', '-dash.txt'], ['-2', '-dash.txt'], ['--', '-2'], ['--', '+2'], ['--', '+2', 'plain.txt'],
           ['-5', '|many.txt'], ['+5', '|many.txt'], ['-5c', '<many.txt'], ['-1', '-n2', 'plain.txt'], ['-n2', '-1', 'plain.txt'], ['-c2', '-2', 'plain.txt'],
           ['--', '-dash.txt'], ['-x'], ['--nope'], ['-n'], ['-c'], ['--lines'], ['--v'], ['-n2', '-c3', 'plain.txt'], ['-c3', '-n2', 'plain.txt'],
           ['-zn2', 'nul.txt'], ['-zn+2', 'nul.txt'], ['plain.txt', '>full'], ['-c', '+1', 'many.txt', '>full'], ['-n', '1', '-', '-', '<plain.txt'], ['-v', '<plain.txt'],
           ['-s', 'x', 'plain.txt'], ['-s', '-1', 'plain.txt'], ['-s', '0.5', 'plain.txt'], ['-s', '1e1', 'plain.txt'], ['-s', '', 'plain.txt'], ['-s', '1s', 'plain.txt'],
           ['--pid=x', 'plain.txt'], ['--pid=-1', 'plain.txt'], ['--pid=1', 'plain.txt'], ['--pid=99999999999', 'plain.txt'], ['--retry', 'plain.txt'], ['--follow=foo', 'plain.txt'],
           ['--max-unchanged-stats=x', 'plain.txt'], ['--max-unchanged-stats=2', 'plain.txt'], ['-f', 'missing.txt'], ['--follow=name', 'missing.txt'], ['-f', '|plain.txt'],
           ['-f', '-n2', '|many.txt'], ['--retry', '--pid=1', 'plain.txt'], ['POSIXLY_CORRECT=1', 'plain.txt', '-n1'], ['missing.txt', 'fields.txt', 'plain.txt'], ['-n0', 'missing.txt']]
WEIRD = ["it's", 'a\\b', '\x01', '\n', 'é', '1é', '"']
CHECKS += [[o + v, 'plain.txt'] for o in ('-n', '-c', '--nope=', '-s', '--pid=', '--follow=', '--max-unchanged-stats=') for v in WEIRD + ['']]


def random_case(rng):
    case = [rng.choice(FLAGS)] if rng.random() < .3 else []
    if rng.random() < .8:
        count = rng.choice(COUNTS) if rng.random() < .5 else rng.choice(['', '', '-', '+']) + str(int(10 ** rng.uniform(0, 7)))
        case += rng.choice([['-n', count], ['-c', count], ['-n' + count], ['-c' + count], ['--lines=' + count], ['--bytes', count]])
    case += [rng.choice(TEXT) if rng.random() < .85 else rng.choice(ODD) for _ in range(rng.choice([0, 1, 1, 1, 2, 3]))]
    if rng.random() < .15:
        case = ['%s%d%s' % (rng.choice('+-'), rng.randrange(300), rng.choice(['', '', 'b', 'c', 'l']))] + case[-rng.randint(0, 1):]
    return case + [rng.choice('<|') + rng.choice(TEXT)]


def follow(*args, steps, pause=('-s', '0.1')):
    """Starts the tool on files in a fresh folder, changes them step by step, then stops it."""
    def scenario(command, folder):
        def write(name, data, mode='ab'):
            with open(os.path.join(folder, name), mode) as handle:
                handle.write(data)
        write('a.log', b'1\n2\n3\n', 'wb')
        write('b.log', b'x\ny\n', 'wb')
        done = subprocess.Popen(command + [*pause, *args], cwd=folder, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env={**os.environ, 'LC_ALL': 'C'})
        for step in steps:
            time.sleep(.35)
            if step[0] == 'write':
                write(step[1], step[2])
            elif step[0] == 'replace':
                write(step[1] + '.new', step[2], 'wb')
                os.rename(os.path.join(folder, step[1] + '.new'), os.path.join(folder, step[1]))
            elif step[0] == 'cut':
                write(step[1], step[2], 'wb')
            elif step[0] == 'move':
                os.rename(os.path.join(folder, step[1]), os.path.join(folder, step[2]))
            elif step[0] == 'remove':
                os.remove(os.path.join(folder, step[1]))
            elif step[0] == 'folder':
                os.mkdir(os.path.join(folder, step[1]))
            elif step[0] == 'unfolder':
                os.rmdir(os.path.join(folder, step[1]))
        time.sleep(.35)
        still = done.poll() is None
        if still:
            done.terminate()
        out, err = done.communicate(timeout=10)
        return (still, done.returncode), out, err
    scenario.about = f'{" ".join(args)} {steps}'
    return scenario


ADD, MORE = ('write', 'a.log', b'4\n'), ('write', 'a.log', b'5\n6\n')
SCENARIOS = [
    follow('-f', '-n1', 'a.log', steps=[ADD, MORE]),
    follow('-f', '-n0', 'a.log', 'b.log', steps=[ADD, ('write', 'b.log', b'z\n'), MORE, ('write', 'a.log', b'no end'), ('write', 'a.log', b' yet\n')]),
    follow('-qf', 'a.log', 'b.log', steps=[ADD, ('write', 'b.log', b'z\n')]),
    follow('-f', 'a.log', steps=[('cut', 'a.log', b'n\n'), ADD]),
    follow('-f', 'a.log', 'b.log', steps=[('cut', 'a.log', b''), ADD]),
    follow('-f', 'a.log', steps=[('move', 'a.log', 'c.log'), ('write', 'c.log', b'moved\n')]),
    follow('-f', 'a.log', steps=[('remove', 'a.log'), ('write', 'a.log', b'other\n')]),
    follow('-F', 'a.log', steps=[('replace', 'a.log', b'new\n'), ADD]),
    follow('-F', 'a.log', steps=[('remove', 'a.log'), ('write', 'a.log', b'back\n'), ADD]),
    follow('-F', 'a.log', 'b.log', steps=[('move', 'a.log', 'c.log'), ('write', 'b.log', b'z\n'), ('write', 'a.log', b'back\n')]),
    follow('--follow=name', 'a.log', steps=[('remove', 'a.log'), ('write', 'a.log', b'back\n')]),
    follow('--follow=name', 'a.log', 'b.log', steps=[('remove', 'a.log'), ('write', 'a.log', b'back\n'), ('write', 'b.log', b'z\n')]),
    follow('-F', 'late.log', steps=[('write', 'late.log', b'hello\n'), ('write', 'late.log', b'again\n')]),
    follow('-F', 'late.log', 'a.log', steps=[ADD, ('write', 'late.log', b'hello\n'), ADD]),
    follow('-f', '--retry', 'late.log', steps=[('write', 'late.log', b'hello\n'), ('write', 'late.log', b'again\n')]),
    follow('-f', 'late.log', 'a.log', steps=[ADD]),
    follow('-f', 'folder', 'a.log', steps=[ADD]),
    follow('-f', 'folder', steps=[ADD]),
    follow('-f', '-c1', 'folder', 'a.log', steps=[ADD]),
    follow('-F', 'folder', steps=[ADD]),
    follow('-f', '--pid=999999999', 'a.log', steps=[ADD]),
    follow('-f', '--follow=name', 'a.log', steps=[('replace', 'a.log', b'new\n')]),
    follow('-f', '-c', '+3', 'a.log', steps=[ADD]),
    follow('-f', '-n', '+2', 'a.log', 'b.log', steps=[ADD]),
    follow('-F', 'a.log', steps=[('remove', 'a.log'), ('folder', 'a.log'), ('unfolder', 'a.log'), ('write', 'a.log', b'back\n')]),
    follow('--follow=name', 'a.log', 'b.log', steps=[('remove', 'a.log'), ('folder', 'a.log'), ('unfolder', 'a.log'), ('write', 'a.log', b'back\n')]),
    follow('-F', './sub/late.log', 'a.log', steps=[ADD, ('folder', 'sub'), ('write', 'sub/late.log', b'hello\n')]),
    follow('-zf', '-n1', 'a.log', steps=[('write', 'a.log', b'\0x\0')]),
    follow('-vf', 'a.log', steps=[ADD]),
    follow('-2f', 'a.log', steps=[ADD], pause=()),
    follow('+2f', 'a.log', steps=[ADD], pause=()),
]

POSITION = True
BENCH = [['-n', '1000000', '{text}'], ['-n', '+1000', '{text}'], ['-c', '50000000', '{text}'], ['{text}']]
