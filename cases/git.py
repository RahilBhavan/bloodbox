"""Cases for git: local commands that only read. Each scenario makes a synthetic repository of its own and runs several commands in it."""
import os, random, shlex, stat, subprocess, sys, zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import git_repo, git_words

BENCH = [['-C', '{history}', *line.split()] for line in ('log', 'log --oneline -- src/lib', 'rev-list --count HEAD', 'merge-base HEAD HEAD~1', 'cat-file --batch-all-objects --batch-check', 'show-ref')] + [
    ['-C', '{files}', *line.split()] for line in ('status', 'diff --name-only', 'ls-files -s', 'ls-tree -r HEAD', 'rev-parse HEAD')]
CHECKS = []   # the inputs of the other tools are no repositories
# `@folder` says where to run a command, and `<<` what its standard input is.
LINES = [
    'rev-parse HEAD', 'rev-parse main side', 'rev-parse HEAD~1 HEAD^ HEAD^0 HEAD^{tree} HEAD^{commit} HEAD^{} HEAD^{object}', 'rev-parse HEAD^2 HEAD^1 HEAD^2~1', 'rev-parse HEAD^3',
    'rev-parse HEAD^{blob}', 'rev-parse HEAD^{foo}', 'rev-parse v1 v2 v2^{} v2^{tag} v2^{commit} v1^{tree}', 'rev-parse v1^{tag}', 'rev-parse nope', 'rev-parse --verify nope',
    'rev-parse -q --verify nope', 'rev-parse --verify HEAD', 'rev-parse --verify HEAD main', 'rev-parse --verify', 'rev-parse --short HEAD', 'rev-parse --short=4 HEAD',
    'rev-parse --short=12 HEAD main', 'rev-parse --short', 'rev-parse --abbrev-ref HEAD', 'rev-parse --abbrev-ref main side v1 v2', 'rev-parse --abbrev-ref HEAD~1',
    'rev-parse --abbrev-ref HEAD~1 main', 'rev-parse --symbolic-full-name HEAD main v1 HEAD~1 side', 'rev-parse --symbolic HEAD main ^side HEAD~1', 'rev-parse --symbolic --all',
    'rev-parse --symbolic --branches --tags', 'rev-parse --symbolic-full-name --all', 'rev-parse --abbrev-ref --all', 'rev-parse --all', 'rev-parse --branches --tags --remotes',
    'rev-parse --not main side ^v1', 'rev-parse main..side', 'rev-parse side..main', 'rev-parse ..side', 'rev-parse side..', 'rev-parse ..', 'rev-parse ...', 'rev-parse HEAD^@', 'rev-parse HEAD^!',
    'rev-parse HEAD^-', 'rev-parse HEAD^-2', 'rev-parse HEAD^-3', 'rev-parse HEAD^-1', 'rev-parse HEAD~1^@', 'rev-parse --git-dir', 'rev-parse --absolute-git-dir', 'rev-parse --git-common-dir',
    'rev-parse --git-path objects/x', 'rev-parse --git-path index', 'rev-parse --git-path refs/heads/x', 'rev-parse --show-toplevel --show-prefix --show-cdup',
    'rev-parse --is-inside-work-tree --is-inside-git-dir --is-bare-repository', 'rev-parse --show-object-format --show-ref-format', 'rev-parse HEAD:a HEAD:d HEAD:d/f HEAD:', 'rev-parse HEAD:./a',
    'rev-parse HEAD:nope', 'rev-parse HEAD:d/nope', 'rev-parse HEAD:u', 'rev-parse nope:a', 'rev-parse :a :0:a :d/f', 'rev-parse :1:a', 'rev-parse :zz', 'rev-parse :u', 'rev-parse a', 'rev-parse a n',
    'rev-parse a HEAD', 'rev-parse a nope', 'rev-parse HEAD a -- foo', 'rev-parse -- foo HEAD', 'rev-parse --foo -x HEAD', 'rev-parse @ @{0} HEAD@{0} HEAD@{1} main@{0}', 'rev-parse HEAD@{99}',
    'rev-parse main@{99}', 'rev-parse @{99}', 'rev-parse @{-1}', 'rev-parse @{-9}', 'rev-parse --abbrev-ref @{-1}', 'rev-parse @{u}', 'rev-parse main@{upstream}', 'rev-parse side@{u}',
    'rev-parse HEAD@{u}', 'rev-parse nope@{u}', 'rev-parse refs/heads/main heads/main tags/v1 refs/tags/v2', 'rev-parse 0123456789012345678901234567890123456789',
    'rev-parse 0123456789012345678901234567890123456789^{commit}', 'rev-parse 012', 'rev-parse 0123', 'rev-parse --verify --short nope', 'rev-parse --verify HEAD..main', 'rev-parse ""',
    'rev-parse HEAD^^ HEAD~~ HEAD~0 HEAD~1^0~0', 'rev-parse HEAD~100', '@d rev-parse --git-dir --show-prefix --show-cdup --show-toplevel --git-common-dir --absolute-git-dir',
    '@d rev-parse --git-path index --git-path objects', '@d rev-parse HEAD:./f HEAD:d/f HEAD:../a', '@d rev-parse HEAD:f', '@d rev-parse :f', '@d rev-parse :./f', '@d rev-parse HEAD:../../a',
    '@d rev-parse f', '@.git rev-parse --git-dir --is-inside-git-dir --is-inside-work-tree --is-bare-repository --show-prefix --show-cdup', '@.git rev-parse --show-toplevel',
    '@.git/refs rev-parse --git-dir --is-inside-git-dir', '@.. rev-parse HEAD', 'show-ref', 'show-ref -d', 'show-ref --head', 'show-ref --head -d --abbrev', 'show-ref --head main', 'show-ref -s',
    'show-ref --hash=8', 'show-ref --abbrev=6', 'show-ref main', 'show-ref v1 v2', 'show-ref ain', 'show-ref heads/main', 'show-ref --tags', 'show-ref --heads', 'show-ref --branches --tags main',
    'show-ref nope', 'show-ref -q main', 'show-ref --verify refs/heads/main', 'show-ref --verify main', 'show-ref --verify HEAD', 'show-ref --verify -q main', 'show-ref --verify -q refs/heads/main',
    'show-ref --verify', 'show-ref --verify -d refs/tags/v2', 'show-ref --verify -s refs/tags/v2 refs/heads/main', 'show-ref --exists refs/heads/main', 'show-ref --exists refs/heads/nope',
    'show-ref --exists', 'symbolic-ref HEAD', 'symbolic-ref --short HEAD', 'symbolic-ref -q HEAD', 'symbolic-ref refs/heads/main', 'symbolic-ref -q refs/heads/main', 'symbolic-ref nope',
    'symbolic-ref --no-recurse HEAD', 'cat-file -t HEAD', 'cat-file -t HEAD:a', 'cat-file -t v2', 'cat-file -t v1', 'cat-file -t HEAD^{tree}', 'cat-file -s HEAD', 'cat-file -s HEAD:a',
    'cat-file -s HEAD:d', 'cat-file -e HEAD', 'cat-file -e nope', 'cat-file -e 0123456789012345678901234567890123456789', 'cat-file -t 0123456789012345678901234567890123456789',
    'cat-file -s 0123456789012345678901234567890123456789', 'cat-file -p 0123456789012345678901234567890123456789', 'cat-file blob 0123456789012345678901234567890123456789', 'cat-file -p HEAD',
    'cat-file -p HEAD^{tree}', 'cat-file -p HEAD:a', 'cat-file -p HEAD:d', 'cat-file -p v2', 'cat-file -p v1', 'cat-file commit HEAD', 'cat-file commit v2', 'cat-file tree HEAD', 'cat-file tree v2',
    'cat-file tag v2', 'cat-file tag v1', 'cat-file blob HEAD:a', 'cat-file blob HEAD', 'cat-file foo HEAD', 'cat-file -p nope', 'cat-file -t nope', 'cat-file -p HEAD:nope', 'cat-file -t -s HEAD',
    'cat-file --batch << HEAD\\nmain:a\\nnope\\nv2\\n\\nHEAD:nope\\n', 'cat-file --batch-check << HEAD\\nmain:a\\nnope\\nv2\\nHEAD^{tree}',
    'cat-file --batch-check << HEAD:sub\\n:sub\\nHEAD:sub x y\\nmain^:sub\\n77de68daecd823babbb58edb1c8e14d7106e83bb\\nHEAD:sub/', 'cat-file --batch-check=%(objectname)|%(rest) << HEAD:sub x y',
    'cat-file --batch-check=%(objectname)-%(objecttype)%%%(objectsize)|%(rest)|x << HEAD foo bar\\nHEAD:a   x\\n\\n x\\n', 'cat-file --batch=%(objecttype) << HEAD:a\\nHEAD:d\\n',
    'cat-file --batch-check=%(objectmode) << HEAD:a\\nHEAD:d\\nHEAD\\n:a', 'cat-file --batch-check --batch-all-objects', 'cat-file --batch --batch-all-objects',
    'cat-file --batch-check -z << HEAD\\x00main:a\\x00nope\\nv2\\x00', 'cat-file --batch -Z << HEAD\\x00main:a\\x00nope\\nv2\\x00', 'ls-tree HEAD', 'ls-tree -r HEAD', 'ls-tree -t HEAD',
    'ls-tree -r -t HEAD', 'ls-tree -d HEAD', 'ls-tree -d -r HEAD', 'ls-tree -l HEAD', 'ls-tree -r -l HEAD', 'ls-tree -z HEAD', 'ls-tree --name-only -r HEAD', 'ls-tree --object-only HEAD',
    'ls-tree --abbrev HEAD', 'ls-tree --abbrev=5 -l HEAD', 'ls-tree HEAD d', 'ls-tree HEAD d/', 'ls-tree HEAD d/f', 'ls-tree -t HEAD d/f', 'ls-tree -t HEAD d/', 'ls-tree -d HEAD d',
    'ls-tree -d HEAD d/', 'ls-tree -r HEAD d', 'ls-tree -r HEAD d a', 'ls-tree HEAD a d/f nope', 'ls-tree HEAD nope', 'ls-tree nope', 'ls-tree HEAD:a', 'ls-tree HEAD:d', 'ls-tree v2',
    'ls-tree HEAD:d f', '@d ls-tree HEAD', '@d ls-tree --full-name HEAD', '@d ls-tree --full-tree HEAD', '@d ls-tree HEAD f', '@d ls-tree HEAD ../a', '@d ls-tree HEAD ..', '@d ls-tree HEAD ../',
    '@d ls-tree HEAD ../../x', '@d ls-tree -r HEAD ../', '@d ls-tree HEAD .', 'ls-tree HEAD .', 'ls-tree HEAD ./', 'ls-files', 'ls-files -s', 'ls-files -z', 'ls-files -t', 'ls-files -u', 'ls-files d',
    'ls-files d/', 'ls-files d/f a', 'ls-files nope', 'ls-files --error-unmatch nope', 'ls-files --error-unmatch a nope', 'ls-files --abbrev -s', '@d ls-files', '@d ls-files ..', '@d ls-files ../a',
    '@d ls-files --full-name', '@d ls-files -s', 'hash-object a', 'hash-object a n d/f', 'hash-object nope', 'hash-object d', 'hash-object --stdin << hello\\n', 'hash-object --stdin a << hello\\n',
    'hash-object --stdin-paths << a\\nn\\n', 'hash-object -t foo a', 'log', 'log --oneline', 'log --oneline --decorate --all', 'log --pretty=fuller --date=iso', 'log --pretty=raw --all',
    'log --format=%H%n%an%n%aN%n%ad%n%s%n%b%n%d', 'log --format=%aE|%cE|%cN|%aL', 'log --format=%x00%x41%xzz%%%q%+q%-s%+b%', 'log --format=nope', 'log --format=', 'log --pretty=format:%h',
    'log --pretty=tformat:%h', 'log --reverse --oneline -2', 'log --oneline --skip=1 -n 1', 'log --oneline main..side', 'log --oneline side..main --', 'log --oneline main...side --left-right',
    'log --oneline ^side main', 'log --oneline --merges', 'log --oneline --no-merges --first-parent', 'log --oneline -- a', 'log --oneline -- d', 'log --oneline a d/g', 'log --oneline -- nope',
    'log --oneline nope', 'log --oneline v2 --not v1', 'log --oneline tree', 'log --since=1700004000 --oneline', 'log -0', 'log -n', 'log --parents --oneline', 'log --full-history --oneline -- d',
    'log --date=unix --format=%ad%cd', 'log --date=foo', 'log HEAD:a', 'log HEAD:nope', 'log v2^{tree}', 'log --no-walk --oneline v1 main side', '@d log --oneline -- f', '@d log --oneline .',
    '@d log --oneline ../a', 'rev-list HEAD', 'rev-list --all', 'rev-list --count --all', 'rev-list --parents HEAD', 'rev-list --timestamp -2 HEAD', 'rev-list --count --left-right main...side',
    'rev-list --topo-order --all --reverse', 'rev-list --max-parents=0 HEAD', 'rev-list --format=%s HEAD', 'rev-list --pretty=oneline --abbrev-commit HEAD', 'rev-list nope', 'rev-list HEAD -- d/f',
    'status', 'status -s', 'status -sb', 'status --short --branch --porcelain', 'status --porcelain=v1 -z', 'status -uno', 'status -uall', 'status -s -unormal .', 'status -s d', 'status -s d new',
    'status -s nope', '@d status', '@d status -s', '@new status -s', '@new status', 'diff --name-only', 'diff --name-status', 'diff --raw', 'diff --quiet', 'diff --exit-code --name-only',
    'diff --cached --name-status', 'diff --staged --raw --abbrev=12', 'diff --cached --name-status --no-renames', 'diff --name-status HEAD', 'diff --name-status v1 main',
    'diff --name-status v1..main', 'diff --name-status main...side', 'diff --raw -z v1 main', 'diff --name-only v1 main -- d', 'diff --name-only v1 main -- nope',
    'diff --name-only --diff-filter=A v1 main', 'diff --name-only --diff-filter=dr v1 main', 'diff --name-only nope', '@d diff --name-only', 'branch', 'branch -a', 'branch -r',
    'branch --show-current', 'branch --list f*', 'tag', 'tag -l', 'tag -l v*', 'config --list', 'config -l -z', 'config core.bare', 'config --get remote.origin.url',
    'config --get-all remote.origin.fetch', 'config mixed.Case.key', 'config mixed.case.key', 'config --get-all MIXED.Case.KEY', 'config mixed.Case.alone', 'config old.style.k', 'config old.STYLE.k',
    'config no.such', 'config nodot', '-C d rev-parse --show-prefix', '-C nope rev-parse HEAD', '-C d -C .. rev-parse --show-prefix', '-C d status -s', '--git-dir=.git rev-parse HEAD',
    '--git-dir=nope rev-parse HEAD', '--no-pager log --oneline -1', '-P branch',
]
# These run in every kind of repository.
PLACES = [
    'rev-parse HEAD', 'rev-parse --git-dir --is-inside-git-dir --is-inside-work-tree --is-bare-repository', 'rev-parse --show-toplevel', 'rev-parse --show-prefix --show-cdup',
    'rev-parse --git-common-dir', 'rev-parse --git-path index --git-path HEAD --git-path refs/heads/main --git-path objects', 'rev-parse --absolute-git-dir', 'rev-parse --abbrev-ref HEAD',
    'rev-parse @{u}', 'rev-parse @{-1}', 'rev-parse HEAD@{1}', 'rev-parse --all', 'rev-parse HEAD:d/f :d/f', 'status', 'status -s', 'status -sb', 'diff --name-status', 'diff --cached --name-status',
    'diff --name-status HEAD', 'diff --name-status v1 HEAD', 'log --oneline', 'log --oneline --decorate --all', 'log -1', 'log -- a', 'rev-list --count HEAD', 'rev-list --all',
    'rev-list --all --not HEAD', 'rev-parse stash refs/bisect/bad', 'merge-base HEAD main', 'show-ref', 'show-ref --head', 'symbolic-ref HEAD', 'branch', 'branch -a', 'branch --show-current', 'tag',
    'ls-files', 'ls-files -s', 'ls-tree HEAD', 'ls-tree -r HEAD d', 'cat-file -p HEAD', 'cat-file --batch-all-objects --batch-check', 'config --list', 'config core.bare',
    '--git-dir=.git rev-parse HEAD', '--git-dir=. rev-parse HEAD --is-bare-repository', 'hash-object HEAD',
]
REFUSED = [
    'rev-parse HEAD^{/foo}', 'log --graph', 'log -p', 'log --stat', 'log --until=2023-11-14 --oneline', 'log --oneline --foo', 'log -x', 'log --author=Ann', 'rev-list --objects HEAD',
    'rev-list --stdin', 'status --porcelain=v2', 'status --ignored', 'status --foo', 'diff --cached -M100% --name-status', 'diff --name-only --foo', 'diff --name-only HEAD:a HEAD:n',
    '@d diff --name-only --relative', 'diff', 'diff HEAD', 'branch -v', 'branch new', 'branch -d side', 'tag -n', 'tag new', 'tag -d v1', 'config a.b c', 'config', 'config --unset core.bare',
    '--git-dir', '--foo', 'nope', 'add a', 'commit -m x', 'checkout side', 'reset --hard', 'push', 'fetch', 'clone x y', 'init', 'gc', 'stash', 'rebase', 'merge side', 'rm a', '--help', '-h', 'help',
]

