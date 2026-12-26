"""C-locale awk programs over byte streams, generated records and named inputs."""
import os
import random

READS_ONLY = True


def PREPARE(folder):
    with open(os.path.join(folder, 'quoted.csv'), 'wb') as out:
        out.write(b'a,"x,y","say ""yes"""\r\n1,"two\r\nlines",3\n\n,\n"",,end\n')
        out.write(b'last,"' + b'a'*65530 + b'\n\xff\0""b",4')
    rng = random.Random(291)
    with open(os.path.join(folder, 'tabs.txt'), 'wb') as out:
        out.write(b'a\tb\tc\n\t\n')
    with open(os.path.join(folder, 'sales'), 'wb') as out:
        for _ in range(120):
            out.write(b'%s %d %d\n' % (rng.choice([b'pear', b'apple', b'banana']), rng.randint(-30,80), rng.randrange(15)))
    with open(os.path.join(folder, 'code.awk'), 'wb') as out:
        out.write(b'# fields\nBEGIN { OFS=":" }\nNF {print NR, $1, $NF}\nEND{print NR}\n')
    with open(os.path.join(folder, 'rows'), 'wb') as out:
        out.write(b'01 1 1.23\n0 +0 -.25\n1e2 -.5 12tail\n  \n\n3 4 5')


INPUTS = ['plain.txt', 'fields.txt', 'empty.txt', 'no_newline.txt', 'only_newlines.txt',
          'one_newline.txt', 'new\nline.txt', 'with space.txt', 'tabs.txt', 'bad_utf8.txt',
          'nul.txt', 'rows', 'sales', 'repeat.txt', 'spaces.txt']
PROGRAMS = [
    '1', '{print}', '{print $1}', '{print $NF}', '{print NR,NF,$0}', 'NF', '!NF',
    'NR%2==0', 'NR==1,NR==3', '/a/', '!/a/', '/^a/ || /x$/', '$1 ~ /[[:digit:]]/',
    'length($0)>2 {print substr($0,2,3)}', '{print toupper($1),tolower($NF)}',
    '{print index($0,"a"),length,$(NF>1?2:1)}', '{x+=NF} END {print NR,x+0}',
    '{sum+=$2} END{print sum}', '{print $1 ":" $2}', 'NF >= 2 && $2+0 > 0',
    '{if (NF) print $1; else print "blank"}', '{for (i=1;i<=NF;i++) print i,$i}',
    'NR < 3 {next} {print NR,$0}', 'NR==3 {exit 7} END{print NR}',
    'BEGIN{OFS="|"; ORS="!"} {print FNR,$1,$NF}', '{print $1==0,$1=="0",$1?$1:"empty"}',
    '{print length($0),$1+0,int($2)}', '{printf "%04d %-8s %d\\n",NR,$1,NF}',
    '{gsub(/[aeiou]/,"_"); print}', '{sub(/a/,"<&>"); print}', '!seen[$0]++',
    '{n=split($0,a,":"); print n,a[1]}', '{print match($0,/a+/),RSTART,RLENGTH}',
]
CHECKS = [[p, 'plain.txt'] for p in PROGRAMS]
CHECKS += [
    [''], ['BEGIN {print "hello"}'], ['BEGIN{print 2+3*4,2^3^2,-2^2,7%4,7/2}'],
    ['BEGIN { print 1/3, 1000000, 1.5, 1e30 }'], ['BEGIN{print x=="",x==0,0=="",0=="0","0"?1:0}'],
    ['BEGIN {print NF,NR,FNR,ARGIND,FILENAME}'], ['BEGIN{print ARGC,ARGV[0],ARGV[1]}','plain.txt'],
    ['BEGIN{exit 4} END{print NR}'], ['BEGIN {x=0;print 1/x}'], ['{'],
    ['1','missing'], ['{print}','folder'], ['-f','missing'], ['-f','code.awk','plain.txt','fields.txt'],
    ['-e','BEGIN{print 42}', '-e', 'END {print NR}', 'plain.txt'],
    ['-F:', '{print $1,$3,NF}', 'fields.txt'], ['-F','[ :]+','{print NF,$1,$NF}','fields.txt'],
    ['-F','', '{print NF, $1, $NF}','bad_utf8.txt'], ['-v','n=2','NR>n','plain.txt'],
    ['-v','OFS=:','{print FNR, $1, NF}', 'plain.txt', 'empty.txt', 'fields.txt'],
    ['BEGIN{print x} {print x} END{print x}','x=before','plain.txt','x=after'],
    ['{print NR,FNR,ARGIND,FILENAME}','plain.txt','-','fields.txt','|no_newline.txt'],
    ['1','|bad_utf8.txt'], ['1','<nul.txt'], ['1','-','-','|plain.txt'], ['1','long.txt'],
    ['1','--not-a-file'], ['BEGIN{print "x"}','>full'], ['--','1','-dash.txt'],
    ['{print length,$1,$NF}', 'long.txt'], ['{print $1+0,$2+0,$3+0}', 'rows'],
    ['{s[$1]+=$2*$3} END{print s["apple"],s["pear"],s["banana"]}', 'sales'],
    ['{if($2<0)next; sum+=$2; n++} END{printf "%d %.3f\\n",n,sum/n}','sales'],
    ['BEGIN{FS=":";OFS="|"} {$2=toupper($2); print $0}', 'fields.txt'],
    ['BEGIN{RS=":"} {print NR,$0}', 'fields.txt'], ['BEGIN{RS=""} {print NF,$0}', 'plain.txt'],
    ['BEGIN{for(i=0;i<6;i++){if(i==2)continue;if(i==5)break;print i}}'],
    ['BEGIN{i=3;while(i)print i--}'], ['BEGIN{print sprintf("%.2f:%s",1.25,"abc")}'],
    ['BEGIN{print length("a\\0b"), substr("abc",0,2)}'],
    ['{a[$1]++; print ($1 in a); delete a[$1]; print ($1 in a)}','sales'],
]


