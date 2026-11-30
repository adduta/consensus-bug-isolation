"""Continue the existing labelling job, then run both local-event views offline.

One exclusive launch per result directory; stage logs and process IDs are saved.
No collection, container, source mutation, or silent retry is performed.
"""
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import traceback

BASE=Path(__file__).resolve().parent
ROOT=BASE.parents[1]
RAW=Path('C:/modelfuzz_artifact/results/local-events-integration-20260915/isolation_local_events_run_1')
STATE=BASE/'analysis-pipeline.json'
now=lambda:datetime.now(timezone.utc).isoformat()
read=lambda p:json.loads(p.read_text(encoding='utf-8'))


def main():
    with (BASE/'pipeline-launch.lock').open('x') as f:f.write(str(os.getpid()))
    state=dict(status='running',pid=os.getpid(),started_at=now(),stage='waiting_for_existing_labels',commands=[])
    def save():
        state['updated_at']=now()
        temp=STATE.with_suffix('.tmp')
        temp.write_text(json.dumps(state,indent=2)+'\n',encoding='utf-8')
        temp.replace(STATE)
    save()
    env=os.environ.copy()
    env.update(PYTHONPATH=str(ROOT/'.venv/Lib/site-packages'),PYTHONIOENCODING='utf-8',
               GIT_CONFIG_COUNT='1',GIT_CONFIG_KEY_0='safe.directory',GIT_CONFIG_VALUE_0=ROOT.as_posix())
    def execute(name,arguments):
        command=[sys.executable,'-B',*map(str,arguments)]
        record=dict(name=name,command=command,started_at=now())
        state['stage']=name;state['commands'].append(record);save()
        with (BASE/(name+'.stdout.log')).open('x',encoding='utf-8') as stdout, (BASE/(name+'.stderr.log')).open('x',encoding='utf-8') as stderr:
            process=subprocess.Popen(command,cwd=ROOT,env=env,stdout=stdout,stderr=stderr,
                                     creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            record['pid']=process.pid;save()
            while process.poll() is None:
                time.sleep(30);save()
            record.update(exit_code=process.returncode,finished_at=now());save()
            if process.returncode:raise RuntimeError(f'{name} failed; inspect saved stderr')
    try:
        assert read(BASE/'integration-verification.json')['status']=='passed'
        assert read(BASE/'smoke-analysis/verification.json')['status']=='passed'
        while True:
            meta=read(BASE/'labels/metadata.json')
            if meta['status']=='completed':break
            if meta['status']=='failed':raise RuntimeError('Existing labelling job failed: '+str(meta.get('error')))
            time.sleep(30);save()
        audit=read(BASE/'collection-audit.json')
        retained={row['iteration']:row for row in audit['ledger'] if row['retained']}
        seen=set();failures=0
        with (BASE/'labels/scenarios.jsonl').open(encoding='utf-8') as stream:
            for line in stream:
                label=json.loads(line);i=label['iteration'];assert i not in seen;seen.add(i)
                assert i in retained
                for file in label['files'].values():
                    assert retained[i]['artifact_sha256'][file['member']]==file['sha256']
                failures+=label['failure_detected']
        assert seen==set(retained)
        state.update(retained=len(seen),recorded_failures=failures,label_artifact_hashes_match_collection=True);save()
        for view in ('restoration','read-decode'):
            execute(view,[ROOT/'scripts/redisraft_isolation.py','--data-dir',RAW/'run',
                '--labels',BASE/'labels/scenarios.jsonl','--out',BASE/view,'--receiver',
                '--receipt-validation',BASE/'validation.json','--local-events',view,
                '--max-comparisons','2','--workers','3','--save-observations',
                '--observations-gzip','--progress-every','100'])
            execute(view+'-analysis',[BASE/'analyze_run.py','--run',BASE/view,'--out',BASE/(view+'-analysis')])
        comparison={view:read(BASE/(view+'-analysis')/'results.json') for view in ('restoration','read-decode')}
        for filename in ('cohort.jsonl','labels.jsonl','receipt-validation.json'):
            assert hashlib.sha256((BASE/'restoration'/filename).read_bytes()).digest()==hashlib.sha256((BASE/'read-decode'/filename).read_bytes()).digest()
        with (BASE/'comparison.json').open('x',encoding='utf-8') as f:json.dump(comparison,f,indent=2)
        with (BASE/'final-results.json').open('x',encoding='utf-8') as f:
            json.dump(dict(status='analysis_complete_pending_interpretation',cohort=dict(attempted=audit['attempted'],retained=len(seen),recorded_failures=failures,collection_excluded=audit['excluded']),
                variants={view:dict(summary=r['summary'],partition=r['partition'],excluded_from_partition=r['excluded_from_partition'],top_predicates=r['selected'][:5]) for view,r in comparison.items()},
                paired_cohorts_and_labels_identical=True,raw_data_unchanged=True),f,indent=2)
        state.update(status='complete',finished_at=now());save()
    except BaseException as error:
        state.update(status='failed',error=repr(error),traceback=traceback.format_exc(),failed_at=now());save()
        raise


if __name__=='__main__':main()
