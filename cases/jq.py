"""Programs that were seen to work or fail in the original, the manual's examples, and random ones."""
import json, os, random

HERE = os.path.dirname(os.path.abspath(__file__))
SEEN = [json.loads(line) for line in open(HERE + '/jq_programs.jsonl', encoding='utf-8')]
MANUAL = [entry for entry in SEEN if len(entry) == 2]
INPUTS = 60
BROKEN = ['[1,2', '{"a":1,}', '[1,]', '{"a" 1}', 'nan', '[nan,-nan,NaN10]', 'tru', '"a', '"\\x"', '"\\ud800"', '"\\ud800\\udc00"', '"\\udc00x"', '"a\nb"', '01', '1 2 3', '1,2', '[1 2]', '{1:2}', '+1', '1.', '.5', '-', '1e', "'a'", '{"a":1,"a":2}', '[[[', ']', '}', '{"a":}', ':', '"a":1', 'truefalse', '1true',
          '\ufeff1', '1.0E+2', '1e1000', '1e-400', '123456789012345678901234567890.123e5', '0e10', '-0.0', '100e-3', '# c', '[1,2] x', 'null null]', '1 2 x 3', '1\r\n2\t3', '', ' ', '\x1e1\n\x1e[1\x1e2\n', '\x1etru\n\x1e3\n', '{"a":[1,{"b":2', '[[],{}]', '{"a":1:2}', '[1:2]', '{,}', '[,1]', '[1,,2]', '{"a":1]', '[1}', '{"a"}', '{[1]:2}', '\x00', '1\x001', '"a\x7f"']