CHECKS += [
    ['-b','--field-separator=:', '--assign=OFS=,', '--source={print $2,$1}', 'fields.txt'],
    ['--characters-as-bytes','--file=code.awk','bad_utf8.txt'],
    ['-F','[ ,:]+','-v','v=01','-e','BEGIN {print v+1,v=="01"}','-f','code.awk','--','fields.txt'],
    ['-v','FS=:', '-v','OFS=\\t','{print $2,$NF}', 'fields.txt'],
    ['BEGIN{print ARGC,ARGV[0],ARGV[1],ARGV[2]} {print FILENAME,FNR,NR,ARGIND,RT}', 'plain.txt','no_newline.txt'],
    ['BEGINFILE{print FILENAME,FNR,NF,NR} ENDFILE{print FILENAME,FNR,NF,NR}', 'plain.txt','empty.txt','rows'],
    ['BEGIN{print RLENGTH,RSTART,SUBSEP,CONVFMT,OFMT}'],
    ['BEGIN{print 2**3,0xff,012}'], ['BEGIN{print 2%0}'], ['BEGIN{print x()}'],
    ['{print 2/0}', 'plain.txt'], ['{print $-1}', '|plain.txt'], ['BEGIN{NF=-1}'],
    ['BEGIN{next}'], ['BEGIN{print 1+}'], ['BEGIN{print "abc}'], ['BEGIN{printf "%d"}'],
    ['BEGIN {print 1;exit -1}'], ['BEGIN {print int(-2.5),sqrt(81),sin(0),cos(0),atan2(0,1),exp(0),log(1)}'],
    ['function sq(n) {return n*n} {print sq(NF)}', 'plain.txt'],
    ['function fact(n) {if(n<=1) return 1; return n*fact(n-1)} BEGIN{print fact(8)}'],
    ['BEGIN{ i=1; do {print i; i++} while (i<4) }'],
    ['BEGIN{x=2; print x++,++x,--x,x--; x^=2; x*=5; x/=2; x%=3; print x}'],
    ['BEGIN{a[1,2]="ok";print a[1,2],length(a); delete a; print length(a)}'],
    ['BEGIN{a["x"]=1;a["y"]=2;for (k in a) s+=a[k]; print s}'],
    ['BEGIN{for(i=1;i<300;i++)a[i]=i;delete a[3];print length(a),a[1],a[298],(3 in a)}'],
    ['BEGIN{printf "%+05d %.2f %02x %o %c %% %s\\n",3,1.125,15,8,65,"ok"}'],
    ['BEGIN{printf "%*.*f %g %e %.3s\\n",7,3,1.23,0.000002,3.1,"abcd"}'],
    ['BEGIN{print 1,2; print (1+2)*4; print(1,2,3)}'],
    ['BEGIN{print "a" "b",2+3 "x", "x" (2+3)}'],
    ['BEGIN{print substr("abc",-2,1),substr("abc",9),index("abc",""),toupper("aBc")}'],
    ['BEGIN{a=1;b=0;print a || ++b,b; print b && ++a,a}'],
    ['BEGIN{IGNORECASE=1} /A/ {print toupper($0)}','repeat.txt'],
    ['BEGIN{RS="[,:]+";ORS="|"} {print $0,RT}', 'fields.txt'],
    ['BEGIN{RS="\\0";ORS=":"}{print $0}', 'nul.txt'],
    ['BEGIN{FS="";OFS=":"} {print NF,$1,$NF}', 'every_byte.bin'],
    ['BEGIN{FS=":"} {NF=2;print; $5="x"; print NF,$0; $0="1:2:3";print NF,$2}', 'fields.txt'],
    ['{a=$0; n=gsub(/a*/,"X",a);print n,a,$0}', 'repeat.txt'],
    ['{print split($0,a,/[: ]+/),a[1];delete a}', 'fields.txt'],
    ['{if(FNR==2)nextfile; print FNR,FILENAME,$0} END{print NR}', 'plain.txt','repeat.txt'],
    ['BEGIN{FS=":"} $1 !~ /^a/ {print $2}', 'fields.txt'],
    ['{print $1,$2,$NF,NF}', 'plain.txt','missing','fields.txt'],
    ['BEGIN{print "a\\n\\t\\x41\\101"}'],
    ['{print $0}', '|every_byte.bin'], ['{print $0}', '|no_newline.txt'],
    ['{print $0}', '|crlf.txt'], ['{print length($0)}', 'blocks.txt'],
    ['BEGIN{print "done"}','missing'], ['BEGIN{print 1;exit} END{print "end"}','missing'],
    ['BEGIN{print 1/3; OFMT="%.2f"; print 1/3, 7; CONVFMT="%.4f"; print "" (1/3)}'],
    ['BEGIN { print "A"; print "B" } END {print NR}', 'empty.txt'],
]


