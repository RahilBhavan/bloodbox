"""Random command lines for the checks of git. What the rebuild is known to refuse is left out."""
WHEN = ['default', 'iso', 'iso-strict', 'rfc', 'short', 'raw', 'unix', 'relative', 'iso8601']
PRETTY = ['oneline', 'short', 'medium', 'full', 'fuller', 'reference', 'raw']
PIECES = ['%H', '%h', '%T', '%t', '%P', '%p', '%an', '%ae', '%al', '%aN', '%aE', '%ad', '%aD', '%ai', '%aI', '%at', '%as', '%ar', '%cn', '%ce', '%cd', '%ci', '%ct', '%s', '%b', '%B', '%f', '%n', '%%',
          '%x41', '%d', '%D', '%m', '%e', '%+b', '%-b', '% s', '%+s', '%z', '%', '%x', '%xg1', '%a', '%aq', '%Cred', '%Creset', '%C(auto)', '%C(bold red)', '%+d', '%-d']


def name(rng, info):
    commits, refs = info['commits'], info['refs']
    kind = rng.random()
    if kind < 0.35 or not commits:
        base = rng.choice(['HEAD', 'main', '@'] + [r.split('/', 2)[-1] for r in refs] + refs)
    elif kind < 0.75:
        base = rng.choice(commits)
        base = base[:rng.choice([40, 40, 7, 10, 5])]
    else:
        base = 'HEAD'
    for _ in range(rng.choice([0, 0, 0, 1, 1, 2])):
        base += rng.choice(['^', '~', '^0', '~2', '~3', '^2', '^{}', '^{commit}', '^1'])
    return base


def path(rng, info):
    p = rng.choice(info['paths'] or ['a'])
    while '/' in p and rng.random() < 0.5:
        p = p.rsplit('/', 1)[0]
    return p.replace('*', 'x').replace('[', 'x') + (rng.choice(['', '', '/']) if '/' in p else '')


def revisions(rng, info):
    out = []
    for _ in range(rng.choice([0, 1, 1, 1, 2, 3])):
        a, b = name(rng, info), name(rng, info)
        out.append(rng.choice([a, a, a, a, '^' + a, a + '..' + b, a + '..', '..' + b, a + '...' + b, a + '^!', a + '^@', a + '^-', '--all', '--branches', '--tags', '--remotes', '--not']))
    return out


def walk(rng, info, log):
    out = []
    for _ in range(rng.choice([0, 1, 1, 2, 3])):
        n = rng.randrange(1, 12)
        out.append(rng.choice([f'-{n}', f'-n{n}', f'--max-count={n}', f'--skip={n}', '--first-parent', '--merges', '--no-merges', '--reverse', '--topo-order', '--date-order', '--parents', '--left-right', '--abbrev-commit', '--abbrev=9',
                               '--min-parents=1', '--max-parents=0', '--no-walk', f'--since={1500000000 + rng.randrange(150000000)}', f'--until={1500000000 + rng.randrange(150000000)}', '--full-history']))
    style = rng.random()
    if style < (0.8 if log else 0.3):
        text = ''.join(rng.choice(PIECES + [' ', '|', 'x']) for _ in range(rng.randint(0, 6)))
        out.append(rng.choice(['--oneline', '--pretty', '--pretty=' + rng.choice(PRETTY), '--format=' + rng.choice(PRETTY), '--pretty=' + rng.choice(PRETTY), '--format=' + text, '--pretty=format:' + text, '--pretty=tformat:' + text]))
    if log and rng.random() < 0.4:
        out.append('--date=' + rng.choice(WHEN))
    if log and rng.random() < 0.4:
        out.append(rng.choice(['--decorate', '--decorate=full', '--no-decorate', '--decorate=short']))
    if not log:
        out += rng.choice([[], [], [], ['--count'], ['--timestamp'], ['--count', '--left-right'], ['--quiet']])
    out += revisions(rng, info) if log else revisions(rng, info) or ['HEAD']
    rng.shuffle(out)
    if not log and not any(x[0] != '-' for x in out):
        out.append('HEAD')
    if rng.random() < 0.25:
        out = [x for x in out if x not in ('--parents', '--no-walk')]
        out += rng.choice([['--'], ['--'], []]) + [path(rng, info) for _ in range(rng.choice([1, 1, 2]))]
    if '--not' in out or any('..' in x or x.startswith('^') or x.endswith(('^!', '^-')) for x in out):
        out = [x for x in out if x != '--no-walk']
    return out


