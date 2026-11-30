"""Compare both established PRED policies with the identical full ISOLATION cohort."""
from collections import Counter
from datetime import datetime, timezone
import importlib.util
import json
import math
from pathlib import Path
import shutil
import sys

import numpy as np

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[2]
sys.path.insert(0, str(ROOT))


def module(name, relative):
    spec = importlib.util.spec_from_file_location(name, ROOT/relative)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


pilot = module('pred_pilot_checks', 'results/redisraft-decode-events-20260914/compare_pred_pilot.py')
a = pilot.a
from src.analysis.rq2_metrics import partition_metrics, fscore


def main():
    out = BASE/'analysis'
    out.mkdir(exist_ok=False)
    inputs = a.read(BASE/'input-verification.json')
    assert inputs['status'] == 'passed'
    current = a.load_run(BASE/'pred-current')
    assert len(current['names']) == 24968 and int((~current['success']).sum()) == 2618
    isolation_path = Path(inputs['isolation_reference'])
    isolation = a.read(isolation_path/'analysis/results.json')
    assert a.read(isolation_path/'completion-audit.json')['status'] == 'passed'
    for filename in ('cohort.jsonl','labels.jsonl'):
        assert a.sha(BASE/'pred-current'/filename) == a.sha(isolation_path/'run'/filename), filename
    print('Identical cohort and labels verified; replaying site-observed PRED.', flush=True)
    site = a.site_replay(current, BASE/'pred-site-observed')
    gold, excluded = a.partition_labels(current)
    assert len(gold) == 1609 and excluded == isolation['excluded_from_partition']
    variants = [('pred-current',current), ('pred-site-observed',site)]
    selections = {name:pilot.verify_selection(run,name=='pred-site-observed') for name,run in variants}
    # Keep witnesses only for actual selected memberships, not every occurrence.
    wanted = {}
    for variant,run in variants:
        for selection,group in zip(selections[variant],run['groups']):
            for name in group['members']:
                wanted.setdefault(name,set()).add(selection['predicate'])
    catalog_lookup = {feature:i for i,feature in enumerate(current['catalog'])}
    raw_witnesses = {}
    raw_root = Path(inputs['dataset'])
    for i,row in enumerate(current['rows']):
        name = current['names'][i]
        path = raw_root/row['files']['log']['member']
        raw = path.read_bytes()
        import hashlib
        assert hashlib.sha256(raw).hexdigest() == row['files']['log']['sha256']
        found = set()
        for line_no,line in enumerate(raw.splitlines(),1):
            if not line.startswith(b'PRED '):
                continue
            tokens = line.split()
            if len(tokens)!=4 or tokens[-1] not in (b'0',b'1'):
                continue
            feature = b' '.join(tokens).decode('ascii')
            assert feature in catalog_lookup, feature
            found.add(catalog_lookup[feature])
            if feature in wanted.get(name,set()):
                raw_witnesses.setdefault((name,feature),dict(path=str(path),line=line_no,text=feature))
        assert found == set(np.flatnonzero(current['truth'][i])), name
        if (i+1)%5000 == 0:
            print(f'Independent raw PRED audit {i+1}/24968',flush=True)
    manifest = a.read(BASE/'predicates-manifest.json')['predicates']
    site_lookup = {f"PRED {s['kind']} {s['file']}:{s['line']}:{s['column']}":s for s in manifest}
    source_audit = inputs['sources']
    for source in source_audit.values():
        assert a.sha(Path(source['path'])) == source['sha256']
    comparisons = {}
    checks = {}
    arrays = a.label_arrays(current)
    csv_rows = []
    witnesses = []
    name_index = {name:i for i,name in enumerate(current['names'])}
    for variant,run in variants:
        selected = selections[variant]
        metrics = partition_metrics([g['members'] for g in run['groups']],gold)
        metrics['bcubed']['f0_5'] = fscore(metrics['bcubed']['precision'],metrics['bcubed']['recall'],.5)
        checks[variant] = pilot.check_partition(run['groups'],gold,metrics)
        for selection,group in zip(selected,run['groups']):
            entry = site_lookup[selection['predicate'].rsplit(' ',1)[0]]
            source = Path(source_audit[entry['file']]['path'])
            lines = source.read_text(encoding='utf-8').splitlines()
            hits = [i for i,line in enumerate(lines) if f'RR_PREDICATE({entry["id"]},' in line]
            assert len(hits)==1,(entry,hits)
            position = hits[0]
            selection.update(source_site=entry,built_source_path=str(source),built_source_line=position+1,
                source_excerpt='\n'.join(lines[max(0,position-4):position+7]))
            members = set(group['members'])
            assigned = np.array([name in members for name in run['names']])
            true = run['truth'][:,run['catalog'].index(selection['predicate'])]
            for (axis,label),(positive,known) in arrays.items():
                for scope,predicted,domain in (
                    ('assigned_group',assigned,np.ones(len(assigned),dtype=bool)),
                    ('standalone_failure_only',true,~run['success']),
                    ('standalone_all_runs',true,np.ones(len(assigned),dtype=bool))):
                    if np.any(positive&domain):
                        csv_rows.append(dict(variant=variant,rank=selection['rank'],predicate=selection['predicate'],
                            importance=selection['importance'],axis=axis,label=label,scope=scope,
                            **a.score(predicted[domain],positive[domain],known[domain])))
            for name in group['members']:
                witnesses.append(dict(variant=variant,rank=selection['rank'],name=name,
                    diagnoses=run['rows'][name_index[name]]['root_cause_labels'],
                    **raw_witnesses[name,selection['predicate']]))
        metrics.update(summary=run['summary'],excluded_from_partition=excluded,selected=selected,
            groups=[dict(group=g['group'],size=len(g['members']),
                primary_diagnoses=dict(Counter(gold[n] for n in g['members'] if n in gold))) for g in run['groups']])
        comparisons[variant] = metrics
    iso_metrics = isolation['partition']
    iso_groups = a.read(isolation_path/'run/groups.json')
    checks['isolation-read-decode-one-comparison'] = pilot.check_partition(iso_groups,gold,iso_metrics)
    comparisons['isolation-read-decode-one-comparison'] = {
        **iso_metrics,'summary':isolation['summary'],'selected':isolation['selected'],
        'groups':isolation['groups'],'excluded_from_partition':excluded}
    a.save(out/'comparison.json',comparisons)
    a.csv_save(out/'selected-scores.csv',csv_rows)
    a.save(out/'selected-raw-witnesses.json',witnesses)
    verification = dict(status='passed',created_at=datetime.now(timezone.utc).isoformat(),
        cases=24968,failures=2618,partition_cases=1609,cohort_and_labels_identical=True,
        raw_log_hashes_and_pred_occurrences_verified_all_cases=True,native_selected_counts_and_scores_verified=True,
        independent_partition_checks=checks,manifest_sha256=a.sha(BASE/'predicates-manifest.json'),
        source_audit=source_audit,labels_used_for_selection=False,
        script_sha256=a.sha(Path(__file__)),helpers_sha256=a.sha(Path(a.__file__)),
        reused_checks_sha256=a.sha(Path(pilot.__file__)),
        timing_limit='PRED lines are untimestamped and process output is concatenated; line positions cannot establish crash-relative timing.')
    a.save(out/'verification.json',verification)
    for source in (Path(__file__),Path(a.__file__),Path(pilot.__file__)):
        shutil.copyfile(source,out/source.name)
    for variant,value in comparisons.items():
        print(json.dumps(dict(variant=variant,groups=value['summary']['groups'],bcubed=value['bcubed'],
            fragmentation=value['fragmentation_rate'],top=value['selected'][0])),flush=True)


if __name__ == '__main__':
    main()