def random_case(rng):
    flags = rng.choice([[], ['-F:'], ['-F','[ :]+'], ['-F','\\t'], ['-v','OFS=,']])
    program = rng.choice(PROGRAMS)
    if rng.randrange(4) == 0:
        program = 'NR%%%d == %d {print %s,%s}' % (rng.randrange(1,7),rng.randrange(3),
                    rng.choice(['NF','NR','length','FNR']),rng.choice(['$1','$0','$NF','$(1+1)']))
    return flags+['--',program]+rng.choices(INPUTS,k=rng.randrange(1,3))


BENCH = [['{{s+=NF}} END{{print s}}', '{text}'], ['{{print $1}}', '{text}'], ['/error/ {{print NR,$0}}', '{text}']]

CHECKS += [
    ['BEGIN{while((getline x)>0)print x,NR,FNR,NF,FILENAME} END{print NR}', 'plain.txt','empty.txt','rows'],
    ['BEGIN{getline; print NR,FILENAME,NF,$0} {print NR,$0}', 'plain.txt'],
    ['{getline x; print $0,x,NR,FNR,NF}', 'plain.txt','rows'],
    ['BEGIN{while((getline x < "rows")>0) print x,NR,FNR,RT; print close("rows"),close("rows"),ERRNO}'],
    ['BEGIN{getline < "plain.txt";print NR,FNR,NF,$1}'],
    ['BEGIN{print(getline x < "missing"),ERRNO}'],
    ['BEGIN{print "x"; print fflush()}'],
    ['BEGIN{print fflush("bad");print ERRNO}'],
    ['BEGIN{print 1 > "x/no"}'], ['BEGIN{print 1 > ""}'],
    ['BEGIN{print (5>2), (2<1), (3>=1)}'],
    ['BEGIN{print "first"} {print NR,$0; if(NR==2)nextfile} END{print NR}', 'plain.txt','rows'],
]


def redirected(source):
    def play(command, folder):
        import subprocess
        with open(os.path.join(folder, 'out'), 'wb') as target:
            target.write(b'old\n')
        p = subprocess.run([*command, source], cwd=folder, input=b'a 1\nb 2\na 3\n',
                           capture_output=True, timeout=10, env={'LC_ALL':'C','PATH':'/usr/bin'})
        with open(os.path.join(folder, 'out'), 'rb') as target:
            return p.returncode, p.stdout + b'\0' + target.read(), p.stderr
    play.about = source
    return play


