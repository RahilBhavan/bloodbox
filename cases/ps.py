"""Run serially. Another comparison in the same PID namespace would appear in the output."""
import subprocess
import sys

IDS = 'pid,ppid,pgid,pgrp,sid,sess,tgid,tid,lwp,spid'
OWNERS = 'uid,euid,ruid,suid,fuid,gid,egid,rgid,sgid,fgid,user,ruser,suser,fuser,group,rgroup,sgroup,fgroup'
SELF = 'state,stat,s,comm,ucmd,ucomm,tty,tname,tt,nlwp,thcount,class,cls,policy,pri,ni,nice,rtprio'
CHECKS = [
    ['-p','1','-o',IDS], ['--pid=1','-o',OWNERS], ['-C','ps','-o',SELF],
    ['-C','ps','-o','args'], ['-Cps','--format=cmd'], ['-C','ps','-o','command'],
    ['-C','ps','-o','comm=NAME','-o','state=S'], ['--no-headers','-C','ps','-o','comm'],
    ['-e','-o','comm'], ['-A','--sort=-comm','-o','comm'], ['-e','-o','user,comm','--delimiter',':'],
    ['-p','1','-o','pid=ID,comm=COMMAND'], ['-p','1','-o','pid:12,comm:24,uid'],
    ['-q','1','-o','pid,comm'], ['--quick-pid=1','-o','comm,pid'], ['1','-o','pid,comm'],
    ['--ppid','0','-o','pid,comm'], ['-p','1','-N','-o','comm'], ['-p','99999999'],
    ['-p','99999999','--no-header'], ['-C','absent'], ['-a'], ['-e','-o','comm','--sort','pid'],
    ['-u','root','-o','comm'], ['-U','0','-o','comm'], ['-G','root','-o','comm'],
    ['-t','?','-o','comm'], ['-C','ps','-L','-o','nlwp,comm'], ['-C','ps','-T','-o','comm'],
    ['-p','0'], ['-p','abc'], ['-p','-3'], ['-p','1,'], ['-o','bad'], ['-o','pid:0'],
    ['-u','no-such-account-demo'], ['-q','1','-p','2'], ['-q','1','--sort=pid'], ['--bad'],
    ['--sort','bad'], ['--sort','pid','--sort','ppid'], ['--delimiter','xx'], ['--cols','0'],
]
CHECKS += [['-C','absent',flag] for flag in ('-f','-F','-j','-L','-T','-Lj','-Lf','-Tf','-jf','u')]
CHECKS += [['-C','ps','-o','comm:1,state'], ['-C','ps','-o','user,group,comm','n'],
           ['-C','ps','-o','comm','-x'], ['-C','ps','-o','comm','-r'], ['-C','ps','-o','user,group,comm','-n'],
           ['-C','ps','-o','args','c'], ['-p','1','-o','pid=Long_identifier,comm=Command'],
           ['-o','pid,comm','1'], ['-C','ps','-o','comm,stat','r'],
           ['-C','absent','-o','stime,start,bsdstart,lstart,start_time,etime,etimes,pcpu,pmem,sz,rss,vsz']]
CHECKS += [[option] for option in ('-p','--pid','-G','-U','-q','-C','-o','--format','--sort','--ppid')]


def random_case(rng):
    options = rng.choice([['-p','1'],['--pid','1'],['--ppid','0'],['-q','1']])
    columns = rng.choices((IDS+','+OWNERS+',comm,tty,tname,ucmd,ucomm').split(','), k=rng.randrange(1,10))
    if rng.randrange(3) == 0:
        columns = [name+'=' for name in columns]
    return [*options,'-o',','.join(columns),*rng.choice([[],['--no-headers'],['--delimiter=|']])]


def controlled(command, folder):
    # Start the child and inspect it inside the same namespace as ps. EOF ends it.
    script = r"""
import subprocess, sys
child = subprocess.Popen([sys.executable, '-c', 'import sys; print(1, flush=True); sys.stdin.read()',
                          'two words', 'one\ntwo', 'x'*2048], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
try:
    assert child.stdout.readline() == b'1\n'
    status = subprocess.call([sys.argv[1], '-p',str(child.pid),'-o','comm,nlwp,tty,args'])
finally:
    child.stdin.close()
    child.wait(timeout=5)
sys.exit(status)
"""
    p = subprocess.run([*command[:-1], sys.executable, '-c', script, command[-1]],
                       cwd=folder, capture_output=True, timeout=10, env={'LC_ALL':'C','PATH':'/usr/bin'})
    return p.returncode, p.stdout, p.stderr


controlled.about = 'live child with spaces, a control character and a long argument'
SCENARIOS = [controlled]
BENCH = [['-e','-o','pid,ppid,comm'], ['-p','1','-o','pid,user,comm'], ['-e','--sort=-pid','-o','pid,stat,comm']]
