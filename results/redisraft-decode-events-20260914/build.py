"""Offline isolated-container build using the original sources plus six overlays."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess

source,target,out=Path('/workspace'),Path('/Fuzzing'),Path('/output')
build=out/'build';build.mkdir(exist_ok=False)
copied={}
files=list((source/'redisraft-fuzzing').glob('*.go'))
files += [source/'redisraft-fuzzing'/n for n in ('go.mod','go.sum')]
rr=source/'redis-instrumented/redisraft'
files.append(rr/'CMakeLists.txt')
for sub in ('src','deps/raft/src','deps/raft/include','deps/test_network'):
    files.extend(p for p in (rr/sub).rglob('*') if p.is_file() and (p.suffix in ('.c','.h') or p.name=='CMakeLists.txt'))
for path in files:
    relative=path.relative_to(source)
    overlay=out/'overlay-final'/relative
    selected=overlay if overlay.exists() else path
    dest=target/relative;dest.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(selected,dest)
    copied[str(relative)]=hashlib.sha256(dest.read_bytes()).hexdigest()
(build/'source-sha256.json').write_text(json.dumps(copied,indent=2)+'\n')
commands=[]
def run(name,args,cwd):
    print('Starting',name,flush=True)
    commands.append(dict(name=name,args=args,cwd=str(cwd)))
    (build/'commands.json').write_text(json.dumps(commands,indent=2)+'\n')
    with (build/(name+'.log')).open('w') as log:
        subprocess.run(args,cwd=cwd,stdout=log,stderr=subprocess.STDOUT,check=True,
                       env={**os.environ,'GOPROXY':'off'})
    print('Passed',name,flush=True)
go=target/'redisraft-fuzzing'
shutil.copyfile(out/'local_collector_test.go',go/'local_collector_test.go')
run('go-test',['go','test','./...'],go)
run('go-build',['go','build','-o','redisraft-fuzzing','.'],go)
rr=target/'redis-instrumented/redisraft';net=rr/'deps/test_network'
run('transport-build',['gcc','-Wall','-Wextra','-Werror','-Wno-discarded-qualifiers',
                      '-I'+str(net),'-I/usr/local/include',str(out/'transport_test.c'),str(net/'receipts.c'),
                      '-pthread','-o','/tmp/local-transport-test'],net)
run('transport-test',['python3',str(out/'transport_test.py')],out)
run('cmake',['cmake','-S',str(rr),'-B',str(rr/'build'),'-DCMAKE_BUILD_TYPE=RelWithDebInfo'],rr)
run('module-build',['cmake','--build',str(rr/'build'),'--target','redisraft','-j4'],rr)
(build/'build.json').write_text(json.dumps(dict(status='complete',commands=commands,
    binary_sha256={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in
                   (go/'redisraft-fuzzing',rr/'redisraft.so',target/'redis-instrumented/bin/redis-server')}),indent=2)+'\n')
print('Build complete',flush=True)
