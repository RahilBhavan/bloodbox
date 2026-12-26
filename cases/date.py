"""Nothing here sets the clock: no case has -s or a time as its operand."""
ZONES = ['UTC', 'America/New_York', 'America/New_York', 'Asia/Kolkata', 'Europe/London', 'Australia/Lord_Howe', 'EST5EDT', '<+0330>-3:30', '', 'Asia/Tokyo', 'America/St_Johns', 'Africa/Casablanca', 'Nope/Zone', 'CET-1CEST,M3.5.0,M10.5.0/3', 'Pacific/Apia', 'Europe/Dublin']
WORDS = ['monday', 'tue', 'wednes', 'Thurs', 'fri', 'saturday', 'SUN', 'last', 'this', 'next', 'first', 'third', 'fifth', 'twelfth', 'now', 'today', 'yesterday', 'tomorrow', 'ago', 'day', 'days', 'week', 'weeks', 'fortnight', 'month', 'months', 'year', 'years', 'hour', 'hours', 'min', 'minutes', 'sec', 'seconds', 'second',
         'EST', 'EDT', 'UTC', 'GMT', 'z', 'Z', 'a', 'M', 'n', 'j', 'T', 'BST', 'JST', 'IST', 'CEST', 'nst', 'dst', 'am', 'pm', 'a.m.', 'P.M.', 'jan', 'Feb', 'march', 'sept', 'dec', 'December', 'may', 'jun.', 'foo', 'noon', 'x1', 'mon.', 'e.s.t.', 'secs', 'dayss']
NUMBERS = ['0', '1', '2', '5', '10', '12', '13', '24', '25', '30', '31', '59', '60', '99', '100', '1011', '2359', '2400', '2026', '1969', '261225', '20261225', '19700101', '20270229', '1.5', '0.25', '2,5', '+1', '-1', '+3', '-10', '+0530', '-0800', '+05', '+130', '-2', '+0', '-0', '08', '+25', '1.999999999999', '-1.5', '3000', '0001']
SIGNS = [':', ':', '/', '-', '+', ',', '.', '@', '(x)', '(', ')', ' ', '--', 'T', '=', "'"]
UNITS = ['sec', 'seconds', 'min', 'minutes', 'hour', 'hours', 'day', 'days', 'week', 'weeks', 'fortnight', 'month', 'months', 'year', 'years']
FORMAT = '+%Y-%m-%d %H:%M:%S.%N %z %Z %s'
LETTERS = 'aAbBcCdDeFgGhHIjklmMnNpPqrRsStTuUVwWxXyYzZ%iJ:+vfE'


def clock(rng):
    t = '%d:%02d' % (rng.randrange(25), rng.randrange(60))
    if rng.random() < .5:
        t += ':%02d' % rng.randrange(61) + rng.choice(['', '', '.5', ',123456789', '.9999999999'])
    return t + rng.choice(['', '', '', 'am', ' pm', ' p.m.', '+01', ' -0330', '+05:30', 'Z', ' EST', ' UTC', ' +1', ' UTC+2'])


def day(rng):
    y, m, d = rng.choice([2026, 2026, 2027, 2024, 1999, 1970, 1969, 1901, 26, 70, 68, 0, 9999, 12026, 1]), rng.randrange(1, 13), rng.choice([rng.randrange(1, 32), rng.randrange(1, 29), 31])
    name = rng.choice(['jan', 'Feb', 'mar', 'apr', 'May', 'june', 'jul', 'august', 'sept', 'Oct', 'nov', 'december'])
    return rng.choice([f'{y}-{m}-{d}', f'{y:04}-{m:02}-{d:02}', f'{y}-{m:02}-{d:02}', f'{m}/{d}/{y}', f'{m}/{d}', f'{y}/{m}/{d}', f'{d} {name} {y}', f'{d}-{name}-{y}', f'{name} {d}', f'{name} {d}, {y}', f'{name} {d} {y}', f'{d}{name}', f'{name}-{d}-{y}', '%04d%02d%02d' % (y, m, d), f'@{rng.randrange(-10**10, 10**10)}', f'{y}-{m:02}-{d:02}T{clock(rng)}'])


def shift(rng):
    return rng.choice(['', '+', '-', '- ', '+ ', 'next ', 'last ', 'third ']).strip() + rng.choice(['', ' ']) + rng.choice(['1', '2', '3', '10', '45', '400', '']) + ' ' + rng.choice(UNITS) + rng.choice(['', '', ' ago'])


