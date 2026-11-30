"""Run the fixed two-arm audit; optionally wait for bounded collection to finish."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

BASE=Path(__file__).resolve().parent
ROOT=BASE.parents[1]
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--base',type=Path,required=True)
parser.add_argument('--raw',type=Path)
parser.add_argument('--workers',type=int,default=3)
args=parser.parse_args()
out=args.base.resolve()
record_path=(args.raw.resolve() if args.raw else out)/'analysis-pipeline.json'
if record_path.exists():raise FileExistsError(record_path)
record=dict(status='starting',started_at=datetime.now(timezone.utc).isoformat(),commands=[])
env={**os.environ,'GIT_CONFIG_COUNT':'1','GIT_CONFIG_KEY_0':'safe.directory',
     'GIT_CONFIG_VALUE_0':ROOT.as_posix(),'PYTHONIOENCODING':'utf-8'}


def save():
    record_path.write_text(json.dumps(record,indent=2)+'\n')


def run(name,arguments,extra=None):
    command=[sys.executable,*map(str,arguments)]
    record.update(status='running',step=name)
    record['commands'].append(dict(name=name,command=command,environment=extra or {},
                                   started_at=datetime.now(timezone.utc).isoformat()))
    save()
    print('Starting',name,flush=True)
    with (record_path.parent/(name+'.log')).open('x',encoding='utf-8') as stream:
        subprocess.run(command,cwd=ROOT,env={**env,**(extra or {})},stdout=stream,
                       stderr=subprocess.STDOUT,check=True)
    record['commands'][-1]['finished_at']=datetime.now(timezone.utc).isoformat()
    save()
    print('Finished',name,flush=True)


try:
    save()
    if args.raw:
        raw=args.raw.resolve()
        record['status']='waiting_for_collection';save()
        while True:
            config=json.loads((raw/'config.json').read_text())
            if 'finished_at' in config:break
            time.sleep(5)
        if config['status']!='collected_pending_validation':
            raise RuntimeError('Collection did not finish normally: '+str(config))
        run('prepare',[BASE/'prepare_pilot.py','--raw',raw,'--out',out])
        count=json.loads((out/'validation.json').read_text())['retained']
        run('label',[ROOT/'scripts/label_redisraft_directory.py','--input',out/'cohort',
                    '--out',out/'labels','--expected-count',count,'--run-id',0])
    # These are dependencies of the native adapter, beyond its own snapshot.
    provenance={}
    for name in ('local_v5.py','analyze_pilot.py','experiment.json','run_analysis.py'):
        source=BASE/name
        shutil.copyfile(source,out/(name+'.snapshot'))
        provenance[name]=hashlib.sha256(source.read_bytes()).hexdigest()
    (out/'analysis-source-hashes.json').write_text(json.dumps(provenance,indent=2)+'\n')
    for mode in ('network','all'):
        run(mode,[BASE/'run_local_capture.py','--data-dir',out/'cohort','--labels',out/'labels/scenarios.jsonl',
            '--out',out/mode,'--receiver','--receipt-validation',out/'validation.json',
            '--max-comparisons',2,'--workers',args.workers],{'RR_LOCAL_MODE':mode})
    run('compare',[BASE/'analyze_pilot.py','--base',out,'--out',out/'analysis'])
    record.update(status='complete',finished_at=datetime.now(timezone.utc).isoformat())
    save()
except BaseException as error:
    record.update(status='failed',error=repr(error),finished_at=datetime.now(timezone.utc).isoformat())
    save()
    raise
