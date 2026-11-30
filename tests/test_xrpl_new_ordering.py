import gzip
import json

import pytest

from scripts.audit_xrpl_new_ordering import audit_case, summarize_history


def test_timestamp_ties_preserve_csv_order_but_delays_change_estimate():
    result=summarize_history([(2,1000,500),(3,1100,0),(4,1100,0)])
    assert result['timestamp']['adjacent_decreases']==0
    assert result['timestamp']['adjacent_ties']==1
    assert result['timestamp']['displaced_rows']==0
    assert result['timestamp_plus_delay']['adjacent_decreases']==1
    assert result['timestamp_plus_delay']['max_backward_ms']==400
    assert result['timestamp_plus_delay']['displaced_rows']==3


def test_clock_decrease_and_empty_history():
    result=summarize_history([(2,200,0),(4,100,0)])
    assert result['timestamp']['adjacent_decreases']==1
    assert result['timestamp']['displaced_rows']==2
    assert result['timestamp']['examples'][0]['later_csv_row']==4
    assert summarize_history([])['timestamp']['changed_order'] is False
    with pytest.raises(ValueError):
        summarize_history([(4,100,0),(2,200,0)])


def test_audit_separates_destinations_iterations_drops_and_trust(tmp_path):
    (tmp_path/'inputs-0000.json').write_text(json.dumps(dict(source={'source_part':'part-00'},author_groups=[[0],[1]])))
    rows=[]
    for csv_row,node,iteration,timestamp,author,copies,delay in [
        (2,0,'iteration-1',200,0,1,0), (3,1,'iteration-1',100,1,1,0),
        (4,0,'iteration-1',100,1,1,0), (5,0,'iteration-2',50,0,1,0),
        (6,0,'iteration-2',1,0,0,4294967295)]:
        rows.append(dict(csv_row=csv_row,destination=node,iteration=iteration,timestamp=timestamp,
            author=author,copy_count=copies,action=delay,status='decoded' if copies else 'decoded_drop',blocks_analysis=False))
    with gzip.open(tmp_path/'audit-0000.jsonl.gz','wt') as stream:
        stream.write('\n'.join(map(json.dumps,rows)))
    result=audit_case((tmp_path,dict(case_number=1,id='example',status='evaluated')))
    assert result['counters']['dropped_rows']==1
    assert len(result['scopes']['all_forwarded'])==3
    assert sum(x['timestamp']['adjacent_decreases'] for x in result['scopes']['all_forwarded'])==1
    assert sum(x['timestamp']['adjacent_decreases'] for x in result['scopes']['trusted_candidates'])==0
    assert sum(x['rows'] for x in result['scopes']['trusted_candidates'])==3