def run(command, folder, args, data=b''):
    # Settings of whoever runs this must not matter.
    env = {'PATH': os.environ['PATH'], 'HOME': '/nonexistent', 'GIT_CONFIG_NOSYSTEM': '1', 'GIT_PAGER': 'cat', 'LC_ALL': 'C', 'TZ': 'UTC'}
    if len(command) > 1:   # the sandbox ends with the folder that it starts in
        command = command[:-2] + [folder] + command[-1:]
    done = subprocess.run(command + args, cwd=folder, input=data, capture_output=True, env=env, timeout=20)
    return done.returncode, done.stdout, done.stderr


def report(folder, results):
    """Exit codes, output and errors of several commands. The name of the folder is different each time."""
    text = b'\n'.join(b'%r %r\n%b%b' % (args, code, out, err) for args, (code, out, err) in results)
    return 0, text.replace(folder.encode(), b'/folder'), b''


def scenario(about):
    def named(play):
        play.about = about
        return play
    return named


def split(line):
    """The folder, the arguments and the input of a line."""
    line, _, data = line.partition(' << ')
    where = ''
    if line.startswith('@'):
        where, _, line = line[1:].partition(' ')
    return where, shlex.split(line), data.encode().decode('unicode_escape').encode('latin-1')


@scenario('damaged objects')
def damage(command, folder):
    """Nothing wrong may be printed as if it were right. What the original says about each case is its own business."""
    if command[-1].startswith('/usr/bin/'):
        return 0, b'', b''
    wrong = b''
    for packed in (0, 1):
        good, bad = (os.path.join(folder, f'{name}{packed}') for name in ('good', 'bad'))
        for place in (good, bad):
            m = git_repo.sample(random.Random(5), packed)
            if place == bad:
                damaged(m)
            git_repo.write(m, place)
        for line in PLACES:
            want, got = (run(command, place, shlex.split(line)) for place in (good, bad))
            if got[0] == 0 and got[1] != want[1].replace(good.encode(), bad.encode()):
                wrong += b'%r printed %r\n' % (line, got[1])
    return 0, wrong, b''