SCENARIOS = [redirected(code) for code in [
    'BEGIN{print 1 > "out"; print 2 > "out"; print close("out"), close("out"), ERRNO}',
    '{printf "%d:%s\\n", NR, $1 >> "out"}',
    '{print $2 > "out"} END{print fflush("out"); close("out"); while(getline x < "out") print x}',
    'BEGIN{print "one" > "out"; close("out"); print "two" > "out"}',
]]

CHECKS += [
    ['-k','{print NR,NF,length(RT),$0,$1,$2,$3}', 'quoted.csv'],
    ['--csv','{print split($0,a),a[1],a[2],a[3]}', '|quoted.csv'],
    ['-k','{print split($0,a,","),a[2]}', 'quoted.csv'],
    ['-k','BEGIN{print PROCINFO["CSV"],PROCINFO["FS"],FS,RS}'],
    ['-F:', '-k', '{print NF,$2}', 'quoted.csv'],
    ['-k','-v','RS=:', '{print NR,NF}', 'quoted.csv'],
    ['-k','BEGIN{FS=":"; FS=","; RS="x"} {print $1,$NF}', 'quoted.csv'],
    ['-k','BEGIN{getline < "quoted.csv";print NF,$2}'],
    ['-b','--csv','-v','OFS=:', '-e','{print FNR,NF,$1}', 'empty.txt','quoted.csv','rows'],
]

CHECKS += [
    ['function add(a,k){a[k]++} {add(count,$1)} END{print count["pear"],length(count)}','sales'],
    ['function fill(a){split("a b c",a)} BEGIN{fill(t);print length(t),t[2]}'],
    ['function drop(a,k){delete a[k];return k in a} BEGIN{z[1]=5;print drop(z,1),length(z)}'],
    ['function clear(a){delete a} BEGIN{z[1]=5;clear(z);print length(z)}'],
    ['function copy(a,b){for(k in a)b[k]=a[k]} BEGIN{x[3]=7;x[2]=4;copy(x,y);print y[2],y[3]}'],
    ['function inc(a,b){a[1]++;b[1]++;return a[1]} BEGIN{print inc(z,z),z[1]}'],
    ['function f(a,n){if(n>0)f(a,n-1);a[n]=n*2} BEGIN{f(t,5);print length(t),t[3]}'],
    ['function g(){return x} function f(x){return g()+x} BEGIN{x=9;print f(2),x}'],
    ['function f(n, a){a[n]=n;if(n>0)f(n-1);print n,length(a),a[n]} BEGIN{f(4)}'],
    ['function f(x,y){x=4;y=5} BEGIN{x=8;y=9;f(x,y);print x,y}'],
    ['function f(x,y){print x,y} BEGIN{i=1;f(i,i++);print i}'],
]

CHECKS += [
    ['-v','FIELDWIDTHS=2 1:3 *','{print NF,$1,$2,$3,split($0,a)}','rows','fields.txt'],
    ['-v','FIELDWIDTHS=4 2 1','{print NF,$1,$2,$3}', 'plain.txt'],
    ['BEGIN{FIELDWIDTHS="3 2";print PROCINFO["FS"]} {print NF,$1,$2;FS=FS;print PROCINFO["FS"]}', 'rows'],
    ['-v','FPAT=[[:digit:]]+','{print NF,$1,$2,$3,$NF}', 'rows'],
    ['BEGIN{FPAT="[^:]*"} {print NF,$1,$2,$NF,PROCINFO["FS"]}', 'fields.txt'],
    ['-v','RS=', '-F:', '{print NF,$1,$2,$3,$NF,split($0,a),length(RT)}','fields.txt','rows'],
    ['-v','RS=', '-F[:;]', '{print NF,$1,$2,$NF,split($0,a)}','fields.txt','rows'],
    ['-v','FIELDWIDTHS=3 0:4','1','empty.txt'],
    ['-v','FIELDWIDTHS=1 * 2','1','empty.txt'],
    ['BEGIN{FIELDWIDTHS="x"}'],
    ['BEGIN{print FIELDWIDTHS,FPAT,PROCINFO["FS"]}'],
]

# check.py interprets leading uppercase assignments as environment settings.
# Keep awk source containing comparisons and assignments in the argument list.
CHECKS = [['--', *case] if case and not case[0].startswith('-') and '=' in case[0]
           and case[0].split('=')[0].isupper() else case for case in CHECKS]
