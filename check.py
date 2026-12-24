"""Compare a tool with the original on synthetic inputs: check.py NAME BINARY.

Where bubblewrap works, both run with only their temporary folder writable and no network.
"""
import json, os, subprocess, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))
FILES = {
    'plain.txt': b'one two\nthree\n\nfour  five\tsix\n', 'empty.txt': b'', 'no_newline.txt': b'a b\nlast line',
    'only_newlines.txt': b'\n\n\n', 'long.txt': b'x' * 200_000 + b'\nend\n',
    'fields.txt': b'a:b:c\nno fields\n::\nx:y\n', 'repeat.txt': b'a\na\nb\na\n',
    'many.txt': b''.join(b'line %d\n' % i for i in range(50_000)),
    'log.jsonl': b'\n'.join([
        json.dumps({'message': {'content': [{'type': 'tool_use', 'name': 'Bash'}, {'type': 'text', 'text': 'tool_use'}]}}).encode(),
        json.dumps({'message': {'content': 'plain text'}}).encode(), b'{broken', b'[]', b'', b'{"message":null}',
        json.dumps({'message': {'content': [{'type': 'tool_use', 'name': 'Read'}, {'type': 'tool_use', 'name': 'Bash'}]}}).encode()]) + b'\n',
}
TEXT = [f for f in FILES if f.endswith('.txt')]
CASES = {
    'wc': [[flag, f] for flag in ('-l', '-w', '-c') for f in TEXT],
    'head': [['-n', n, f] for n in ('0', '1', '3') for f in TEXT],
    'tail': [['-n', n, f] for n in ('0', '1', '3') for f in TEXT],
    'cut': [['-d:', '-f' + n, f] for n in ('1', '2', '1,3') for f in TEXT],
    'uniq': [a + [f] for a in ([], ['-c'], ['-d']) for f in TEXT],
    'sort': [a + [f] for a in ([], ['-r'], ['-u']) for f in TEXT],
    'grep': [a + ['-F', 'a', f] for a in ([], ['-c'], ['-v'], ['-n']) for f in TEXT],
    'logs': [['log.jsonl'], ['log.jsonl', 'log.jsonl'], ['empty.txt']],
}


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


def run(command, cwd):
    start = time.perf_counter()
    try:
        done = subprocess.run(command, cwd=cwd, capture_output=True, timeout=10, env={**os.environ, 'LC_ALL': 'C'})
    except subprocess.TimeoutExpired:
        return 'timeout', b'', 10.0
    return done.returncode, done.stdout, time.perf_counter() - start


def main():
    name, mine = sys.argv[1], os.path.abspath(sys.argv[2])
    if name not in CASES:
        sys.exit(f'No cases for {name} yet. Add them to CASES in check.py.')
    if not os.path.exists(mine):
        sys.exit(f'{mine} is missing. Run ./dev build {name} first.')
    original = [sys.executable, '-I', f'{HERE}/oracles/logs.py'] if name == 'logs' else [f'/usr/bin/{name}']
    failed = 0
    with tempfile.TemporaryDirectory() as folder:
        box = sandbox(folder)
        if name in RISKY and not box:
            sys.exit(f'{name} is only checked inside bubblewrap, which does not work here.')
        for file, data in FILES.items():
            with open(os.path.join(folder, file), 'wb') as handle:
                handle.write(data)
        for args in CASES[name]:
            want, got = run(box + original + args, folder), run(box + [mine] + args, folder)
            if want[:2] != got[:2]:
                failed += 1
                if failed <= 5:
                    print(f'FAIL {name} {" ".join(args)}\n  want exit {want[0]} {want[1][:80]!r}\n  got  exit {got[0]} {got[1][:80]!r}')
    print(f'{len(CASES[name]) - failed} of {len(CASES[name])} match')
    sys.exit(failed > 0)


main()
