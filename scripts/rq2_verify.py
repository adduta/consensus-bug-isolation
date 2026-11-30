"""Check joins, blindness, eligibility and group accounting of RQ2 artifacts."""
import argparse
import json
from pathlib import Path


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--data', type=Path, required=True)
    p.add_argument('--results', type=Path, required=True)
    args = p.parse_args()
    rows = {r['id']:r for r in map(json.loads, (args.data/'manifest.jsonl').open())}
    assert len(rows) == 100000
    eligible = {i:r for i,r in rows.items() if r['primary_eligible']}
    features = {}
    with (args.data/'features.jsonl').open() as stream:
        for f in map(json.loads, stream):
            i = f['id']
            assert i not in features
            assert set(f) == {'id','successful','true','observed','event_count','message_count'}
            assert set(f['true']) <= set(f['observed'])
            assert f['successful'] == (eligible[i]['outcome']=='no_observed_target_failure')
            assert not eligible[i]['instrumentation']
            assert eligible[i]['campaign'] != 'run_1' or eligible[i]['iteration'] < 22117
            assert eligible[i]['root_causes'] == []
            features[i] = {'successful': f['successful']}
    assert features.keys() == eligible.keys()
    checked = 0
    for cohort_path in args.results.glob('*/cohort.json'):
        ids = set(json.loads(cohort_path.read_text()))
        assert ids <= eligible.keys()
        failed = {i for i in ids if not features[i]['successful']}
        for path in cohort_path.parent.glob('*-groups.json'):
            result = json.loads(path.read_text())
            assigned = set()
            for group in result['groups']:
                current = set(group['assigned'])
                assert not assigned & current
                assert current <= failed
                assert set(group['all_failure_hits'])-current == set(group['previously_assigned_hits'])
                assert set(group['previously_assigned_hits']) <= assigned
                assigned |= current
            assert not assigned & set(result['unassigned'])
            assert assigned | set(result['unassigned']) == failed
            checked += 1
    assert (args.results/'natural/isolation-groups.json').read_bytes() == (args.results/'deduplicated/isolation-groups.json').read_bytes()
    print(json.dumps(dict(manifest=len(rows), eligible=len(eligible), features=len(features),
        failures=sum(not f['successful'] for f in features.values()), group_files_checked=checked,
        result='all checks passed')))


if __name__ == '__main__':
    main()
