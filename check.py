"""Compare a tool with the original on synthetic inputs: check.py NAME BINARY [SEED [ROUNDS]].

Cases live in cases/NAME.py. Exit code, output and error text must all match. SCENARIOS there are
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
    made['log.jsonl'] = b'\n'.join([
        json.dumps({'message': {'content': [{'type': 'tool_use', 'name': 'Bash'}, {'type': 'text', 'text': 'tool_use'}]}}).encode(),
        json.dumps({'message': {'content': 'plain text'}}).encode(), b'{broken', b'[]', b'', b'{"message":null}',
        json.dumps({'message': {'content': [{'type': 'tool_use', 'name': 'Read'}, {'type': 'tool_use', 'name': 'Bash'}]}}).encode()]) + b'\n'
    return made


FILES = files()
TEXT = [name for name in FILES if name != 'log.jsonl' and not name.startswith(('sections', 'patterns'))]

# These can destroy data or signal other processes, so they never run without the sandbox.
RISKY = {'rm', 'rmdir', 'unlink', 'mv', 'cp', 'dd', 'ln', 'install', 'truncate', 'chmod', 'rsync', 'kill', 'pkill',
         'pidwait', 'tar', 'cpio', 'unzip', 'xargs', 'find', 'git', 'make', 'sync'}


def sandbox(folder):
    box = ['bwrap', '--ro-bind', '/', '/', '--dev', '/dev', '--proc', '/proc', '--unshare-pid', '--unshare-net',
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
        return scenario(sandbox(folder) + command, folder)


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
        want = (*want[:2], want[2].replace(theirs, name.encode()))
        got = (*got[:2], got[2].replace(own, name.encode()))
        if want != got:
            failed += 1
            if failed <= 5:
                print(f'FAIL {name} {case}')
                for label, (code, out, err) in (('want', want), ('got ', got)):
                    print(f'  {label} exit {code} {out[-300:]!r} {err[:300]!r}')

    with tempfile.TemporaryDirectory() as folder:
        box = sandbox(folder)
        contained = os.environ.get('BLOODBOX_CONTAINED') == '1'   # already in a throwaway container
        if name in RISKY and not box and not contained:
            sys.exit(f'{name} is only checked inside bubblewrap, which does not work here.')
        os.mkdir(os.path.join(folder, 'folder'))
        for file, data in FILES.items():
            with open(os.path.join(folder, file), 'wb') as handle:
                handle.write(data)
        for case in cases:
            compare(case, *(run(box + command, case, folder, spec.get('POSITION')) for command in (original, [mine])))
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


main()
