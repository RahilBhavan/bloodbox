"""Makes synthetic git repositories without git: every object, pack, index and reference is written here."""
import hashlib, os, struct, zlib

KINDS = {'commit': 1, 'tree': 2, 'blob': 3, 'tag': 4}
PEOPLE = [b'Ann Example <ann@example.org>', b'Bob <bob@example.org>', 'Zoë Ünal <zoe@example.org>'.encode(), b'c.d. <>', b'Eve  X <eve+x@example.com>']
ZONES = [b'+0000', b'+0100', b'-0500', b'+0530', b'-0330', b'+1300']
NAMES = [b'a', b'b.txt', b'README', b'sp ace', b'main.c', b'x-y_z', 'naïve'.encode(), b'quo"te', b'tab\there', b'back\\slash', b'a.b', b'a0', b'Z', b'star*', b'br[a]ck']
FOLDERS = [b'', b'', b'src/', b'src/lib/', b'a-dir/', b'a.dir/', b'doc s/', b'deep/er/still/']
WORDS = b'fix add drop the a parser lexer index bug typo when reading empty input for speed; (see #12) $x %h "quoted" x\ty'.split(b' ')


def varint(n):
    out = bytearray([n & 127])
    while n >> 7:
        out[-1] |= 128
        n >>= 7
        out.append(n & 127)
    return bytes(out)


def delta(old, new):
    """Changes from `old` to `new`: what both start and end with is copied."""
    head = 0
    while head < min(len(old), len(new)) and old[head] == new[head]:
        head += 1
    tail = 0
    while tail < min(len(old), len(new)) - head and old[-1 - tail] == new[-1 - tail]:
        tail += 1
    out = varint(len(old)) + varint(len(new))

    def copy(at, size):
        code, rest = 128, b''
        for bit, value in enumerate([at & 255, at >> 8 & 255, at >> 16 & 255, at >> 24, size & 255, size >> 8 & 255, size >> 16 & 255]):
            if value:
                code |= 1 << bit
                rest += bytes([value])
        return bytes([code]) + rest
    if head:
        out += copy(0, head)
    middle = new[head:len(new) - tail]
    for k in range(0, len(middle), 127):
        out += bytes([len(middle[k:k + 127])]) + middle[k:k + 127]
    if tail:
        out += copy(len(old) - tail, tail)
    return out


