"""Audit provenance and physical log layout (which is NOT temporal ordering)."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import shutil

BASE = Path(__file__).resolve().parent
ARTIFACT = Path('C:/modelfuzz_artifact')


def sha(data):
    return hashlib.sha256(data).hexdigest()


def save(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True)+'\n',encoding='utf-8')


def main():
    out = BASE/'input-audit'
    out.mkdir(exist_ok=False)
    manifest_path = ARTIFACT/'predicate_instrumentation/predicates.json'
    manifest = json.loads(manifest_path.read_text())['predicates']
    hash_path = ARTIFACT/'results/receiver-logging-run-20260908/build/source-sha256.json'
    hashes = json.loads(hash_path.read_text())
    checks = {}
    for relative in sorted({p['file'] for p in manifest}):
        key = 'redis-instrumented/'+relative
        source = ARTIFACT/key
        raw = source.read_bytes()
        actual = sha(raw)
        assert hashes[key] == actual, key
        destination = out/'build-source'/relative
        destination.parent.mkdir(parents=True,exist_ok=True)
        destination.write_bytes(raw)
        checks[key] = actual
    shutil.copyfile(manifest_path,out/'predicates.json')
    shutil.copyfile(hash_path,out/'source-sha256.json')
    save(out/'source-verification.json',dict(source_files_verified=len(checks), hashes=checks,
         manifest_sha256=sha(manifest_path.read_bytes()), source_manifest_sha256=sha(hash_path.read_bytes()),
         caveat='Compared to the supplied September 8 build source manifest. This is not independent binary-to-source reproducibility proof for either campaign.'))
    needles = ['PRED BRANCH redisraft/src/redisraft.c:1782:5 1',
               'PRED BRANCH redisraft/src/log.c:235:5 1',
               'PRED WHILE redisraft/src/test_network_wrapper.c:407:5 0',
               'PRED BRANCH redisraft/src/util.c:393:5 1',
               'PRED BRANCH redisraft/src/log.c:223:5 1']
    result = {}
    for day,data,labels in [
        ('08',Path('redisraft/receiver-logging-run-20260908/full-25000'),Path('results/redisraft-receiver-labels-v2.3-20260912')),
        ('10',Path('redisraft/full-25000-20260910'),Path('results/redisraft-new-campaign-20260911/labels-v2.3'))]:
        with (labels/'scenarios.jsonl').open(encoding='utf-8') as stream:
            rows = [json.loads(s) for s in stream]
        failing = [r for r in rows if r['failure_detected']]
        counts = {p:Counter() for p in needles}
        examples = {p:{} for p in needles}
        per_scenario = []
        for row in failing:
            path = data/'run'/row['files']['log']['member']
            raw = path.read_bytes()
            assert sha(raw) == row['files']['log']['sha256'],path
            marker = raw.find(b'REDIS BUG REPORT START')
            timing = {}
            for pred in needles:
                index = raw.find(pred.encode())
                category = 'absent' if index<0 else ('no_report_marker' if marker<0 else
                           'before_first_report_marker' if index<marker else 'after_first_report_marker')
                counts[pred][category] += 1
                timing[pred] = category
                if category != 'absent' and category not in examples[pred]:
                    examples[pred][category] = dict(iteration=row['iteration'],log=str(path.resolve()),
                        predicate_line=raw[:index].count(b'\n')+1,
                        report_marker_line=raw[:marker].count(b'\n')+1 if marker>=0 else None,
                        root_cause_findings=row['root_cause_findings'])
            per_scenario.append(dict(iteration=row['iteration'],timing=timing))
        save(out/f'sep{day}-predicate-timing.json',dict(counts={p:dict(c) for p,c in counts.items()},examples=examples,
             caveat='NOT EVENT TIMING. cluster.go concatenates each node stdout before stderr; PRED is written to stderr. Before/after refers only to byte position in the assembled file and cannot establish whether a predicate occurred before the crash, even on the same node.',
             scenarios=per_scenario))
        validation=json.loads((data/'validation-summary.json').read_text())
        result[day]=dict(retained=len(rows),failures=len(failing),passes=len(rows)-len(failing),
                        review_status=dict(Counter(r['review_status'] for r in failing)),
                        root_support=dict(Counter(p for r in failing for p in r['root_cause_labels'])),
                        paper_bug_support=dict(Counter(b for r in failing for b in r['bug_ids'])),
                        original_scenarios=validation['counts']['scenarios'],
                        startup_exclusions=validation['counts']['startup_infrastructure_scenarios'],
                        measurement_exclusions=len(validation['measurement_failures']),
                        data_config=json.loads((data/'config.json').read_text()),
                        labels_sha256=sha((labels/'scenarios.jsonl').read_bytes()))
        print(day,'audited',len(failing),'failing logs',flush=True)
    save(out/'campaigns.json',result)
    save(out/'logging-layout-review.json',dict(
        conclusion='The predicate-timing files count physical file position, not event time. Do not use those counts as evidence of a pre-crash trigger or post-crash consequence.',
        cause='redisraft-fuzzing/cluster.go:393-395 appends stdout then stderr per node. predicate_runtime.c:24 writes PRED observations to stderr.',
        predicate_semantics='Each outcome is printed once per site per process lifetime, using atomic bitwise occurrence flags; no timestamps are attached.',
        causal_limit='The INFO callback source identifies a diagnostic path. Log file order cannot establish pre-failure timing for source predicates.'))
    for relative in ('redisraft-fuzzing/cluster.go', 'redis-instrumented/redisraft/src/predicate_runtime.c',
                     'redis-instrumented/redisraft/src/predicate_runtime.h'):
        target = out/'logging-source'/relative
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes((ARTIFACT/relative).read_bytes())
    save(out/'provenance.json',dict(script_sha256=sha(Path(__file__).read_bytes())))


if __name__=='__main__':
    main()