def fixed(lines, packed, place=None):
    @scenario(f'{lines[0]!r} and {len(lines) - 1} more, {"packed" if packed else "loose"}{", " + place.__name__ if place else ""}')
    def play(command, folder):
        m = git_repo.sample(random.Random(5), packed)
        if place:
            place(m)
        git_repo.write(m, folder)
        results = []
        for line in lines:
            where, args, data = split(line)
            results.append((line, run(command, os.path.join(folder, where), args, data)))
        return report(folder, results)
    return play


def bare(m):
    m.files = {name.removeprefix('.git/'): data for name, data in m.files.items() if name != '.git/index'}
    m.files['config'] = b'[core]\n\trepositoryformatversion = 0\n\tbare = true\n'
    m.disk = {}


def empty(m):
    m.files = {'.git/HEAD': b'ref: refs/heads/main\n', '.git/config': m.files['.git/config'], '.git/refs/heads/.keep': None}


def detached(m):
    m.files['.git/HEAD'] = m.made[2][0].encode() + b'\n'


def worktree(m):
    """Another folder with the files of the branch `side`."""
    m.files['.git/worktrees/wt/HEAD'] = b'ref: refs/heads/side\n'
    m.files['.git/worktrees/wt/commondir'] = b'../..\n'
    m.files['.git/worktrees/wt/gitdir'] = b'../../../wt/.git\n'
    m.files['wt/.git'] = b'gitdir: ../.git/worktrees/wt\n'
    m.files['.git/worktrees/wt/index'] = m.files['.git/index']
    # A third one is on a commit that nothing else leads to. Each has references of its own.
    who = b'Ann <ann@example.org> 1700050000 +0000'
    alone, own, kept = (m.commit(m.tree({}), m.made[1], who, who, text) for text in (b'Alone\n', b'Own\n', b'Kept\n'))
    for name in (alone, own, kept, m.tree({})):
        kind, data = m.objects[name]
        m.files[f'.git/objects/{name[:2]}/{name[2:]}'] = zlib.compress(b'%s %d\0' % (kind.encode(), len(data)) + data)
    m.files['.git/worktrees/apart/HEAD'] = alone.encode() + b'\n'
    m.files['.git/worktrees/apart/commondir'] = b'../..\n'
    m.files['.git/worktrees/apart/gitdir'] = b'../../../apart/.git\n'
    m.files['.git/worktrees/wt/refs/bisect/bad'] = own.encode() + b'\n'
    m.files['.git/worktrees/wt/refs/worktree/x'] = m.made[0][0].encode() + b'\n'
    m.files['.git/refs/bisect/good'] = own.encode() + b'\n'
    m.files['.git/refs/stash'] = kept.encode() + b'\n'


