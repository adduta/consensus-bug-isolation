"""Fresh schema-v4 collection only; validation/paired analysis are separate stages."""
import argparse
from datetime import datetime,timezone
import json,os,subprocess,time,urllib.request
from pathlib import Path

parser=argparse.ArgumentParser()
parser.add_argument('--episodes',type=int,required=True)
parser.add_argument('--name',required=True)
args=parser.parse_args()
assert args.episodes>0 and args.name.replace('-','').isalnum()
out=Path('/output')/args.name;out.mkdir(exist_ok=False)
run=out/'run';run.mkdir()
server_args=['java','-Xms512m','-Xmx4g','-jar','dist/tla2tools_server.jar',
             '../tlc-controlled-with-benchmarks/tla-benchmarks/Raft/model/RAFT_5_3.tla',
             '-config','../tlc-controlled-with-benchmarks/tla-benchmarks/Raft/model/RAFT_5_3.cfg',
             '-mapperparams','name=raft;abstract']
fuzz_args=['/Fuzzing/redisraft-fuzzing/redisraft-fuzzing','compare','--bench','tlc','-e',str(args.episodes),
           '--runs','1','-w','4','-n','3','-r','5','--horizon','100','-s',str(run),
           '--work-path','/tmp/local-events-'+args.name]
config=dict(status='running',episodes=args.episodes,workers=4,nodes=3,requests=5,horizon=100,
            schema=4,heap='4g',seed=None,started_at=datetime.now(timezone.utc).isoformat(),
            server_command=server_args,fuzzer_command=fuzz_args)
def save():
    (out/'config.json').write_text(json.dumps(config,indent=2)+'\n')
save();server=fuzzer=None
try:
    with (out/'tlc.log').open('w') as s,(run/'_run.log').open('w') as f:
        server=subprocess.Popen(server_args,cwd='/Fuzzing/tlc-controlled',stdout=s,stderr=subprocess.STDOUT)
        deadline=time.monotonic()+240
        while True:
            if server.poll() is not None:raise RuntimeError('TLC startup failed')
            try:
                with urllib.request.urlopen('http://127.0.0.1:2023/health',timeout=2) as r:
                    if r.status==200:break
            except OSError:pass
            if time.monotonic()>deadline:raise RuntimeError('TLC startup timeout')
            time.sleep(1)
        fuzzer=subprocess.Popen(fuzz_args,cwd='/Fuzzing/redisraft-fuzzing',stdout=f,stderr=subprocess.STDOUT,
                                env={**os.environ,'REDISRAFT_RECEIPTS':'1'})
        started=time.monotonic();last=-1
        while fuzzer.poll() is None:
            completed=len(list((run/'0').glob('tlc_*.receipts/manifest.json')))
            checkpoint=completed//max(10,args.episodes//20)
            if checkpoint!=last:
                last=checkpoint;print(completed,'/',args.episodes,'finalized; elapsed',round(time.monotonic()-started,1),flush=True)
            if server.poll() is not None:raise RuntimeError('TLC exited during collection')
            time.sleep(2)
        if fuzzer.returncode:raise RuntimeError('Fuzzer exited '+str(fuzzer.returncode))
    config.update(status='collected_pending_validation',elapsed_seconds=time.monotonic()-started)
except BaseException as error:
    config.update(status='failed',error=repr(error));raise
finally:
    for process in (fuzzer,server):
        if process is not None and process.poll() is None:
            process.terminate()
            try:process.wait(timeout=10)
            except subprocess.TimeoutExpired:process.kill();process.wait()
    config['finished_at']=datetime.now(timezone.utc).isoformat();save()