KEYS = ['a','b','c','d']
class Writer:
    """Writes random values and programs."""
    def __init__(s, r):
        s.r, s.vars, s.funs, s.n = r, [], [], 0

    def value(s, d=0):
        r=s.r; k=r.random()
        if d>2 or k<.5: return r.choice(['null','true','false','0','1','2','3','-1','1.5','10','1.0','100000000000000000000','"a"','"b"','""','"abc"','"é😀"','"1"','"a,b"','"2015-03-05T23:51:47Z"','[]','{}'])
        if k<.76: return '['+','.join(s.value(d+1) for _ in range(r.randrange(4)))+']'
        return '{'+','.join('"%s":%s'%(q,s.value(d+1)) for q in r.sample(KEYS,r.randrange(1,4)))+'}'
    
    def path(s, d):
        r=s.r; p=r.choice(['.','.a','.b','.[0]','.[]','.a.b','.[1:]','.a[0]','..','.[-1]','.c?','.[]?','.["a","b"]','first(.[]?)','(.a,.b)','.a[1:2]','getpath(["a","b"])','.[%s]'%s.expression(d+1) if d<2 else '.d','select(%s)'%s.expression(d+1) if d<2 else '.','if %s then .a else .b end'%s.expression(d+1) if d<2 else '.a','(.a // .b)','recurse','.a|.b?','map(.a)?' ,'limit(1;.[]?)','last','first'])
        return p
    
    def expression(s, d=0):
        r=s.r
        if d>4: return r.choice(['.','.a','.[0]','1','"a"','null','[]','length','.[]?']+['$'+v for v in s.vars])
        k=r.randrange(34)
        E=lambda:s.expression(d+1)
        if k<5: return s.path(d)
        if k<7: return s.value()
        if k==7: return '(%s)'%E()+r.choice(['','?'])
        if k<11: return '%s | %s'%(E(),E()) if r.random()<.7 else '(%s | %s)'%(E(),E())
        if k==11: return '(%s, %s)'%(E(),E())
        if k<15: return '(%s %s %s)'%(E(),r.choice(['+','-','*','/','%','==','!=','<','<=','>','>=','and','or','//']),E())
        if k==15: return '[%s]'%E()
        if k==16: return '{%s}'%', '.join(r.choice(['%s: (%s)'%(r.choice(KEYS),E()),'"%s"'%r.choice(KEYS),r.choice(KEYS),'(%s): 1'%E(),'"x\\(%s)": (%s)'%(E(),E())]) for _ in range(r.randrange(1,3)))
        if k==17:
            v='v%d'%s.n; s.n+=1; src=E(); p=r.choice(['$'+v,'$'+v,'[$%s]'%v,'{a:$%s}'%v,'[$%s] ?// $%s'%(v,v),'{$%s}'%'a' if False else '{b:[$%s]}'%v]); s.vars.append(v); b=E(); s.vars.pop()
            return '(%s as %s | %s)'%('(%s)'%src,p,b)
        if k==18:
            v='v%d'%s.n; s.n+=1; src=r.choice(['.[]?','range(3)','(1,2)','(%s)'%E()]); i=E(); s.vars.append(v); u=E(); x=E(); s.vars.pop()
            return r.choice(['reduce %s as $%s (%s; %s)'%(src,v,i,u),'(foreach %s as $%s (%s; %s))'%(src,v,i,u),'(foreach %s as $%s (%s; %s; %s))'%(src,v,i,u,x)])
        if k==19: return 'try (%s)%s'%(E(),r.choice(['',' catch .',' catch (%s)'%E()]))
        if k==20: return 'if %s then %s%s end'%(E(),E(),r.choice(['',' else '+E(),' elif %s then %s else %s'%(E(),E(),E())]))
        if k==21:
            f='f%d'%s.n; s.n+=1; ar=r.random()
            if ar<.5: b=E(); s.funs.append((f,0)); m=E(); s.funs.pop(); return '(def %s: %s; %s)'%(f,b,m)
            s.funs.append(('g',0)); b=E(); s.funs.pop(); s.funs.append((f,1)); m=E(); s.funs.pop(); return '(def %s(g): %s; %s)'%(f,b,m)
        if k==22 and s.funs: f,n=r.choice(s.funs); return f if n==0 else '%s(%s)'%(f,E())
        if k<=24: return '(%s %s %s)'%(r.choice(['.a','.b','.[0]','.[]?','.a.b','.[1:]','(.a,.b)','.c','.[]?|.a?','..','.a[0]',s.path(d)]),r.choice(['=','|=','+=','-=','*=','//=','|=','=']),E())
        if k==25: return '(label $l%d | (%s))'%(d,E().replace('empty','break $l%d'%d))
        if k==26: return '"x\\(%s)y"'%E()
        if k==27: return '@%s%s'%(r.choice(['json','text','csv','tsv','html','uri','sh','base64','base64d']),r.choice(['',' "<\\(%s)>"'%E()]))
        if k==28: return r.choice(['path(%s)','del(%s)','[paths(%s)]','pick(%s)','[path(%s)]'])%s.path(d)
        if k==29: return r.choice(['map(%s)','select(%s)','sort_by(%s)','group_by(%s)','unique_by(%s)','min_by(%s)','max_by(%s)','with_entries(%s)','map_values(%s)','any(%s)','all(%s)','first(%s)','last(%s)','isempty(%s)','[limit(2;%s)]','[skip(1;%s)]','walk(%s)','add(%s)','error(%s)','[recurse(%s;.!=null)]|.[:5]'.replace(';.!=null','|numbers|select(.<5)|.+1'),'nth(1;%s)','in(%s)','inside(%s)','to_entries|map(%s)','[.[]?|%s]','index(%s)','indices(%s)','has(%s)','contains(%s)','join(%s)','ltrimstr(%s)','startswith(%s)','split(%s)','test(%s)','[match(%s;"g")]','flatten(%s)','range(%s)|select(.>90)','bsearch(%s)','setpath(["a"];%s)','setpath(%s;1)','getpath(%s)','delpaths([%s])','IN(%s)','INDEX(%s)','splits(%s)','sub("a";%s)','gsub("(?<x>[a-z])";%s)','strftime(%s)','tojson|fromjson|%s','debug(%s)','input_line_number|%s'])%E()
        return r.choice(['length','keys','keys_unsorted','values','to_entries','from_entries','add','any','all','flatten','floor','sqrt','tostring','tonumber','type','sort','unique','reverse','min','max','not','empty','error','ascii_downcase','ascii_upcase','explode','implode','tojson','fromjson','transpose','tostream','[tostream]|fromstream(.[])','first','last','arrays','objects','scalars','strings','numbers','nulls','booleans','iterables','trim','abs','toboolean','utf8bytelength','[splits(", *")]','ltrimstr("a")','@base64','infinite','nan','isnan','isinfinite','isnormal','combinations','todate','fromdate','gmtime','mktime','[limit(3;.[]?)]','tojson','round','ceil','env|type','$__loc__','[..]','paths','halt_error','getpath(["a","b"])','ascii','[.[]?]','-(.)','tostring','capture("(?<x>[a-z])")','[scan("[a-z]")]'])


