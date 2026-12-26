"""Compare a tool with the original on synthetic inputs: check.py NAME BINARY [SEED [ROUNDS]].

Cases live in cases/NAME.py. Exit code, output and error text must all match. PREPARE there adds
to the folder that all cases share. SCENARIOS there are
functions that start the tool themselves, to change its files while it runs. Where bubblewrap
works, both programs run with only their temporary folder writable and no network.
"""
import json, os, random, runpy, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))


def random_text(rng, size, alphabet):
    return bytes(rng.choices(alphabet, k=size))


def files():
    """Every input, by name. The same bytes every time."""
    rng = random.Random(1)
    letters, spaced = b'abcXYZ019', b'ab c\t\n\r\v\f.:,\xa0'
    made = {
        'plain.txt': b'one two\nthree\n\nfour  five\tsix\n', 'empty.txt': b'', 'no_newline.txt': b'a b\nlast line',
        'only_newlines.txt': b'\n\n\n', 'one_newline.txt': b'\n', 'long.txt': b'x' * 200_000 + b'\nend\n',
        'fields.txt': b'a:b:c\nno fields\n::\nx:y\n:\n:lead\ntrail:\n', 'repeat.txt': b'a\na\nb\na\n\n\nb\nB\nb \n b\n',
        'many.txt': b''.join(b'line %d\n' % i for i in range(50_000)),
        'nul.txt': b'a\0b\0\nc\0\0d\n\0', 'names0.txt': b'plain.txt\0empty.txt\0with space.txt\0', 'crlf.txt': b'one\r\ntwo\r\n\r\nthree',
        'bad_utf8.txt': b'ok\n\xff\xfe\x80 \xc3\n\xe2\x82\n\xed\xa0\x80\nend\xf0', 'utf8.txt': 'naïve café\n日本語 テキスト\n🙂 ok\n'.encode(),
        'every_byte.bin': bytes(range(256)) * 3, 'random.bin': rng.randbytes(70_000), 'page.txt': b'0123456\n' * 512,
        'spaces.txt': random_text(rng, 20_000, spaced), 'letters.txt': random_text(rng, 9_000, letters + b'\n\n'),
        'with space.txt': b'spaced name\n', 'new\nline.txt': b'odd name\n', "quote's.txt": b"it's\n", '-dash.txt': b'dash\n',
        'large.txt': b''.join(b'%d word%d  tail\n' % (rng.randrange(10 ** 9), i) for i in range(400_000)) + b'no end',
    }
    marks = [b'\\:\\:\\:\n', b'\\:\\:\n', b'\\:\n']
    made['sections.txt'] = b''.join(rng.choice([b'\n', b'\n', b'text 12\n', b'even abab\n', b'aa1\n', b'x\\:\n', b'\\:x\n', *marks]) for _ in range(300))
    made['sections_large.txt'] = b''.join(b'%d word\n' % i * (i % 3) + b'\n' + (rng.choice(marks) if i % 5000 == 77 else b'') for i in range(900_000))
    made['patterns.txt'] = b''.join(random_text(rng, rng.randrange(9), b'aaabbbc1 .*+{}()|^$]\\_\xe9\x00') + b'\n' for _ in range(400))
    numbers = [b'', b'-', b'+', b'.', b' ', b'0', b'00', b'-0', b'.0', b'1', b'01', b'1.0', b'1.', b'.5', b'-.5', b'10', b'9', b'99999999999999999999', b'100000000000000000000', b'0.1', b'0.10', b'0.3', b'1e3', b'1E-3', b'1e', b'1e+',
               b'1e400', b'1e-4940', b'4e-4951', b'1e-4960', b'1e4932', b'2e4932', b'0x', b'0x1f', b'0x1.8p1', b'0x.8', b'inf', b'Infinity', b'nan', b'nan(1)', b'1.0000000000000000001', b'1.00000000000000000001', b'0.99999999999999999999',
               b'18446744073709551615', b'18446744073709551617', b'1K', b'1k', b'1M', b'2G', b'1.5K', b'.5K', b'0K', b'1.K', b'1Q', b'1R', b'1024', b'1m', b'1 K', b'1,000', b'123456789012345678', b'123456789012345679', b'12345678901234567.8']
    made['numbers.txt'] = b''.join(rng.choice([b'', b'', b' ', b'\t', b'-', b'-', b' -', b'+', b'--']) + rng.choice(numbers) + rng.choice([b'', b'', b'x', b' a']) + b'\n' for _ in range(700))
    made['versions.txt'] = b''.join(random_text(rng, rng.randrange(8), b'ab.~019-_.\xe9') + rng.choice([b'', b'', b'.tar.gz', b'.c', b'.~1~', b'.7z']) + b'\n' for _ in range(900))
    made['mixed.txt'] = b''.join(b' '.join(rng.choice([b'Jan', b' feb', b'MAR', b'a.b', b'A-B', b'\tx', b'', b'10', b'9', b'-3.5', b'2K', b'\x01z', b'v1.10', b'v1.9']) for _ in range(rng.randrange(1, 6))) + b'\n' for _ in range(500))
    made['ordered.txt'] = b''.join(b'%06d word\n' % (i // 3 * 7) for i in range(3000))
    made['stamps.txt'] = b''.join(b'2026-12-%02dT%02d:00:00.000000Z %s%s\n' % (rng.randrange(1, 4), rng.randrange(3), rng.choice([b'INFO service started', b'info service started', b'INFO service', b'INFO service\0', b'INFO service\0\0 x']), rng.choice([b'', b' ok', b'\0', b' %d' % rng.randrange(50)])) for _ in range(12000))
    steps = [b'%07d %s\n' % (i, b'x' * (i * 7 % 23)) for i in range(400_000)]
    made['steps.txt'] = b''.join(steps)
    made['steps_late.txt'] = b''.join(steps[:390_000] + [b'0000009 late ' + b'y' * 90_000 + b'\n'] + steps[390_000:] + [b'0'])
    made['steps_twice.txt'] = b''.join(steps[:300_000] + steps[299_999:300_100] + [b'\n'] + steps[300_100:])
    made['dash0.txt'] = b'-\0plain.txt\0'
    made['late_nul.txt'] = b''.join(b'%d a line\n' % i for i in range(30_000)) + b'a\0b\n' + b'a line after\n' * 20_000
    made['blocks.txt'] = b''.join(b'%06d %s\n' % (i, b'ab ' * (i * 13 % 40)) for i in range(60_000)) + b'x' * 300_000 + b'a\n' + b'needle\n' * 30_000 + b'end a'
    made['words.txt'] = b''.join(b'%s\n' % random_text(rng, rng.randrange(1, 5), b'abc') for _ in range(300))
    made['log.jsonl'] = b'\n'.join([
        json.dumps({'message': {'content': [{'type': 'tool_use', 'name': 'Bash'}, {'type': 'text', 'text': 'tool_use'}]}}).encode(),
        json.dumps({'message': {'content': 'plain text'}}).encode(), b'{broken', b'[]', b'', b'{"message":null}',
        json.dumps({'message': {'content': [{'type': 'tool_use', 'name': 'Read'}, {'type': 'tool_use', 'name': 'Bash'}]}}).encode()]) + b'\n'
    return made


FILES = files()
# Only the tools they were made for use these.
OWN = ('log.jsonl', 'sections', 'patterns', 'numbers', 'versions', 'mixed', 'ordered', 'stamps', 'steps', 'dash0', 'late_nul', 'blocks', 'words')
TEXT = [name for name in FILES if not name.startswith(OWN)]

# These can destroy data or signal other processes, so they never run without the sandbox.
RISKY = {'rm', 'rmdir', 'unlink', 'mv', 'cp', 'dd', 'ln', 'install', 'truncate', 'chmod', 'rsync', 'kill', 'pkill',
         'timeout', 'pidwait', 'tar', 'cpio', 'unzip', 'xargs', 'find', 'awk', 'ps', 'git', 'make', 'sync', 'sed', 'mkdir'}


def sandbox(folder):
    box = ['/usr/bin/bwrap', '--ro-bind', '/', '/', '--dev', '/dev', '--proc', '/proc', '--unshare-pid', '--unshare-net',
           '--die-with-parent', '--bind', folder, folder, '--chdir', folder]
    try:
        works = subprocess.run(box + ['true'], capture_output=True, timeout=10).returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        works = False
    return box if works else []


def run(command, case, folder, position=False):
    """Runs one case. `<name` in the arguments is standard input from a file, `|name` from a pipe,
    `>full` writes to a full device, and `NAME=value` before the first other argument sets a variable.
    With `position`, where the program left standard input counts as part of its output."""
    args, env = [], {**os.environ, 'LC_ALL': 'C'}
    source, piped, out = subprocess.DEVNULL, None, subprocess.PIPE
    for part in case:
        if part.startswith('<') and part[1:] in FILES:
            source = open(os.path.join(folder, part[1:]), 'rb')
        elif part.startswith('|') and part[1:] in FILES:
            source, piped = None, FILES[part[1:]]
        elif part == '>full':
            out = open('/dev/full', 'wb')
        elif not args and part.split('=')[0].isupper() and '=' in part:
            env.update([part.split('=', 1)])
        else:
            args.append(part)
    try:
        done = subprocess.run(command + args, cwd=folder, stdout=out, stderr=subprocess.PIPE, timeout=20, env=env,
                              **({'input': piped} if piped is not None else {'stdin': source}))
        at = os.lseek(source.fileno(), 0, 1) if position and hasattr(source, 'fileno') else 0
    except subprocess.TimeoutExpired:
        return 'timeout', b'', b''
    finally:
        for handle in (source, out):
            if hasattr(handle, 'close'):
                handle.close()
    return done.returncode, (done.stdout or b'') + (b'[stdin left at %d]' % at if at else b''), done.stderr


def play(scenario, command):
    """Runs one scenario in a fresh folder."""
    with tempfile.TemporaryDirectory() as folder:
        os.mkdir(os.path.join(folder, 'folder'))
        box = sandbox(folder)
        name = os.path.basename(command[0])
        if name in RISKY and not box and os.environ.get('BLOODBOX_CONTAINED') != '1':
            sys.exit(f'{name} scenario requires isolation.')
        return scenario(box + command, folder)


def main():
    name, mine = sys.argv[1], os.path.abspath(sys.argv[2])
    seed, rounds = (int(x) for x in (sys.argv[3:] + ['1', '300'][len(sys.argv) - 3:]))
    path = f'{HERE}/cases/{name}.py'
    if not os.path.exists(path):
        sys.exit(f'No cases for {name} yet. Add cases/{name}.py.')
    if not os.path.exists(mine):
        sys.exit(f'{mine} is missing. Run ./dev build {name} first.')
    spec = runpy.run_path(path, {'TEXT': TEXT, 'FILES': FILES})
    cases = list(spec['CHECKS'])
    if 'random_case' in spec:
        rng = random.Random(seed)
        cases += [spec['random_case'](rng) for _ in range(rounds)]
    original = [sys.executable, '-I', f'{HERE}/oracles/logs.py'] if name == 'logs' else [f'/usr/bin/{name}']
    # The original names itself as it was started, and some print the whole path in one message.
    own, theirs = mine.encode(), f'/usr/bin/{name}'.encode()
    failed = skipped = 0

    def compare(case, want, got):
        nonlocal failed, skipped
        if want[0] == 'timeout':   # the original never answered, so there is nothing to compare with
            skipped += 1
            return
        want = (want[0], *(x.replace(theirs, name.encode()) for x in want[1:]))
        got = (got[0], *(x.replace(own, name.encode()) for x in got[1:]))
        if want != got:
            failed += 1
            if failed <= 5:
                print(f'FAIL {name} {case}')
                for label, (code, out, err) in (('want', want), ('got ', got)):
                    print(f'  {label} exit {code} {out[-300:]!r} {err[:300]!r}')

    with tempfile.TemporaryDirectory() as parent:
        # A folder further down, because others change the shared one that `..` would be.
        folder = os.path.join(parent, 'here')
        os.mkdir(folder)
        box = sandbox(folder)
        contained = os.environ.get('BLOODBOX_CONTAINED') == '1'   # already in a throwaway container
        if name in RISKY and not box and not contained:
            sys.exit(f'{name} is only checked inside bubblewrap, which does not work here.')
        os.mkdir(os.path.join(folder, 'folder'))
        for file, data in FILES.items():
            with open(os.path.join(folder, file), 'wb') as handle:
                handle.write(data)
        if 'PREPARE' in spec:
            spec['PREPARE'](folder)
        # Tools that change nothing can have several cases at once.
        with ThreadPoolExecutor(8 if spec.get('READS_ONLY') else 1) as pool:
            both = lambda case: [run(box + command, case, folder, spec.get('POSITION')) for command in (original, [mine])]
            for case, results in zip(cases, pool.map(both, cases)):
                compare(case, *results)
        # No tool rebuilds these two. They must be refused, never ignored.
        for case in (['--help'], ['--version']):
            want, got = (run(box + command, case, folder) for command in (original, [mine]))
            cases.append(case)
            if got != want and (got[0] in (0, 'timeout') or not got[2]):
                failed += 1
                print(f'FAIL {name} {case} is neither supported nor refused: exit {got[0]}')
    # Scenarios mostly wait, so many can run at once.
    scenarios = spec.get('SCENARIOS', [])
    with ThreadPoolExecutor(12) as pool:
        for scenario, *results in zip(scenarios, *(pool.map(lambda s, c=command: play(s, c), scenarios) for command in (original, [mine]))):
            compare(scenario.about, *results)
    cases += scenarios
    print(f'{len(cases) - failed - skipped} of {len(cases)} match' + (f', {skipped} skipped because the original took over 20 seconds' if skipped else ''))
    sys.exit(failed > 0)


if __name__ == '__main__':
    main()
