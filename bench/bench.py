"""Benchmark a tool against the original: bench.py NAME. Inputs are synthetic, from a fixed seed."""
import datetime, glob, json, os, platform, random, runpy, shutil, statistics, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = f'{ROOT}/.bench'
# Output goes to memory. On a disk, its writeback would swamp the tools. It is a real file, because some
# originals do less work when they notice /dev/null.
SINK = f'/dev/shm/bloodbox-{os.getpid()}'
GOALS = {'speed': 10.0, 'startup': 2.0, 'memory': 2.0}   # times better than the original
ROUNDS = {'big': 15, 'small': 200}
SIZES = {'echo': 'a few words', 'mkdir': 'a few folders', 'git': '10,000 commits or 10,000 files', 'rg': '64 MB or 10,000 files', 'cp': '64 MB or 10,000 files', 'ls': '20,000 names or 10,000 files'}
QUIET = max(1, os.cpu_count() / 8)   # other work slows the threaded tools far more than the originals

def inputs():
    os.makedirs(WORK, exist_ok=True)
    rng = random.Random(20261223)
    words = [''.join(rng.choices('abcdefghijklmnopqrstuvwxyz', k=rng.randint(2, 10))) for _ in range(5000)] + ['needle']
    made = {}
    for size, megabytes in (('big', 64), ('small', 0)):
        text, logs = f'{WORK}/{size}.txt', f'{WORK}/{size}.jsonl'
        if not os.path.exists(text):
            block = ''.join(' '.join(rng.choices(words, k=rng.randint(1, 16))) + '\n' for _ in range(20000 if megabytes else 1))
            with open(text, 'w') as out:
                out.write(block * max(1, megabytes * 1_000_000 // len(block)))
        if not os.path.exists(logs):
            block = ''.join(json.dumps({'message': {'content': [{'type': 'tool_use', 'name': rng.choice(words[:60]),
                            'input': {'command': ' '.join(rng.choices(words, k=30))}}]}}) + '\n' for _ in range(5000 if megabytes else 1))
            with open(logs, 'w') as out:
                out.write(block * max(1, megabytes * 1_000_000 // len(block)))
        made[size] = {'text': text, 'logs': logs, 'made': f'{WORK}/made', 'memory': f'{SINK}.made.{size}'}   # the last two are for tools that make things
    return made


def repositories(made):
    """Git repositories: one with a long history, and one with many files."""
    sys.path.insert(0, f'{ROOT}/cases')
    import git_repo
    for size, commits, count in (('big', 10_000, 10_000), ('small', 3, 3)):
        for kind in ('history', 'files'):
            made[size][kind] = place = f'{WORK}/{size}.{kind}'
            if not os.path.exists(place):
                rng = random.Random(20261223)
                git_repo.write(git_repo.history(rng, commits, packed=1, deep=True) if kind == 'history' else git_repo.wide(rng, count), place + '.new')
                os.rename(place + '.new', place)


def many_names(made):
    """One folder with many empty files."""
    for size, count in (('big', 20_000), ('small', 3)):
        made[size]['names'] = place = f'{WORK}/{size}.names'
        if not os.path.exists(place):
            rng = random.Random(20261223)
            os.mkdir(place + '.new')
            for i in range(count):
                name = ''.join(rng.choices('abcdefghijklmnopqrstuvwxyz0123456789-_.', k=rng.randint(3, 20)))
                open(f'{place}.new/{name}{i}', 'w').close()
            os.rename(place + '.new', place)


def many_files(made):
    """Folders of a hundred files each, of up to 5,000 bytes."""
    for size, count in (('big', 100), ('small', 1)):
        made[size]['copies'] = place = f'{WORK}/{size}.copies'
        if not os.path.exists(place):
            rng = random.Random(20261223)
            for folder in range(count):
                os.makedirs(f'{place}.new/{folder}')
                for i in range(100 if size == 'big' else 3):
                    with open(f'{place}.new/{folder}/{i}', 'wb') as out:
                        out.write(rng.randbytes(rng.randrange(5000)))
            os.rename(place + '.new', place)


def launch(kind, rounds, commands):
    flat = [part for command in commands for part in ['--', *command]]
    done = subprocess.run([f'{WORK}/measure', kind, str(rounds), SINK, *flat], capture_output=True, text=True,
                          check=True, env={**os.environ, 'LC_ALL': 'C', 'GIT_CONFIG_GLOBAL': '/dev/null', 'GIT_CONFIG_NOSYSTEM': '1'})
    runs = [[int(x) for x in line.split()] for line in done.stdout.splitlines()]
    if any(run[4] for run in runs):
        sys.exit('A command failed during the benchmark; no result was written.')
    return [[run for run in runs if run[0] == index] for index in range(len(commands))]


def measure(rounds, commands):
    result = []
    for timed, peaks in zip(launch('time', rounds, commands), launch('peak', min(rounds, ROUNDS['big']), commands)):
        wall = [run[1] / 1e6 for run in timed]
        result.append({'wall_ms': round(statistics.median(wall), 3), 'wall_min_ms': round(min(wall), 3),
                       'cpu_ms': round(statistics.median(run[2] / 1e3 for run in timed), 3),
                       'peak_mb': round(max(run[3] for run in peaks) / 1024, 2)})
    return result


def main():
    name = sys.argv[1]
    path = f'{ROOT}/cases/{name}.py'
    if not os.path.exists(path):
        sys.exit(f'No benchmark for {name} yet. Add BENCH to cases/{name}.py.')
    # Every argument set is timed; the slowest ratio counts, so one easy option can't win the goal.
    bench = runpy.run_path(path, {'TEXT': [], 'FILES': {}})['BENCH']
    binary = f'{ROOT}/bin/{name}'
    if subprocess.run([sys.executable, '-I', f'{ROOT}/check.py', name, binary]).returncode:
        sys.exit('Output differs from the original, so speed does not count yet.')
    load = os.getloadavg()[0]
    if load > QUIET:
        sys.exit(f'The load is {load:.1f}, above {QUIET:.1f}. No result was written; try again when the machine is quiet.')
    original = [sys.executable, '-I', f'{ROOT}/oracles/logs.py'] if name == 'logs' else [f'/usr/bin/{name}']
    files = inputs()
    if name in ('git', 'rg', 'ls'):
        repositories(files)
        many_names(files)
    if name == 'cp':
        many_files(files)
    subprocess.run(['cc', '-O2', '-static', '-o', f'{WORK}/measure', f'{ROOT}/bench/measure.c'], check=True)
    empty = measure(ROUNDS['small'], [[f'{WORK}/measure', 'nothing']])[0]
    cases = []
    for args in bench:
        entry = {'args': ' '.join(args)}
        for size in ('big', 'small'):
            filled = [part.format(**files[size]) for part in args]
            commands = [[binary, *filled], [*original, *filled]]
            measure(1, commands)                                   # warm the page cache
            entry[size] = dict(zip(('ours', 'original'), measure(ROUNDS[size], commands)))
        ratio = lambda size, key: round(entry[size]['original'][key] / max(entry[size]['ours'][key], 1e-3), 2)
        entry['times_better'] = {'speed': ratio('big', 'wall_ms'), 'cpu': ratio('big', 'cpu_ms'),
                                 'startup': ratio('small', 'wall_ms'), 'memory': ratio('big', 'peak_mb')}
        cases.append(entry)
    worst = {goal: min(case['times_better'][goal] for case in cases) for goal in GOALS}
    version = subprocess.run([*original, '--version'], capture_output=True, text=True).stdout.splitlines() if name != 'logs' else ['oracles/logs.py']
    cpu = next((line.split(':')[1].strip() for line in open('/proc/cpuinfo') if line.startswith('model name')), 'unknown')
    result = {'tool': name, 'date': datetime.date.today().isoformat(), 'original': version[0] if version else 'unknown',
              'blood': '0.0.21', 'cpu': cpu, 'kernel': platform.release(), 'load_before': round(load, 1),
              'input': f'synthetic, seed 20261223, {SIZES.get(name, "64 MB")}, warm cache; output to a file in memory', 'rounds': ROUNDS, 'launch_only': empty, 'binary_kb': os.path.getsize(binary) // 1024,
              'goals': GOALS, 'worst_case': worst, 'reached': {goal: worst[goal] >= GOALS[goal] for goal in GOALS}, 'cases': cases}
    with open(f'{ROOT}/bench/results/{name}.json', 'w') as out:
        json.dump(result, out, indent=2)
        out.write('\n')
    for goal in GOALS:
        print(f'{goal}: {worst[goal]}x of {GOALS[goal]}x', 'REACHED' if result['reached'][goal] else 'open')


try:
    main()
finally:
    for left in [*glob.glob(SINK), *glob.glob(SINK + '.*')]:
        shutil.rmtree(left) if os.path.isdir(left) else os.remove(left)
