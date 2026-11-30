"""Stratified raw-evidence spot check, seed 20260914; no input mutation."""
import collections
import hashlib
import json
from pathlib import Path
import random
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from src.analysis.redisraft_grammar import SchedulerGrammar
from src.protocols.redisraft_receipts import ReceiverProtocol, read_receipts

BASE = ROOT/'results/redisraft-rq2-fresh-20260913'
OUT = Path(__file__).resolve().parent

def read(p): return json.loads(p.read_text())
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    rng = random.Random(20260914)
    result = dict(seed=20260914,checks=[],source_checks={})
    build = read(ROOT/'redisraft/receiver-logging-run-20260908/build/source-sha256.json')
    for relative in ('redis-instrumented/redisraft/src/redisraft.c','redis-instrumented/redisraft/src/log.c'):
        source = Path('C:/modelfuzz_artifact')/relative
        actual = digest(source)
        result['source_checks'][relative] = dict(sha256=actual,matches_campaign=actual==build[relative])
        assert actual==build[relative]
    grammar = SchedulerGrammar(1,ReceiverProtocol())
    for day in ('08','10'):
        iso = BASE/f'sep{day}-isolation'
        pred = BASE/f'sep{day}-pred'
        meta = read(iso/'metadata.json')
        data = Path(meta['data_dir'])
        rows = {f"run_{r['run']}/iter_{r['iteration']:05d}":r for r in map(json.loads,(iso/'labels.jsonl').open())}
        buckets = collections.defaultdict(list)
        for name,row in rows.items():
            if not row['failure_detected']: buckets['success'].append(name)
            else:
                for finding in row['root_cause_findings']:
                    if finding['role']=='primary': buckets[finding['label']].append(name)
        chosen = sorted({n for key,names in sorted(buckets.items()) for n in rng.sample(names,min(2 if key!='success' else 8,len(names)))})
        wanted = set(chosen)
        saved = {}
        for method,path in [('pred',pred),('iso',iso)]:
            saved[method] = {r['name']:r for r in map(json.loads,(path/'observations.jsonl').open()) if r['name'] in wanted}
        catalogs = {'iso':read(iso/'predicates.json'),'pred':read(pred/'predicates.json')}
        validation = read(iso/'receipt-validation.json')['receipt_sha256']
        for name in chosen:
            row = rows[name]
            for kind in ('log','status.json','model_trace'):
                assert digest(data/row['files'][kind]['member'])==row['files'][kind]['sha256']
            raw = (data/row['files']['log']['member']).read_bytes()
            values = {'PRED '+a.decode()+' '+b.decode()+' '+c.decode() for a,b,c in re.findall(rb'^PRED (\S+) (\S+) ([01])\s*$',raw,re.M)}
            expected = {catalogs['pred'][i] for i in saved['pred'][name]['true']}
            assert values==expected,(day,name,'pred')
            receipt_dir = (data/row['files']['status.json']['member']).with_name(f"tlc_{row['iteration']}.receipts")
            streams = read_receipts(receipt_dir,row['iteration'],validation[str(row['iteration'])])
            truth,observed = grammar.evaluate_streams(streams)
            assert truth=={catalogs['iso'][i] for i in saved['iso'][name]['true']},(day,name,'truth')
            assert observed=={catalogs['iso'][i] for i in saved['iso'][name]['observed']},(day,name,'observed')
            lines = raw.decode(errors='replace').splitlines()
            expression = re.compile(r'ASSERTION FAILED|is not true|raft_recv_requestvote|raft_restore_log|raft_get_last_log_term|LogLoadEntries|handleBeforeSleep|FileWrite|raft_handle_append_cfg_change|raft_get_first_entry_idx|1782:5|crashed by signal|invalidFunctionWasCalled')
            evidence = [{'line':i+1,'text':line} for i,line in enumerate(lines) if expression.search(line)]
            result['checks'].append(dict(day=day,name=name,raw_log=str((data/row['files']['log']['member']).relative_to(ROOT)),
                log_sha256=row['files']['log']['sha256'],failure=row['failure_detected'],
                diagnosis=row['root_cause_findings'],pred_values_verified=len(values),
                iso_truth_and_observed_verified=True,receipts=sum(map(len,streams.values())),evidence=evidence[:30]))
            print(day,name,'verified',flush=True)
        (OUT/'raw-check.json').write_text(json.dumps(result,indent=2)+'\n')
    result['status']='complete'
    (OUT/'raw-check.json').write_text(json.dumps(result,indent=2)+'\n')

if __name__=='__main__': main()