class Maker:
    def __init__(self, rng):
        self.rng, self.objects, self.files, self.links, self.modes = rng, {}, {}, {}, {}

    def put(self, kind, data):
        name = hashlib.sha1(b'%s %d\0' % (kind.encode(), len(data)) + data).hexdigest()
        self.objects.setdefault(name, (kind, data))
        return name

    def tree(self, files):
        """Writes a tree for {path: (mode, blob)}."""
        here, below = {}, {}
        for path, what in files.items():
            first, slash, rest = path.partition(b'/')
            if slash:
                below.setdefault(first, {})[rest] = what
            else:
                here[first] = what
        entries = [(name, mode, blob) for name, (mode, blob) in here.items()] + [(name, 0o40000, self.tree(inner)) for name, inner in below.items()]
        entries.sort(key=lambda e: e[0] + (b'/' if e[1] == 0o40000 else b''))
        return self.put('tree', b''.join(b'%o %s\0' % (mode, name) + bytes.fromhex(blob) for name, mode, blob in entries))

    def commit(self, tree, parents, author, committer, message, extra=b''):
        return self.put('commit', b'tree %s\n' % tree.encode() + b''.join(b'parent %s\n' % p.encode() for p in parents) + b'author %s\ncommitter %s\n' % (author, committer) + extra + b'\n' + message)

    def store(self, packed, at='.git'):
        """Puts objects into packs and single files. `packed` is the share that goes into packs."""
        rng = self.rng
        inside = [name for name in self.objects if rng.random() < packed]
        for name, (kind, data) in self.objects.items():
            if name not in inside or rng.random() < 0.03:
                self.files[f'{at}/objects/{name[:2]}/{name[2:]}'] = zlib.compress(b'%s %d\0' % (kind.encode(), len(data)) + data, rng.choice([1, 6, 9]))
        half = len(inside) // 2 if len(inside) > 20 and rng.random() < 0.5 else 0
        for part in (inside[:half], inside[half:]):
            if part:
                self.pack(part, at)

    def pack(self, names, at):
        rng, body, places, sums, last = self.rng, bytearray(b'PACK' + struct.pack('>II', 2, len(names))), {}, {}, {}
        # The newest commits first, and older things as changes to newer ones.
        age = {name: k for k, name in enumerate(self.objects)}
        names = sorted(names, key=lambda n: (KINDS[self.objects[n][0]], -age[n]))
        for name in names:
            kind, data = self.objects[name]
            start, base, head = len(body), last.get(kind), b''
            code, load = KINDS[kind], data
            if base and data and self.objects[base][1] and rng.random() < (0.1 if kind == 'commit' else 0.8):
                load = delta(self.objects[base][1], data)
                if rng.random() < 0.2:
                    code, head = 7, bytes.fromhex(base)
                else:
                    code, back = 6, start - places[base]
                    head = bytes([back & 127])
                    while back >> 7:
                        back = (back >> 7) - 1
                        head = bytes([back & 127 | 128]) + head
            size = len(load)
            first = code << 4 | size & 15
            size >>= 4
            lead = bytearray()
            while size:
                lead.append(first | 128)
                first, size = size & 127, size >> 7
            lead.append(first)
            body += lead + head + zlib.compress(load, rng.choice([-1, -1, 0, 9]))
            places[name], sums[name] = start, zlib.crc32(bytes(body[start:]))
            last[kind] = name
        body += hashlib.sha1(body).digest()
        order = sorted(names)
        counts, k = [], 0
        for byte in range(256):
            while k < len(order) and int(order[k][:2], 16) <= byte:
                k += 1
            counts.append(k)
        index = b'\xfftOc' + struct.pack('>I', 2) + struct.pack('>256I', *counts) + b''.join(bytes.fromhex(n) for n in order)
        index += b''.join(struct.pack('>I', sums[n]) for n in order) + b''.join(struct.pack('>I', places[n]) for n in order) + bytes(body[-20:])
        index += hashlib.sha1(index).digest()
        stem = f'{at}/objects/pack/pack-{bytes(body[-20:]).hex()}'
        self.files[stem + '.pack'], self.files[stem + '.idx'] = bytes(body), index

    def index(self, entries, version=2, at='.git'):
        """Writes an index of (path, mode, blob, stage). Without times, so that every file has to be read."""
        out, before = b'DIRC' + struct.pack('>II', version, len(entries)), b''
        for path, mode, blob, stage in sorted(entries, key=lambda e: (e[0], e[3])):
            size = len(self.objects[blob][1]) if blob in self.objects else 0
            entry = struct.pack('>10I', 0, 0, 0, 0, 0, 0, mode, 0, 0, size) + bytes.fromhex(blob) + struct.pack('>H', stage << 12 | min(len(path), 0xfff))
            if version == 4:
                same = 0
                while same < min(len(path), len(before)) and path[same] == before[same]:
                    same += 1
                drop = len(before) - same
                lead = bytes([drop & 127])
                while drop >> 7:
                    drop = (drop >> 7) - 1
                    lead = bytes([drop & 127 | 128]) + lead
                entry += lead + path[same:] + b'\0'
                before = path
            else:
                entry += path + b'\0' * (8 - (62 + len(path)) % 8)
            out += entry
        self.files[f'{at}/index'] = out + hashlib.sha1(out).digest()


