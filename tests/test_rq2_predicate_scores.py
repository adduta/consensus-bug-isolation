import csv
import json

import pytest

from scripts.redisraft_rq2_predicate_scores import export


def test_exports_all_predicate_scores_including_unmatched_families(tmp_path):
    comparison = tmp_path/'campaign/comparison'
    counts = dict(TP=2, FP=1, TN=10, FN=3, unknown=4, unknown_in_group=1,
                  support=5, precision=2/3, recall=2/5, f1=1/2, f0_5=0.5882352941176471)
    methods = {}
    for method in ('receiver-original', 'pred-original'):
        path = comparison/method
        path.mkdir(parents=True)
        (path/'isolation.log').write_text('0.1 test < predicate (f_true: 4, f_false: 8, s_true: 2, s_false: 10)\n')
        methods[str(path)] = dict(primary=dict(matching=[]), per_group=[
            dict(group=1, size=4, per_family={'A': counts, 'B': counts})])
    for directory in ('evaluation', 'evaluation-paper'):
        path = comparison/directory
        path.mkdir()
        (path/'evaluation.json').write_text(json.dumps(dict(methods=methods)))
    out = tmp_path/'out'
    assert export([comparison], out)['rows'] == 8
    rows = list(csv.DictReader((out/'all-scores.csv').open(newline='')))
    assert all(r['globally_matched']=='False' for r in rows)
    assert all(float(r['precision'])==2/3 and int(r['unknown_in_group'])==1 for r in rows)
    assert all(float(r['failure_detection_precision'])==4/6 for r in rows)
    assert '\\u003c' in (out/'scores.html').read_text()
    receiver = tmp_path/'receiver-only'
    assert export([comparison], receiver, ['receiver-original'])['rows'] == 4
    assert 'ISOLATION v1.5 with original stopping.' in (receiver/'scores.html').read_text()
    best = json.loads((receiver/'best-root-cause-predicates.json').read_text())['rows']
    assert len(best)==2 and all(r['reference']=='root-causes' for r in best)
    with pytest.raises(FileExistsError):
        export([comparison], out)
