"""Wait for the bounded collector, freeze/label its cohort, then run paired analyses."""
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
BASE = Path(__file__).resolve().parent
PILOT = BASE/'pilot-30min-20260914'
PROCESSED = PILOT/'processed'
env = {**os.environ, 'PYTHONPATH':str(ROOT/'.venv/Lib/site-packages'),
       'GIT_CONFIG_COUNT':'1', 'GIT_CONFIG_KEY_0':'safe.directory', 'GIT_CONFIG_VALUE_0':str(ROOT)}
record = dict(status='waiting_for_collection', started_at=datetime.now(timezone.utc).isoformat(),commands=[])
path = PILOT/'pipeline.json'
if path.exists():
    raise FileExistsError(path)

def save():
    path.write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8')

def run(name, args):
    command = [sys.executable, *map(str,args)]
    record.update(status=name)
    record['commands'].append(dict(name=name,command=command))
    save()
    print('Starting',name,flush=True)
    with (PILOT/(name+'.log')).open('w',encoding='utf-8') as log:
        subprocess.run(command,cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT,check=True)

save()
try:
    while True:
        try:
            config = json.loads((PILOT/'config.json').read_text())
        except json.JSONDecodeError:
            time.sleep(1)
            continue
        if config['status']=='failed':
            raise RuntimeError('Collection failed; inspect config and preserved logs')
        if config['status']=='collected_pending_validation' and 'finished_at' in config:
            break
        time.sleep(2)
    run('prepare', [BASE/'prepare_pilot.py','--raw',PILOT,'--out',PROCESSED])
    n = json.loads((PROCESSED/'validation.json').read_text())['retained']
    run('label',[ROOT/'scripts/label_redisraft_directory.py','--input',PROCESSED/'cohort',
        '--out',PROCESSED/'labels','--expected-count',n,'--run-id',0])
    record['status']='paired_extraction'
    jobs=[]
    for mode,workers in [('network',1),('all',3)]:
        command=[sys.executable,str(BASE/'run_local_capture.py'),'--data-dir',str(PROCESSED/'cohort'),
            '--labels',str(PROCESSED/'labels/scenarios.jsonl'),'--out',str(PROCESSED/mode),
            '--receiver','--receipt-validation',str(PROCESSED/'validation.json'),
            '--max-comparisons','2','--workers',str(workers)]
        record['commands'].append(dict(name=mode,command=command,RR_LOCAL_MODE=mode))
        log=(PILOT/(mode+'.log')).open('w',encoding='utf-8')
        process=subprocess.Popen(command,cwd=ROOT,env={**env,'RR_LOCAL_MODE':mode},
            stdout=log,stderr=subprocess.STDOUT)
        jobs.append((mode,process,log))
    save()
    failures=[]
    for mode,process,log in jobs:
        code=process.wait()
        log.close()
        if code:failures.append((mode,code))
    if failures:raise RuntimeError(str(failures))
    run('analyze',[BASE/'analyze_pilot.py','--base',PROCESSED,'--out',PROCESSED/'analysis'])
    record.update(status='complete',finished_at=datetime.now(timezone.utc).isoformat())
    print('Pilot analysis complete',flush=True)
except BaseException as error:
    record.update(status='failed',error=repr(error),finished_at=datetime.now(timezone.utc).isoformat())
    raise
finally:
    save()