def none(m):
    m.files = {}


def damaged(m):
    """Some objects end early or have a wrong byte."""
    for k, name in enumerate(sorted(n for n in m.files if '/objects/' in n)):
        data = m.files[name]
        if k % 3 == 0:
            m.files[name] = data[:len(data) // 2]
        elif k % 3 == 1:
            m.files[name] = data[:-6] + bytes([data[-6] ^ 1]) + data[-5:]


@scenario('600 files, some of them changed')
def many(command, folder):
    m = git_repo.wide(random.Random(5), 600)
    names = sorted(m.disk)
    for k, name in enumerate(names):
        mode, data = m.disk[name]
        if k % 40 == 3:
            m.disk[name] = (mode, data + b'more\n')
        elif k % 90 == 7:
            m.disk[name] = (0o100755, data)
        elif k % 90 == 8:
            del m.disk[name]
    git_repo.write(m, folder)
    results = []
    for step in range(3):
        for line in ('status -s', 'diff --name-status', 'diff --raw HEAD', 'status', 'ls-files -s'):
            results.append((line, run(command, folder, line.split())))
        # The same length and time as before, a folder that became a link, and a file that became a folder.
        if step == 0:
            target = os.path.join(os.fsencode(folder), names[100])
            times, data = os.stat(target), open(target, 'rb').read()
            open(target, 'wb').write(data[::-1])
            os.utime(target, ns=(times.st_atime_ns, times.st_mtime_ns))
        elif step == 1:
            top = next(name.split(b'/')[0] for name in names if b'/' in name)
            place = os.path.join(os.fsencode(folder), top)
            os.rename(place, place + b'.moved')
            os.symlink(top + b'.moved', place)
            os.remove(os.path.join(os.fsencode(folder), next(name for name in names if b'/' not in name)))
    return report(folder, results)


def drawn(seed, count, kinds):
    """Random commands in a random repository."""
    @scenario(f'random {"/".join(kinds)} {seed}')
    def play(command, folder):
        rng = random.Random(seed)
        m = git_repo.history(rng, rng.choice([1, 3, 12, 40, 90]), linear=rng.random() < 0.2, skew=rng.random() < 0.3)
        git_repo.write(m, folder)
        info = {'refs': sorted(m.refs), 'commits': [c[0] for c in m.made], 'paths': git_repo.tree_paths(m.made[-1][1]), 'conflict': m.conflict}
        results = []
        for _ in range(count):
            args, data = git_words.command(rng, rng.choice(kinds), info)
            results.append((args, run(command, folder, args, data)))
        return report(folder, results)
    return play


def look(folder):
    """Everything in a folder, to see whether something changed."""
    found = []
    for top, folders, names in os.walk(folder):
        for name in folders + names:
            path = os.path.join(top, name)
            s = os.lstat(path)
            found.append((path, s.st_mode, s.st_mtime_ns, open(path, 'rb').read() if stat.S_ISREG(s.st_mode) else b''))
    return sorted(found)


@scenario('what the rebuild refuses, and leaves alone')
def refuses(command, folder):
    if command[-1].startswith('/usr/bin/'):
        return 0, b'', b''   # the original does all of this
    git_repo.write(git_repo.sample(random.Random(5), 0.5), folder)
    before, wrong = look(folder), b''
    for line in REFUSED:
        code, out, err = run(command, folder, shlex.split(line))
        if code == 0 or not err or out or look(folder) != before:
            wrong += b'%r %r %r %r\n' % (line, code, out, err)
    return 0, wrong, b''


def groups(lines, size):
    return [lines[k:k + size] for k in range(0, len(lines), size)]


SCENARIOS = [refuses, damage, many]
for packed in (0, 1):
    SCENARIOS += [fixed(part, packed) for part in groups(LINES, 30)]
for place in (bare, empty, detached, worktree, none):
    SCENARIOS += [fixed(part, 1, place) for part in groups([line for line in PLACES if place is not none or not line.startswith('diff')], 40)]
SCENARIOS += [fixed(part, 0, worktree) for part in groups(['@wt ' + line for line in PLACES if line[0] != '@'], 40)]
SCENARIOS += [fixed(part, 0, bare) for part in groups(['@refs ' + line for line in PLACES if line[0] != '@'], 40)]
KINDS = [['log'], ['rev-list'], ['status', 'ls-files'], ['diff'], ['rev-parse', 'merge-base'], ['cat-file', 'ls-tree', 'show-ref', 'branch', 'tag', 'config']]
SCENARIOS += [drawn(seed, 25, KINDS[seed % len(KINDS)]) for seed in range(90)]