def message(rng):
    line = lambda: b' '.join(rng.choices(WORDS, k=rng.randint(1, 9)))
    kind = rng.random()
    if kind < 0.5:
        return line() + b'\n'
    if kind < 0.8:
        return line() + b'\n\n' + b'\n'.join(rng.choice([line(), line(), b'', b'\tindented ' + line(), b'  two  ', b'end \t ']) for _ in range(rng.randint(1, 6))) + b'\n'
    return rng.choice([b'', b'\n', b'no newline', b'\n\n late start\n', b'one\ntwo\nthree\n\nbody\n', b'title\n\n\n\nfar body\n\n\n', b' lead\n \n space line\n', b'x\n\n\n', b'a\r\n\r\nb\r\n', 'é ü 日本\n'.encode()])


def history(rng, commits, linear=False, skew=False, packed=None, plain=False, deep=False):
    """A repository with a random history, and files that differ from it in the usual ways."""
    m = Maker(rng)
    names = NAMES[:5] if plain else NAMES
    tips, made, clock = [], [], 1_500_000_000 + rng.randrange(10 ** 8)
    for k in range(commits):
        clock += rng.choice([0, 1, 60, 3600, 86400, 10 ** 6]) if not (skew and rng.random() < 0.2) else -rng.randrange(10 ** 6)
        if deep and tips:
            # One long branch that others leave and come back to.
            main = tips[-1]
            parents = [main]
            if k % 5 == 3 and k > 5:
                parents.append(made[-1])
            elif k % 5 == 2:
                parents = [made[-2]]
        elif tips and not linear and rng.random() < 0.25 and len(made) > 2:
            parents = [rng.choice(tips)]
            for _ in range(rng.choice([1, 1, 1, 2])):
                other = rng.choice(made)
                if other not in parents:
                    parents.append(other)
        elif not tips or (not linear and rng.random() < 0.02):
            parents = []
        else:
            parents = [rng.choice(tips[-3:]) if not linear and rng.random() < 0.8 else tips[-1]]
            if not linear and rng.random() < 0.2:
                parents = [rng.choice(made)]
        files = {}
        for p in reversed(parents):
            files.update(p[1])
        for _ in range(rng.choice([0, 1, 1, 1, 2, 3]) if parents else 4):
            path = rng.choice(list(files)) if files and rng.random() < 0.5 else rng.choice(FOLDERS) + rng.choice(names)
            if any(q.startswith(path + b'/') or path.startswith(q + b'/') for q in files):
                continue
            act = rng.random()
            if act < 0.15 and len(files) > 1:
                files.pop(path, None)
            elif act < 0.25 and path in files:
                mode, blob = files[path]
                files[path] = (0o100755 if mode == 0o100644 else 0o100644 if mode == 0o100755 else mode, blob)
            elif act < 0.3:
                files[path] = (0o120000, m.put('blob', rng.choice([b'a', b'../x', b'nowhere'])))
            elif act < 0.33:
                files[path] = (0o160000, hashlib.sha1(b'%d' % rng.randrange(9)).hexdigest())
            else:
                old = m.objects[files[path][1]][1] if path in files and files[path][1] in m.objects else b''
                lines = old.splitlines(True) + [b' '.join(rng.choices(WORDS, k=rng.randint(1, 6))) + b'\n' for _ in range(rng.randrange(6))]
                if lines and rng.random() < 0.4:
                    lines.pop(rng.randrange(len(lines)))
                data = b''.join(lines) if rng.random() < 0.95 else bytes(rng.randrange(256) for _ in range(40))
                files[path] = (files[path][0] if path in files and files[path][0] < 0o110000 else 0o100644, m.put('blob', data))
        author, committer = rng.choice(PEOPLE), rng.choice(PEOPLE)
        early = clock - rng.choice([0, 0, 100, 90000])
        extra = rng.choice([b''] * 12 + [b'gpgsig -----BEGIN-----\n line\n -----END-----\n', b'encoding UTF-8\n'])
        name = m.commit(m.tree(files), [p[0] for p in parents], b'%s %d %s' % (author, early, rng.choice(ZONES)), b'%s %d %s' % (committer, clock, rng.choice(ZONES)), message(rng), extra)
        here = (name, files, clock)
        made.append(here)
        tips = [t for t in tips if t not in parents] + [here] if not (deep and k % 5 == 2 and k > 5) else tips
    refs = {'refs/heads/main': made[-1][0]}
    if deep:
        made.append(tips[-1])
    for tip in tips[:-1][-4:]:
        refs[f'refs/heads/{rng.choice(["topic", "feature/x", "old", "zz", "feature/y"])}'] = tip[0]
    for k in range(rng.randrange(5)):
        at = rng.choice(made)[0]
        if rng.random() < 0.5:
            at = m.put('tag', b'object %s\ntype commit\ntag v%d\ntagger %s %d +0100\n\n' % (at.encode(), k, rng.choice(PEOPLE), clock) + (message(rng) or b'tag\n'))
        refs[f'refs/tags/v{k}'] = at
    if rng.random() < 0.6:
        refs['refs/remotes/origin/main'] = rng.choice(made)[0]
        m.files['.git/refs/remotes/origin/HEAD'] = b'ref: refs/remotes/origin/main\n'
    if rng.random() < 0.3:
        refs['refs/stash'] = rng.choice(made)[0]
    lines = b''
    for name, at in sorted(refs.items()):
        if rng.random() < 0.5:
            lines += b'%s %s\n' % (at.encode(), name.encode())
            if m.objects[at][0] == 'tag':
                lines += b'^' + m.objects[at][1][7:47] + b'\n'
        else:
            m.files[f'.git/{name}'] = at.encode() + b'\n'
    if lines:
        m.files['.git/packed-refs'] = b'# pack-refs with: peeled fully-peeled sorted \n' + lines
    detached = rng.random() < 0.15
    m.files['.git/HEAD'] = made[-1][0].encode() + b'\n' if detached else b'ref: refs/heads/main\n'
    m.files['.git/logs/HEAD'] = b''.join(b'%s %s Ann <ann@example.org> %d +0000\t%s\n' % (a.encode(), b[0].encode(), b[2], rng.choice([b'commit: x', b'checkout: moving from topic to main']))
                                        for a, b in zip(['0' * 40] + [x[0] for x in made], made) if rng.random() < 0.8)
    m.files['.git/logs/refs/heads/main'] = m.files['.git/logs/HEAD']
    config = b'[core]\n\trepositoryformatversion = 0\n\tfilemode = true\n\tbare = false\n'
    if 'refs/remotes/origin/main' in refs:
        config += b'[remote "origin"]\n\turl = /nowhere\n\tfetch = +refs/heads/*:refs/remotes/origin/*\n'
        if rng.random() < 0.8:
            config += b'[branch "main"]\n\tremote = origin\n\tmerge = refs/heads/main\n'
    m.files['.git/config'] = config
    m.files['.git/refs/heads/.keep'] = None
    # The index and the files: mostly as in the last commit.
    files, staged, disk = made[-1][1], {}, {}
    for path, (mode, blob) in files.items():
        act = rng.random()
        if act < 0.08:
            continue
        staged[path] = (mode, blob) if act > 0.16 or mode > 0o110000 else (mode, m.put('blob', b'staged %d\n' % rng.randrange(5)))
    for _ in range(rng.randrange(3)):
        path = rng.choice(FOLDERS) + b'new%d' % rng.randrange(9)
        staged[path] = (0o100644, m.put('blob', b'new file\n'))
    entries = [(path, mode, blob, 0) for path, (mode, blob) in staged.items()]
    if rng.random() < 0.15 and entries:
        path, mode, blob, _ = entries.pop(rng.randrange(len(entries)))
        entries += [(path, 0o100644, m.put('blob', b'%d\n' % s), s) for s in rng.choice([(1, 2, 3), (2, 3), (1, 3), (1, 2)])]
    for path, mode, blob, stage in entries:
        act = rng.random()
        if act < 0.08 or stage == 1:
            continue
        disk[path] = (mode, m.objects[blob][1] if blob in m.objects else None)
        if act < 0.18 and mode < 0o110000:
            disk[path] = (mode, disk[path][1] + b'edited\n')
        elif act < 0.24 and mode < 0o110000:
            disk[path] = (mode ^ 0o111, disk[path][1])
    for _ in range(rng.randrange(5)):
        path = rng.choice(FOLDERS + [b'fresh/', b'fresh/in/', b'build/']) + rng.choice([b'untracked', b'x.o', b'keep.o', b'note.txt', b'sp ace2'])
        if not any(q.startswith(path + b'/') or path.startswith(q + b'/') for q in disk):
            disk.setdefault(path, (0o100644, b'untracked\n'))
    if rng.random() < 0.5 and b'.gitignore' not in disk:
        disk[b'.gitignore'] = (0o100644, rng.choice([b'*.o\n!keep.o\n', b'build/\n', b'/fresh\n*.o\n', b'# x\n\nfresh/in/\nnote.*\n', b'**/untracked\n\\#a\nsrc/*.o\n']))
    m.index(entries, rng.choice([2, 2, 4]))
    m.store(rng.choice([0, 0.5, 1, 1]) if packed is None else packed)
    m.disk, m.made, m.refs, m.conflict = disk, made, refs, any(stage for *_, stage in entries)
    return m