ATOMS = ['a', 'b', 'c', 'A', 'x', '1', '_', 'é', 'S', 'k', ' ', '-', '\\.', '\\d', '\\w', '\\s', '\\D', '\\W', '\\S', '.', '[ab]', '[^a]', '[a-c]', '[[:alpha:]]', '[^[:digit:]]', '[\\w-]', '[é-ü]', '\\p{L}', '\\p{Lu}', '\\P{L}', '\\b', '^', '$', '\\A', '\\z', '\\Z', '\\n', '\\t', '\\x61', '(?i)', '[]a]', '[a\\]]', '日', '😀', '(?<=a)', '(?<![bc])', '(?=b)']


def pattern(r, d=0):
    k = r.random()
    if d > 3 or k < .45:
        return r.choice(ATOMS)
    if k < .62:
        return pattern(r, d + 1) + pattern(r, d + 1)
    if k < .75:
        return r.choice(['a', '.', 'b', '[ab]', '\\w', '(a|b)', '(?:ab)', '(?<n>c|x)', '\\d', '[^a]', 'é']) + r.choice(['*', '+', '?', '*?', '+?', '??', '*+', '++', '{2}', '{1,2}', '{0,1}?', '{2,}', '{,2}'])
    if k < .83:
        return pattern(r, d + 1) + '|' + pattern(r, d + 1)
    return r.choice(['(%s)', '(%s)', '(?:%s)', '(?<n>%s)', '(?<m>%s)', '(?=%s)', '(?!%s)', '(?>%s)', '(?i:%s)']) % pattern(r, d + 1)


LETTERS = ['a','b','c','A','x','1','_','é','É','ß','ss','S','s','K',' ','-','.','\n','\t','日','😀','ab','aab','a.b','abc']
FLAGS = ['','','g','g','gi','i','x','gx','s','gs','m','gm','p','n','gn','l','gl','gin']