def some_date(rng):
    kind = rng.random()
    if kind < .2:
        return rng.choice(['', ' ', ' ', '-']).join(rng.choice(rng.choice([WORDS, NUMBERS, NUMBERS, SIGNS])) for _ in range(rng.choice([1, 2, 2, 3, 4])))
    if kind < .3:
        return rng.choice([day, clock, shift])(rng)
    parts = [f(rng) for f, share in ((day, .7), (clock, .55), (shift, .45), (shift, .15), (lambda r: r.choice(['mon', 'Tuesday', 'next fri', 'last sun', 'this wed', '2 sat', 'tomorrow', 'yesterday', 'now']), .25), (lambda r: r.choice(WORDS + NUMBERS), .06)) if rng.random() < share]
    if rng.random() < .3:
        rng.shuffle(parts)
    text = rng.choice([' ', ' ', '  ', ' (at) ']).join(parts)
    return f'TZ="{rng.choice(ZONES)}" {text}' if rng.random() < .1 else text


def some_format(rng):
    return '+' + ''.join(rng.choice(['', ' ', '|', 'x']) + '%' + rng.choice(['', '', '', '-', '_', '0', '^', '#', '+', '_^', '-0', '^#', '+0']) + rng.choice(['', '', '', '1', '2', '3', '5', '12', '08']) + rng.choice(['', '', '', '', 'E', 'O', ':', '::', ':::', '::::']) + rng.choice(LETTERS) for _ in range(rng.choice([1, 2, 5])))


def random_case(rng):
    case = [f'TZ={rng.choice(ZONES)}'] if rng.random() < .8 else []
    # Without a date of its own, a string depends on the second it is read in, so such cases show no more than days.
    text = some_date(rng)
    fixed = rng.random() < .75
    if fixed and 'TZ=' not in text:
        text = rng.choice(['2026-12-25', '2026-03-08', '2026-11-01 ', '2027-06-30', '2024-02-29']) + ' ' + text if rng.random() < .3 else text
    case += rng.choice([['-d', text], ['--date=' + text], ['-u', '-d', text]])
    if rng.random() < .3:
        case[-1:] = [case[-1]] if case[-1].startswith('--date=') else [f'@{rng.choice([0, 1, -1, 1234567890, 951782400, -5000000000, 4102444799, 1798264298])}']
        case.append(some_format(rng) if case[-1].startswith('@') else '+%F %Z')
    else:
        case.append('+%F %Z')
    return case


STAMPS = ['@0', '@1798264298.123456789', '@-1.5', '2026-07-01 12:34:56', '1901-12-13', '9999-12-31', '0001-02-03', '@253402300800', '@-99999999999']
CHECKS = [[f'TZ={z}', '-d', s, *f] for z in ZONES for s in STAMPS for f in ([], ['-R'], ['-Ins'], ['--rfc-3339=seconds'], [FORMAT], ['+%c|%x|%X|%r|%G-W%V-%u|%U|%W|%j|%C|%q'])]
CHECKS += [['TZ=UTC', '-d', '@1798264298.123456789', '+%' + flag + width + mod + c] for c in LETTERS for flag in ('', '-', '_', '0', '^', '#', '+') for width in ('', '6', '1') for mod in ('', 'E')]
CHECKS += [['-d', '2026-12-25 ' + a + ' ' + b, FORMAT] for a in WORDS for b in ['', 'day', '10:00', '1', 'monday']]
CHECKS += [['-I', '-R', '-d', '@0'], ['-R', '+%F'], ['-I', '+%F'], ['+%F', '+%T'], ['+%F', 'x'], ['-d', '@0', 'x'], ['-d', '@0', ''], ['-d', '@0', '-r', 'plain.txt'], ['-d', '@0', '-f', 'plain.txt'], ['--resolution'], ['--resolution', '-d', '@0'], ['--resolution', '+%N'], ['-r', 'nofile'], ['-f', 'nofile'], ['-f', 'plain.txt'], ['-f', 'fields.txt', '+%F'],
           ['--iso-8601=x'], ['--iso-8601=h', '-d', '@0'], ['-Ix'], ['-Idate', '-d', '@0'], ['--rfc-3339=x'], ['--rfc-3339'], ['--rfc-3339=n', '-d', '@0'], ['-j'], ['--nope'], ['--rfc'], ['--u', '-d', '@0'], ['-d'], ['-d', '@0', '-d', '@1'], ['-d', 'x' * 300], ['-d', "it's\n"], ['-d', '@0', '+%F', '>full'], ['-d', '@67768036191694800'], ['-d', '@99999999999999999999'],
           ['-d', '9999999999 days'], ['-d', '@0', '+'], ['-d', '@0', '+%'], ['-d', '@0', '+%%%'], ['-d', '@0', '+a\nb'], ['TZ=UTC', '-d', '@0', '+%200Y']]
READS_ONLY = True
BENCH = [['-d', '2026-12-25 10:11:12', '+%s'], ['+%F'], ['-d', 'next monday']]