def sample(rng, packed):
    """A small repository with one of everything: a merge, both kinds of tags, an upstream, and files in most states."""
    m = Maker(rng)
    who, blob = PEOPLE[0], lambda data, mode=0o100644: (mode, m.put('blob', data))
    one = {b'a': blob(b'first\n'), b'd/f': blob(b'in a folder\n'), b'n': blob(b'no newline'), b's': blob(b'#!/bin/sh\n', 0o100755), b'sp ace': blob(b'x\n')}
    two = {**one, b'a': blob(b'first\nsecond\n'), b'l': blob(b'd/f', 0o120000)}
    side = {**one, b'd/g': blob(b'g\n' * 40)}
    both = {**two, **side, b'a': two[b'a'], b'sub': (0o160000, '77de68daecd823babbb58edb1c8e14d7106e83bb')}
    made = []
    for k, (files, parents, text) in enumerate([(one, [], b'First\n'), (two, [0], b'Second\n\nWith a body.\n'), (side, [0], b'Side\n'), (both, [1, 2], b"Merge branch 'side'\n")]):
        made.append(m.commit(m.tree(files), [made[p] for p in parents], b'%s %d +0100' % (who, 1700000000 + k * 5000), b'%s %d -0230' % (PEOPLE[k], 1700000100 + k * 5000), text))
    tag = m.put('tag', b'object %s\ntype commit\ntag v2\ntagger %s 1700030000 +0000\n\nSecond release\n' % (made[3].encode(), who))
    deep = m.put('tag', b'object %s\ntype tag\ntag again\ntagger %s 1700030000 +0000\n\nA tag of a tag\n' % (tag.encode(), who))
    refs = {'refs/heads/main': made[3], 'refs/heads/side': made[2], 'refs/heads/feature/x': made[1], 'refs/remotes/origin/main': made[1], 'refs/tags/v1': made[0], 'refs/tags/v2': tag, 'refs/tags/again': deep,
            'refs/tags/tree': m.tree(one)}
    for name, at in refs.items():
        m.files[f'.git/{name}'] = at.encode() + b'\n'
    line = lambda a, b, what: b'%s %s %s 1700040000 +0000\t%s\n' % (a.encode(), b.encode(), who, what)
    m.files['.git/logs/refs/heads/main'] = line('0' * 40, made[0], b'commit (initial): First') + line(made[0], made[1], b'commit: Second') + line(made[1], made[3], b'merge side')
    m.files['.git/logs/HEAD'] = m.files['.git/logs/refs/heads/main'] + line(made[3], made[2], b'checkout: moving from main to side') + line(made[2], made[3], b'checkout: moving from side to main')
    m.files['.git/HEAD'] = b'ref: refs/heads/main\n'
    m.files['.git/config'] = (b'; a comment\n[core]\n\trepositoryformatversion = 0\n\tfilemode = true\n\tbare = false\n[remote "origin"]\n\turl = "/no where" # quoted\n\tfetch = +refs/heads/*:refs/remotes/origin/*\n'
                              b'[branch "main"]\n\tremote = origin\n\tmerge = refs/heads/main\n[Mixed "Case"]\n\tKey = a\\\n b\n\tkey = "x;y\\t\\"z"\n\talone\n[old.style]\n\tk=v\n')
    m.files['.mailmap'] = b'Robert <bob@example.org>\nNew Ann <new@example.org> <ann@example.org>\n'
    staged = {**both, b'st': blob(b'staged\n'), b'moved': both[b'd/g']}
    del staged[b'd/g'], staged[b'n']
    m.index([(path, mode, name, 0) for path, (mode, name) in staged.items()], rng.choice([2, 4]))
    m.disk = {path: (mode, m.objects[name][1] if name in m.objects else None) for path, (mode, name) in staged.items()}
    m.disk.update({b'a': (0o100644, b'edited\n'), b's': (0o100644, b'#!/bin/sh\n'), b'u': (0o100644, b'untracked\n'), b'new/x.o': (0o100644, b''), b'new/y': (0o100644, b''), b'.gitignore': (0o100644, b'*.o\n')})
    del m.disk[b'sp ace']
    m.store(packed)
    m.made, m.refs = [(name,) for name in made], refs
    return m