def PREPARE(folder):
    rng = random.Random(9)
    writer = Writer(rng)
    put = lambda name, text: open(os.path.join(folder, name), 'wb').write(text if isinstance(text, bytes) else text.encode('utf-8', 'surrogatepass'))
    for k in range(INPUTS):
        put(f'in{k}', rng.choice([' ', '\n', '\n']).join(writer.value() for _ in range(rng.choice([1, 1, 2, 3]))) + rng.choice(['', '\n']))
    for k, (_, text) in enumerate(MANUAL):
        put(f'man{k}', text)
    for k, text in enumerate(BROKEN):
        put(f'bad{k}', text)
    for k, text in enumerate([b'"\xff\xc3x"', b'"\xf0\x80\x80\x80z"', b'"\xe2\x82Az"', b'\xef\xbb1', b'["\xed\xa0\x80"]']):
        put(f'bytes{k}', text)
    put('program', '. as $x # a comment \\\nthat goes on\n| [$x]\n')
    os.mkdir(os.path.join(folder, 'lib'))
    os.mkdir(os.path.join(folder, 'lib', 'sub'))
    os.mkdir(os.path.join(folder, 'lib', 'twice'))
    put('lib/m.jq', 'module {"name":"m","v":1};\nimport "sub/n" as n;\nimport "data" as $d;\ndef inc: . + 1;\ndef two: n::twice;\ndef data: $d;\ndef dd: $d::d;\n')
    put('lib/sub/n.jq', 'def twice: . * 2; def hid: inc2; def inc2: 5;')
    put('lib/data.json', '{"k":1} [2]')
    put('lib/bad.jq', 'def broken: foo;')
    put('lib/syn.jq', 'def syn: 1 +;')
    put('lib/twice/twice.jq', 'def x: 1;')
    put('deep', '[' * 9999 + ']' * 9999)
    put('nested', '[' * 300 + ']' * 300)
    put('deeper', '[' * 10001 + ']' * 10001)
    put('many', ''.join('{"id":%d,"name":"n%d","tags":["a","b"],"v":%s}\n' % (k, k % 97, k / 8) for k in range(5000)))


def random_case(rng):
    if rng.random() < .25:
        what = rng.choice(['[match($p;$f)]', '[match($p;$f)]', 'test($p;$f)', 'gsub($p;"<\\(.)>";$f)', '[scan($p;$f)]', 'split($p;$f)', 'sub($p;"-";$f)'])
        text = ''.join(rng.choice(LETTERS) for _ in range(rng.randrange(8)))
        return ['-nc', '--arg', 'p', pattern(rng, 1), '--arg', 'f', rng.choice(FLAGS), '--arg', 's', text, '$s|' + what]
    names = [f'in{rng.randrange(INPUTS)}' for _ in range(rng.choice([1, 1, 1, 2]))]
    if rng.random() < .1:
        names.append(rng.choice(['missing', f'bad{rng.randrange(len(BROKEN))}', f'bad{rng.randrange(len(BROKEN))}']))
    options = rng.choice([['-c']] * 6 + [['-r'], ['-cS'], ['-nc'], ['-sc'], ['-ce'], ['-j'], ['-ac'], ['-cR'], ['--tab'], ['-c', '--stream'], ['-Cc'], ['-C'], ['--indent', '3'], ['-c', '--stream-errors'], ['-Rs'], ['-c', '--seq'], ['--raw-output0']])
    return ['TZ=America/New_York', *options, '--', Writer(rng).expression(), *names]


