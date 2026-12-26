import json, os, random, subprocess, sys

SERVER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'curl_server.py')
P, T = 'http://127.0.0.1:PLAIN', 'https://localhost:TLS'
PATHS = ['/echo', '/echo', '/echo/a?b=c', '/status/200', '/status/404', '/status/500', '/status/204', '/status/304', '/to/301/1', '/to/302/2', '/to/303/1', '/to/307/2', '/to/308/1', '/chunked', '/close', '/short', '/none', '/big', '', '/', '?q', '/echo#f', '/a/../echo/./x/', '/echo/%41%zz', '/echo/a//b', '/echo/..', '/echo?']
OPTIONS = [['-i'], ['-I'], ['-L'], ['-L'], ['-f'], ['--fail-with-body'], ['-G'], ['-X', 'PUT'], ['-X', 'DELETE'], ['-X', 'POST'], ['--request', 'PATCH'], ['-H', 'X-A: 1'], ['-H', 'X-A:'], ['-H', 'X-E;'], ['-H', 'User-Agent:'], ['-H', 'Accept: text/x'], ['-H', 'Host: other'], ['-H', 'Content-Type: a/b'],
           ['-H', 'nocolon'], ['-H', 'Authorization: x'], ['-H', 'Cookie: c=d'], ['-H', 'Referer: r'], ['-H', 'X-Two:  spaced '], ['-A', 'agent'], ['-A', ''], ['-e', 'http://from/'], ['-u', 'me:pass word'], ['-u', 'u:'], ['-b', 'a=b'], ['-b', 'c=d; e=f'], ['-o', 'out'], ['-O'], ['-o', 'x/y'], ['--create-dirs'],
           ['--max-redirs', '1'], ['--max-redirs', '0'], ['--max-redirs', '-1'], ['--path-as-is'], ['--http1.1'], ['--no-progress-meter'], ['-m', '20'], ['--connect-timeout', '9.5'], ['-g'], ['-S'], ['-q'], ['-N'],
           ['-w', '%{http_code} %{size_download} %{content_type}\\n'], ['-w', '|%{url_effective}|%{num_redirects}|%{method}|%{scheme}|%{http_version}|'], ['-w', '%{redirect_url} %{remote_ip} %{num_connects} %{exitcode} %{errormsg}'], ['-w', '%{size_header} %{size_request} %{size_upload}%%%{nope}\\t\\q'], ['-w', '%{url} %{urlnum} %{stderr}%{response_code}'], ['-w', '%{onerror}failed'], ['-w', 'a%{b']]
BODIES = [['-d', 'a=b'], ['-d', ''], ['-d', 'x&y'], ['--data', '@data.txt'], ['--data-binary', '@data.txt'], ['--data-raw', '@data.txt'], ['--data-ascii', 'q'], ['--data-urlencode', 'a=b c&d'], ['--data-urlencode', 'n@data.txt'], ['--data-urlencode', '=x/y'], ['--data-urlencode', 'p~q é'], ['--json', '{"a":1}'], ['--json', '[2]'], ['-d', '@empty']]
WRONG = [['--nope'], ['-X'], ['--max-time', 'x'], ['-m', '-1'], ['--max-redirs', 'x'], ['--cacert', 'nofile'], ['-d', '@nofile'], ['--max-redirs'], [''], ['-?'], ['--connect-timeout', '']]
PLACES = ['http://127.0.0.1:1/', 'http://nope.invalid/', 'foo://x/', 'http://127.0.0.1:x/', 'http://', 'http://127.0.0.1:99999/', 'http:///x', '127.0.0.1:PLAIN/echo', 'HTTP://127.0.0.1:PLAIN/echo', 'http://u:p@127.0.0.1:PLAIN/echo', 'http://u@127.0.0.1:PLAIN/echo', 'http://127.0.0.1:PLAIN/echo a', 'http://%31%32%37.0.0.1:PLAIN/echo', 'https://127.0.0.1:TLS/echo', 'http://localhost:PLAIN/echo']


def command(rng):
    args = [['-s']] if rng.random() < .75 else [['-sS']]
    args += rng.sample(OPTIONS, rng.choice([0, 1, 1, 2, 3, 4]))
    if rng.random() < .4:
        args += rng.choices(BODIES, k=rng.choice([1, 1, 2]))
    secure = rng.random() < .3
    if secure:
        args.append(rng.choice([['--cacert', 'ca.pem']] * 9 + [['--cacert', 'bad.pem'], []]))
    for _ in range(rng.choice([1, 1, 1, 1, 2, 3])):
        args.append([rng.choice(PLACES) if rng.random() < .1 else (T if secure else P) + rng.choice(PATHS)])
    rng.shuffle(args)
    args = [x for a in args for x in a]
    return args + (rng.choice(WRONG) if rng.random() < .04 else [])


def drawn(seed, count):
    def play(program, folder):
        rng = random.Random(seed)
        with open(os.path.join(folder, 'commands.json'), 'w') as f:
            json.dump([command(rng) for _ in range(count)], f)
        done = subprocess.run([*program[:-1], sys.executable, '-I', SERVER, program[-1], folder], capture_output=True, timeout=300)
        return done.returncode, done.stdout, done.stderr
    play.about = f'requests {seed}'
    return play


CHECKS = [[], ['-s'], ['--nope'], ['-X'], ['-s', '']]
READS_ONLY = True
SCENARIOS = [drawn(seed, 40) for seed in range(24)]