def command(rng, kind, info):
    """A command line and its standard input."""
    if kind in ('log', 'rev-list'):
        return [kind] + walk(rng, info, kind == 'log'), b''
    if kind == 'merge-base':
        return [kind] + rng.choice([[], ['-a'], ['--is-ancestor'], ['--independent']]) + [name(rng, info) for _ in range(rng.choice([2, 2, 2, 3]))], b''
    if kind == 'rev-parse':
        flags = ['--verify', '-q', '--short', '--short=5', '--symbolic', '--abbrev-ref', '--symbolic-full-name', '--not', '--all', '--branches', '--tags', '--remotes']
        extra = [name(rng, info) + ':' + path(rng, info), ':' + path(rng, info), path(rng, info), 'HEAD^{tree}', name(rng, info) + '^{tree}', '@{%d}' % rng.randrange(9), 'HEAD@{%d}' % rng.randrange(9), '@{-1}', '@{u}', 'main@{upstream}']
        return [kind] + [rng.choice(flags) for _ in range(rng.choice([0, 0, 1, 2]))] + (revisions(rng, info) or rng.sample(extra, 2)), b''
    if kind == 'cat-file':
        what = rng.choice([name(rng, info), name(rng, info) + ':' + path(rng, info), name(rng, info) + '^{tree}', ':' + path(rng, info)])
        if rng.random() < 0.3:
            lines = ''.join(rng.choice([name(rng, info), name(rng, info) + ':' + path(rng, info), 'nope', '', name(rng, info) + '^{tree}']) + '\n' for _ in range(rng.randrange(6)))
            return [kind, rng.choice(['--batch', '--batch-check', '--batch-check=%(objectname) %(rest)', '--batch=%(objecttype)%(objectsize)'])] + rng.choice([[], [], [], ['--batch-all-objects']]), lines.encode('utf8', 'surrogateescape')
        return [kind, rng.choice(['-t', '-s', '-e', '-p', '-p', 'blob', 'commit', 'tree', 'tag']), what], b''
    if kind == 'ls-tree':
        return [kind] + rng.choices(['-r', '-t', '-d', '-l', '-z', '--name-only', '--abbrev', '--full-name', '--full-tree', '--object-only'], k=rng.choice([0, 1, 1, 2, 3])) + [name(rng, info)] + [path(rng, info) for _ in range(rng.choice([0, 0, 1, 2]))], b''
    if kind == 'ls-files':
        return [kind] + rng.choices(['-s', '-z', '-c', '-u', '-t', '--full-name', '--abbrev'], k=rng.choice([0, 1, 1, 2])) + [path(rng, info) for _ in range(rng.choice([0, 0, 1, 2]))], b''
    if kind == 'show-ref':
        return [kind] + rng.choices(['--head', '-d', '-s', '--tags', '--heads', '--branches', '--abbrev', '--hash=6', '-q'], k=rng.choice([0, 1, 1, 2, 3])) + rng.choice([[], [], ['main'], ['v1', 'topic'], ['HEAD'], ['x']]), b''
    if kind == 'status':
        return [kind] + rng.choices(['-s', '-sb', '-b', '--porcelain', '-z', '-uno', '-uall', '--no-renames', '-u', '--long'], k=rng.choice([0, 0, 1, 1, 2, 3])) + [path(rng, info).rstrip('/') for _ in range(rng.choice([0, 0, 0, 1, 2]))], b''
    if kind == 'diff':
        out = [rng.choice(['--name-only', '--name-status', '--name-status', '--raw', '--raw', '--quiet'])] + rng.choices(['-z', '--cached', '--no-renames', '--exit-code', '--abbrev=10', '--no-abbrev', '--diff-filter=AD', '--diff-filter=r', '-M'], k=rng.choice([0, 0, 1, 1, 2]))
        a, b = name(rng, info), name(rng, info)
        what = rng.choice([[], [], [a], ['HEAD'], [a, b], [a, b], [a + '..' + b], [a + '...' + b]])
        if len(what) == 2 or what and '..' in what[0]:
            out = [x for x in out if x != '--cached']
        elif what and info['conflict'] and '--cached' not in out:
            what = []
        return [kind] + out + what + rng.choice([[], [], [], ['--', path(rng, info)]]), b''
    if kind in ('branch', 'tag'):
        return [kind] + rng.choice([[], ['-a'], ['-r'], ['--show-current'], ['-l', 'f*'], ['--list', '*a*', 'v[0-2]'], ['-a', '--list', '*/*']] if kind == 'branch' else [[], ['-l'], ['-l', 'v1*'], ['-l', 'v?', 'x']]), b''
    if kind == 'config':
        return [kind] + rng.choice([['--list'], ['-l', '-z'], ['--get', 'core.bare'], ['Core.Bare'], ['remote.origin.url'], ['--get-all', 'remote.origin.fetch'], ['no.such'], ['nodot'], ['x.'], ['branch.main.merge']]), b''
    raise ValueError(kind)