CHECKS = [['TZ=America/New_York', '-nc', '--', entry[0]] for entry in SEEN if len(entry) == 1]
CHECKS += [['TZ=UTC', '-c', '--', entry[0], f'man{k}'] for k, entry in enumerate(MANUAL)]
CHECKS += [[*options, '.', name] for name in [f'bad{k}' for k in range(len(BROKEN))] + [f'bytes{k}' for k in range(5)] for options in (['-c'], ['-c', '--stream'], ['-c', '--seq'], ['-cR'], ['-c', '--stream-errors'])]
CHECKS += [['-c', '.', 'deep'], ['-c', '.', 'deeper'], ['.', 'nested'], ['-c', 'tojson|fromjson|length', 'deep'], [], ['-c'], ['.', '/nope'], ['.', 'in0', 'nope', 'in1'], ['.', '.'], ['-n', '--arg', 'a'], ['--arg', 'a', 'b', '$a', 'in0'], ['--argjson', 'a', '{', '$a'], ['-nc', '--args', '$ARGS', 'a', 'b'], ['-nc', '$ARGS', '--jsonargs', '1', '{}'], ['-n', '$ARGS', '--jsonargs', '1', '{'],
           ['-nc', '[$x]', '--slurpfile', 'x', 'in3'], ['-n', '$x', '--rawfile', 'x', 'program'], ['-n', '$x', '--slurpfile', 'x', 'nope'], ['-n', '$x', '--slurpfile', 'x', 'bad0'], ['-f', 'program', 'in0'], ['-f', 'nope', 'in0'], ['-c', '-f', 'program', 'in0', 'in1'], ['-n', '--tab', '[1]'], ['-n', '--indent'], ['-n', '--indent', 'x', '1'], ['-n', '--indent', '8', '1'], ['-n', '--indent', '0', '[1,{"a":2}]'],
           ['-n', '--indent', '7', '[1,{"a":2}]'], ['-n', '--indent', '-1', '[1]'], ['-z', '.'], ['--foo', '.'], ['-nfoo'], ['-L'], ['-n', '{}|halt_error'], ['-n', '"x"|halt_error(3)'], ['-n', '1,halt,2'], ['-e', '.a?', 'in0', 'in1'], ['-ne', 'null'], ['-ne', 'empty'], ['-n', '[inputs]', '-c', 'in0', 'in1'], ['-n', 'input,input,input', 'in0'], ['-c', '[., input_line_number]', 'in0', 'in1', 'in2'],
           ['JQ_COLORS=4;31:0;32:1', '-nC', '[null,false,true,1,"a",{"a":1}]'], ['JQ_COLORS=x', '-nC', '[null,1]'], ['JQ_COLORS=1:2:3:4:5:6:7:8:9', '-nC', '[null,{"a":1}]'], ['-c', '-'], ['.', '<plain.txt'], ['-R', '.', '<plain.txt'], ['-Rs', '.', '|crlf.txt'], ['-R', '.', '<random.bin'], ['.', '>full', 'in0'], ['-V'],
           ['-c', '.name', 'many'], ['-c', 'select(.id % 7 == 0) | {id, t: .tags[1]}', 'many'], ['-c', '-n', 'reduce inputs as $x ({}; .[$x.name] += $x.v)', 'many'], ['-s', 'map(.v) | add', 'many'], ['-c', '-s', 'group_by(.name) | map({n: .[0].name, c: length})', 'many'], ['-S', '.', 'many'], ['-c', '-n', '[limit(3; inputs)]', 'many'], ['-r', '[.id, .name] | @csv', 'many'], ['-c', '--stream', '.', 'many'],
           ['-n', 'def f: if . > 300000 then . else .+1 | f end; 0 | f'], ['-n', '[range(100000)] | length'], ['-n', 'reduce range(100000) as $i ([]; . + [$i]) | length'], ['-n', 'reduce range(20000) as $i ({}; .["\\($i)"] = $i) | length'], ['-n', 'last(range(300000))'], ['-n', '[range(1000) | tostring] | join(",") | length'], ['-n', 'reduce range(50000) as $i (""; . + "x") | length']]
CHECKS += [['HOME=/nowhere', '-nc', '-L', 'lib', program] for program in ['import "m" as m; 1|m::inc', 'include "m"; 1|inc,two', 'import "m" as m; m::data,m::dd', 'import "data" as $x; $x,$x::x', 'import "m" as m; inc', 'import "bad" as b; 1', 'import "nope" as b; 1', 'import "twice" as b; b::x', '"m"|modulemeta', '"nope"|modulemeta', 'include "m"; def inc: 9; inc', 'import "m" as a; import "m" as b; 1|a::inc,b::inc',
           'import "a\\(1)" as m; 1', 'import "m" as m; m::nope', 'include "sub/n"; include "m"; 3|twice', 'import "m" as m {search:"./lib"}; 1|m::inc', 'import "./m" as m; 1|m::inc', 'import "x" as x; import "y" as y; foo']]
READS_ONLY = True
BENCH = [['.', '{logs}'], ['-c', '.', '{logs}'], ['.message.content[0].name', '{logs}'], ['-c', '[.message.content[] | select(.type == "tool_use") | .name]', '{logs}'], ['-r', '.message.content[0].input.command | ascii_upcase', '{logs}']]