def wide(rng, count):
    """One commit with many files, all of them unchanged."""
    m = Maker(rng)
    files = {}
    while len(files) < count:
        folder = b'/'.join(rng.choice(WORDS[:10]) + b'%d' % rng.randrange(9) for _ in range(rng.randrange(4)))
        files[(folder + b'/' if folder else b'') + b'file%d.txt' % len(files)] = (0o100644, m.put('blob', b' '.join(rng.choices(WORDS, k=rng.randrange(400)))))
    name = m.commit(m.tree(files), [], PEOPLE[0] + b' 1700000000 +0000', PEOPLE[0] + b' 1700000000 +0000', b'All files\n')
    m.files.update({'.git/HEAD': b'ref: refs/heads/main\n', '.git/refs/heads/main': name.encode() + b'\n', '.git/config': b'[core]\n\trepositoryformatversion = 0\n\tfilemode = true\n\tbare = false\n'})
    m.index([(path, mode, blob, 0) for path, (mode, blob) in files.items()])
    m.disk = {path: (mode, m.objects[blob][1]) for path, (mode, blob) in files.items()}
    m.store(1)
    return m


def tree_paths(files):
    """The paths of files that need no quotes."""
    return sorted(p.decode() for p in files if b'"' not in p and b'\\' not in p)


def write(m, folder):
    """Puts the repository into `folder`."""
    folder = os.fsencode(folder)
    for name, data in m.files.items():
        path = os.path.join(folder, name.encode())
        os.makedirs(os.path.dirname(path), exist_ok=True)
        if data is not None:
            with open(path, 'wb') as out:
                out.write(data)
    os.makedirs(os.path.join(folder, b'.git/objects'), exist_ok=True)
    for name, (mode, data) in m.disk.items():
        path = os.path.join(folder, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        if mode == 0o120000:
            os.symlink(data, path)
        elif mode == 0o160000:
            os.makedirs(path, exist_ok=True)
        else:
            with open(path, 'wb') as out:
                out.write(data)
            os.chmod(path, mode & 0o777)
